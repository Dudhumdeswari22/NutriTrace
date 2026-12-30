"""Validation of OCR-extracted label fields, confidence, and missing values."""

import re
from typing import List

from app.schemas.label import (
    ExtractedIngredientsBlock,
    ExtractedNutritionTable,
    ExtractedProductInfo,
    ExtractionValidationReport,
    OCRLineBox,
)

LOW_CONFIDENCE_THRESHOLD = 0.70


def validate_extraction(
    lines: List[OCRLineBox],
    product_info: ExtractedProductInfo,
    nutrition: ExtractedNutritionTable,
    ingredients: ExtractedIngredientsBlock,
) -> ExtractionValidationReport:
    """Flag low-confidence OCR fields, missing fields, and numeric inconsistencies."""
    low_conf: List[str] = []
    missing: List[str] = []
    warnings: List[str] = []

    for field_name in ("product_name", "brand", "net_quantity", "fssai_license"):
        field = getattr(product_info, field_name)
        if field.status == "missing":
            missing.append(field_name)
        elif field.status == "low_confidence":
            low_conf.append(field_name)

    if not ingredients.raw_ingredients_text:
        missing.append("raw_ingredients_text")
        warnings.append("Ingredient declaration was not detected in the uploaded label.")
    else:
        if ingredients.confidence < LOW_CONFIDENCE_THRESHOLD:
            low_conf.append("raw_ingredients_text")
            warnings.append(
                f"Ingredient text OCR confidence ({ingredients.confidence:.2f}) is below {LOW_CONFIDENCE_THRESHOLD:.2f}; please review carefully."
            )
        # Flag ambiguous OCR character confusion like "6o%" or "l0%" without silently overwriting
        confused_pct = re.findall(
            r"\b(?:\d+[oOlI]|[oOlI]\d+)\s*%", ingredients.raw_ingredients_text
        )
        if confused_pct:
            if "raw_ingredients_text" not in low_conf:
                low_conf.append("raw_ingredients_text")
            warnings.append(
                f"Uncertain percentage character(s) detected in ingredients ({', '.join(confused_pct)}); please verify before confirming."
            )

    nutrient_fields = (
        "calories_kcal",
        "protein_g",
        "carbohydrates_g",
        "total_sugars_g",
        "total_fat_g",
        "saturated_fat_g",
        "sodium_mg",
    )
    present_nutrients = 0
    for nf in nutrient_fields:
        if getattr(nutrition, nf) is None:
            missing.append(f"nutrition.{nf}")
        else:
            present_nutrients += 1
            conf = nutrition.field_confidences.get(nf, 0.0)
            if conf < LOW_CONFIDENCE_THRESHOLD:
                low_conf.append(f"nutrition.{nf}")

    if present_nutrients == 0:
        warnings.append("No nutrition table values could be extracted; missing values remain null.")

    # Basic physical plausibility checks (never silently overwrite)
    if (
        nutrition.total_fat_g is not None
        and nutrition.saturated_fat_g is not None
        and nutrition.saturated_fat_g > nutrition.total_fat_g
    ):
        warnings.append(
            "OCR extracted saturated fat greater than total fat; likely an OCR misread requiring manual correction."
        )

    if (
        nutrition.carbohydrates_g is not None
        and nutrition.total_sugars_g is not None
        and nutrition.total_sugars_g > nutrition.carbohydrates_g
    ):
        warnings.append(
            "OCR extracted total sugars greater than carbohydrates; likely an OCR misread requiring manual correction."
        )

    overall_conf = (
        round(sum(l.confidence for l in lines) / len(lines), 4) if lines else 0.0
    )
    if not lines:
        status = "incomplete"
        warnings.append("OCR detected no readable text lines in the image.")
    elif low_conf or overall_conf < LOW_CONFIDENCE_THRESHOLD:
        status = "low_confidence"
    elif present_nutrients == 0 or not ingredients.raw_ingredients_text:
        status = "incomplete"
    else:
        status = "needs_review"

    return ExtractionValidationReport(
        validation_status=status,
        requires_human_verification=True,
        overall_confidence=overall_conf,
        low_confidence_fields=low_conf,
        missing_fields=missing,
        warnings=warnings,
    )
