"""Pluggable OCR engine abstraction with RapidOCR (default) and Tesseract fallback."""

from abc import ABC, abstractmethod
from functools import lru_cache
from typing import List, Optional

import numpy as np
from PIL import Image

from app.schemas.label import OCRLineBox


class OCREngineError(RuntimeError):
    """Raised when an OCR engine fails to process an image."""


class BaseOCREngine(ABC):
    """Abstract OCR interface so engines can be swapped without changing extractors."""

    name: str = "base"

    @abstractmethod
    def extract_lines(self, image: Image.Image) -> List[OCRLineBox]:
        """Run OCR on a preprocessed PIL image and return line-level boxes + confidences."""


class RapidOCREngine(BaseOCREngine):
    """Local ONNX-based PaddleOCR engine (requires no external system binary)."""

    name = "rapidocr_onnxruntime"

    def __init__(self) -> None:
        from rapidocr_onnxruntime import RapidOCR

        self._ocr = RapidOCR()

    def extract_lines(self, image: Image.Image) -> List[OCRLineBox]:
        try:
            arr = np.array(image)
            result, _ = self._ocr(arr)
        except Exception as exc:
            raise OCREngineError(f"RapidOCR execution failed: {exc}") from exc

        if not result:
            return []

        lines: List[OCRLineBox] = []
        for entry in result:
            # RapidOCR returns [bbox, text, confidence]
            bbox_raw, text, score = entry[0], str(entry[1]).strip(), float(entry[2])
            if not text:
                continue
            bbox = [[float(pt[0]), float(pt[1])] for pt in bbox_raw] if bbox_raw else None
            clamped = max(0.0, min(1.0, round(score, 4)))
            lines.append(OCRLineBox(text=text, confidence=clamped, bbox=bbox))

        # Sort top-to-bottom (15px row bucket), then left-to-right for reliable reading order
        lines.sort(
            key=lambda item: (
                round((item.bbox[0][1] if item.bbox else 0.0) / 15.0),
                item.bbox[0][0] if item.bbox else 0.0,
            )
        )
        return lines


class TesseractOCREngine(BaseOCREngine):
    """Optional Tesseract OCR engine when tesseract binary is installed."""

    name = "tesseract"

    def extract_lines(self, image: Image.Image) -> List[OCRLineBox]:
        import pytesseract
        from pytesseract import Output

        try:
            data = pytesseract.image_to_data(image, output_type=Output.DICT)
        except Exception as exc:
            raise OCREngineError(f"Tesseract execution failed: {exc}") from exc

        lines_map: dict[tuple[int, int, int], list[tuple[str, float, list[list[float]]]]] = {}
        n = len(data["text"])
        for i in range(n):
            word = str(data["text"][i]).strip()
            if not word:
                continue
            conf_raw = float(data["conf"][i])
            conf = max(0.0, min(1.0, conf_raw / 100.0)) if conf_raw >= 0 else 0.0
            key = (int(data["block_num"][i]), int(data["par_num"][i]), int(data["line_num"][i]))
            x, y, w, h = (
                float(data["left"][i]),
                float(data["top"][i]),
                float(data["width"][i]),
                float(data["height"][i]),
            )
            box = [[x, y], [x + w, y], [x + w, y + h], [x, y + h]]
            lines_map.setdefault(key, []).append((word, conf, box))

        lines: List[OCRLineBox] = []
        for words in lines_map.values():
            text = " ".join(w[0] for w in words)
            avg_conf = round(sum(w[1] for w in words) / len(words), 4)
            lines.append(OCRLineBox(text=text, confidence=avg_conf, bbox=words[0][2]))
        return lines


@lru_cache
def get_ocr_engine(preferred: Optional[str] = None) -> BaseOCREngine:
    """Return the configured OCR engine (defaults to RapidOCREngine)."""
    if preferred == "tesseract":
        return TesseractOCREngine()
    return RapidOCREngine()
