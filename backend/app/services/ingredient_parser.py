"""OCR ingredient block extractor reusing Phase 1 ingredient_normalizer."""

import re
from typing import Dict, List

from app.schemas.label import ExtractedIngredientsBlock, OCRLineBox
from app.services.ingredient_normalizer import normalize_ingredients_list

STOP_HEADERS = re.compile(
    r"^\s*(?:allergen|contains\b|may\s+contain\b|nutrition|nutritional|net\s+wt|net\s+weight|"
    r"net\s+quantity|manufactured\s+by|marketed\s+by|fssai|best\s+before|storage)\b",
    flags=re.IGNORECASE,
)


def parse_ingredients_from_ocr(lines: List[OCRLineBox]) -> ExtractedIngredientsBlock:
    """Locate the Ingredients declaration in OCR lines and normalize via Phase 1."""
    capturing = False
    collected_lines: List[str] = []
    confidences: List[float] = []

    for line in lines:
        text = line.text.strip()
        if not capturing:
            match = re.match(
                r"^\s*ingredients?\s*[:\-]?\s*(.*)$", text, flags=re.IGNORECASE
            )
            if match:
                capturing = True
                remainder = match.group(1).strip()
                if remainder:
                    collected_lines.append(remainder)
                confidences.append(line.confidence)
        else:
            if STOP_HEADERS.match(text):
                break
            collected_lines.append(text)
            confidences.append(line.confidence)

    if not collected_lines:
        return ExtractedIngredientsBlock(
            raw_ingredients_text=None,
            parsed_items=[],
            ins_e_numbers=[],
            declared_percentages={},
            confidence=0.0,
            raw_lines=[],
        )

    raw_text = " ".join(collected_lines).strip()
    # Reuse Phase 1 normalizer (no duplicated normalization logic)
    normalized = normalize_ingredients_list(raw_text)

    ins_codes: List[str] = []
    percentages: Dict[str, str] = {}
    for item in normalized:
        if item.get("ins_e_number") and item["ins_e_number"] not in ins_codes:
            ins_codes.append(item["ins_e_number"])
        pct_match = re.search(r"(\d+(?:\.\d+)?\s*%)", item["original_text"])
        if pct_match:
            percentages[item["normalized_name"]] = pct_match.group(1).replace(" ", "")

    avg_conf = round(sum(confidences) / len(confidences), 4) if confidences else 0.0

    return ExtractedIngredientsBlock(
        raw_ingredients_text=raw_text,
        parsed_items=normalized,
        ins_e_numbers=ins_codes,
        declared_percentages=percentages,
        confidence=avg_conf,
        raw_lines=collected_lines,
    )
