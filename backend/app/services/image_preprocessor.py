"""Image validation, secure filename generation, and preprocessing for food labels."""

import io
import uuid
from dataclasses import dataclass
from typing import Optional

import cv2
import numpy as np
from PIL import Image, ImageEnhance, ImageOps, UnidentifiedImageError

ALLOWED_MIME_TYPES = {"image/jpeg": "jpg", "image/jpg": "jpg", "image/png": "png"}
MAX_FILE_SIZE_BYTES = 10 * 1024 * 1024  # 10 MB
MIN_DIMENSION_PX = 100
MAX_DIMENSION_PX = 6000
TARGET_MIN_WIDTH_PX = 1000
TARGET_MAX_WIDTH_PX = 2400


class ImageValidationError(ValueError):
    """Raised when an uploaded image fails format, signature, size, or dimension checks."""


@dataclass
class PreprocessedImage:
    """Validated and preprocessed image ready for OCR."""

    stored_filename: str
    mime_type: str
    file_size_bytes: int
    original_width: int
    original_height: int
    processed_image: Image.Image
    rotation_applied: bool


def _deskew_gray_image(gray: Image.Image) -> Image.Image:
    """Detect and correct arbitrary small skew angles using OpenCV minAreaRect."""
    arr = np.array(gray)
    # Invert so text/dark pixels become foreground
    _, thresh = cv2.threshold(arr, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    coords = np.column_stack(np.where(thresh > 0))
    if len(coords) < 50:
        return gray

    rect = cv2.minAreaRect(coords)
    angle = rect[-1]
    if angle < -45:
        angle = -(90 + angle)
    else:
        angle = -angle

    # Only rotate for noticeable skew within [-35, 35] degrees
    if abs(angle) < 0.8 or abs(angle) > 35.0:
        return gray

    h, w = arr.shape[:2]
    center = (w // 2, h // 2)
    matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
    rotated = cv2.warpAffine(
        arr,
        matrix,
        (w, h),
        flags=cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_REPLICATE,
    )
    return Image.fromarray(rotated)


def _detect_signature(data: bytes) -> Optional[str]:
    """Validate magic bytes for JPEG and PNG."""
    if len(data) >= 3 and data[:3] == b"\xff\xd8\xff":
        return "image/jpeg"
    if len(data) >= 8 and data[:8] == b"\x89PNG\r\n\x1a\n":
        return "image/png"
    return None


def validate_and_preprocess_image(
    raw_bytes: bytes,
    declared_content_type: Optional[str],
    original_filename: Optional[str] = None,
) -> PreprocessedImage:
    """Validate file signature, MIME type, size, dimensions, and apply OCR preprocessing."""
    if not raw_bytes:
        raise ImageValidationError("Uploaded file is empty.")

    file_size = len(raw_bytes)
    if file_size > MAX_FILE_SIZE_BYTES:
        raise ImageValidationError(
            f"File size ({file_size} bytes) exceeds maximum allowed limit of {MAX_FILE_SIZE_BYTES} bytes."
        )

    detected_mime = _detect_signature(raw_bytes)
    if detected_mime is None:
        raise ImageValidationError(
            "Unsupported or invalid file signature. Only valid JPG, JPEG, and PNG images are accepted."
        )

    if declared_content_type:
        norm_ct = declared_content_type.split(";")[0].strip().lower()
        if norm_ct not in ALLOWED_MIME_TYPES:
            raise ImageValidationError(
                f"Unsupported MIME type '{norm_ct}'. Allowed: image/jpeg, image/png."
            )

    # Verify image integrity without trusting extension alone
    try:
        with Image.open(io.BytesIO(raw_bytes)) as probe:
            probe.verify()
        img = Image.open(io.BytesIO(raw_bytes))
        img.load()
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        raise ImageValidationError(f"Corrupted or unreadable image file: {exc}") from exc

    # Apply EXIF orientation correction (handles rotated mobile photos)
    before_size = img.size
    img = ImageOps.exif_transpose(img)
    rotation_applied = img.size != before_size

    width, height = img.size
    if width < MIN_DIMENSION_PX or height < MIN_DIMENSION_PX:
        raise ImageValidationError(
            f"Image dimensions ({width}x{height}) are too small; minimum is {MIN_DIMENSION_PX}x{MIN_DIMENSION_PX}px."
        )
    if width > MAX_DIMENSION_PX or height > MAX_DIMENSION_PX:
        raise ImageValidationError(
            f"Image dimensions ({width}x{height}) exceed maximum allowed {MAX_DIMENSION_PX}x{MAX_DIMENSION_PX}px."
        )

    # Convert to RGB -> resize if needed -> contrast enhancement for OCR readability
    rgb = img.convert("RGB")
    if width < TARGET_MIN_WIDTH_PX:
        scale = TARGET_MIN_WIDTH_PX / width
        rgb = rgb.resize((TARGET_MIN_WIDTH_PX, int(height * scale)), Image.Resampling.LANCZOS)
    elif width > TARGET_MAX_WIDTH_PX:
        scale = TARGET_MAX_WIDTH_PX / width
        rgb = rgb.resize((TARGET_MAX_WIDTH_PX, int(height * scale)), Image.Resampling.LANCZOS)

    gray = ImageOps.grayscale(rgb)
    gray = _deskew_gray_image(gray)
    enhanced = ImageOps.autocontrast(gray, cutoff=1)
    enhanced = ImageEnhance.Contrast(enhanced).enhance(1.3)
    processed_rgb = enhanced.convert("RGB")

    ext = ALLOWED_MIME_TYPES[detected_mime]
    stored_filename = f"{uuid.uuid4().hex}.{ext}"

    return PreprocessedImage(
        stored_filename=stored_filename,
        mime_type=detected_mime,
        file_size_bytes=file_size,
        original_width=width,
        original_height=height,
        processed_image=processed_rgb,
        rotation_applied=rotation_applied,
    )
