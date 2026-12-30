"""Deterministic parser for OCR-extracted nutrition facts tables."""

import re
from typing import Dict, List, Optional, Tuple

from app.schemas.label import ExtractedNutritionTable, OCRLineBox

NUTRIENT_PATTERNS: List[Tuple[str, str, str]] = [
    ("calories_kcal", r"\b(?:energy|calories)\b", "kcal"),
    ("protein_g", r"\bprotein\b", "g"),
    ("carbohydrates_g", r"\b(?:total\s+)?carbohydrates?\b", "g"),
    ("total_sugars_g", r"\b(?:total\s+)?sugars?\b", "g"),
    ("added_sugars_g", r"\badded\s+sugars?\b", "g"),
    ("saturated_fat_g", r"\bsaturated\s+fat(?:ty\s+acids?)?\b", "g"),
    ("trans_fat_g", r"\btrans\s+fat(?:ty\s+acids?)?\b", "g"),
    ("total_fat_g", r"\b(?:total\s+)?fat\b", "g"),
    ("dietary_fiber_g", r"\b(?:dietary\s+)?fib(?:er|re)\b", "g"),
    ("sodium_mg", r"\b(?:sodium|salt)\b", "mg"),
]


def _parse_number(text: str) -> Optional[float]:
    cleaned = text.replace(",", ".")
    try:
        return float(cleaned)
    except ValueError:
        return None


def _extract_serving_size(lines: List[OCRLineBox]) -> Tuple[Optional[str], Optional[float]]:
    for line in lines:
        match = re.search(
            r"\bserving\s*size\s*[:\-]?\s*([^\n]+)",
            line.text,
            flags=re.IGNORECASE,
        )
        if match:
            raw_sv = match.group(1).strip()[:100]
            g_match = re.search(r"(\d+(?:\.\d+)?)\s*g\b", raw_sv, flags=re.IGNORECASE)
            sv_g = float(g_match.group(1)) if g_match else None
            return raw_sv, sv_g
    return None, None


def _detect_basis(lines: List[OCRLineBox]) -> str:
    joined = " ".join(l.text.lower() for l in lines)
    if "per 100g" in joined or "per 100 g" in joined or "100g" in joined or "100 ml" in joined:
        return "per_100g"
    if "per serving" in joined or "per serve" in joined:
        return "per_serving"
    return "per_100g"


def parse_nutrition_table(lines: List[OCRLineBox]) -> ExtractedNutritionTable:
    """Extract nutrition facts from OCR lines; missing values remain None."""
    serving_text, serving_g = _extract_serving_size(lines)
    basis = _detect_basis(lines)

    values: Dict[str, Optional[float]] = {k: None for k, _, _ in NUTRIENT_PATTERNS}
    field_confidences: Dict[str, float] = {}
    matched_lines: List[str] = []

    for line in lines:
        text_lower = line.text.lower()
        for field, pattern, expected_unit in NUTRIENT_PATTERNS:
            if not re.search(pattern, text_lower):
                continue
            # Avoid matching "added sugars" as "total sugars"
            if field == "total_sugars_g" and "added sugar" in text_lower:
                continue
            # Avoid matching "saturated fat" or "trans fat" as "total fat"
            if field == "total_fat_g" and ("saturated" in text_lower or "trans" in text_lower):
                continue

            # Extract numeric value + optional unit
            num_matches = re.findall(
                r"(\d+(?:[.,]\d+)?)\s*(kcal|kj|mg|g)?\b",
                line.text,
                flags=re.IGNORECASE,
            )
            # Filter out "100" from "per 100g" header lines
            candidates = [
                (val, unit.lower())
                for val, unit in num_matches
                if not (val == "100" and unit.lower() in {"g", "ml"})
            ]
            if not candidates:
                continue

            val_str, unit = candidates[0]
            num = _parse_number(val_str)
            if num is None:
                continue

            if field == "calories_kcal" and unit == "kj":
                num = round(num / 4.184, 2)
            elif field == "sodium_mg":
                if "salt" in text_lower and "sodium" not in text_lower:
                    # Convert salt (g) -> sodium (mg)
                    num = round((num / 2.5) * (1000.0 if unit != "mg" else 1.0), 2)
                elif unit == "g":
                    num = round(num * 1000.0, 2)

            if values[field] is None:
                values[field] = round(num, 2)
                field_confidences[field] = line.confidence
                if line.text not in matched_lines:
                    matched_lines.append(line.text)

    avg_conf = (
        round(sum(field_confidences.values()) / len(field_confidences), 4)
        if field_confidences
        else 0.0
    )

    return ExtractedNutritionTable(
        basis=basis,
        serving_size_text=serving_text,
        serving_size_g=serving_g,
        calories_kcal=values["calories_kcal"],
        protein_g=values["protein_g"],
        carbohydrates_g=values["carbohydrates_g"],
        total_sugars_g=values["total_sugars_g"],
        added_sugars_g=values["added_sugars_g"],
        total_fat_g=values["total_fat_g"],
        saturated_fat_g=values["saturated_fat_g"],
        trans_fat_g=values["trans_fat_g"],
        dietary_fiber_g=values["dietary_fiber_g"],
        sodium_mg=values["sodium_mg"],
        raw_lines=matched_lines,
        confidence=avg_conf,
        field_confidences=field_confidences,
    )
