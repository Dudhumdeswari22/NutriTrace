"""Deterministic nutrition analyzer with traceable threshold flags."""

import json
from decimal import Decimal
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Optional

from app.models.product import FoodProduct, NutritionFacts
from app.schemas.analysis import (
    NutrientValuePair,
    NutritionAnalysisResponse,
    NutritionThresholdFlag,
)

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

NUTRIENT_UNITS = {
    "calories_kcal": "kcal",
    "protein_g": "g",
    "carbohydrates_g": "g",
    "sugar_g": "g",
    "total_fat_g": "g",
    "saturated_fat_g": "g",
    "sodium_mg": "mg",
    "dietary_fiber_g": "g",
}


@lru_cache
def load_nutrition_rules() -> Dict[str, Any]:
    """Load versioned WHO/ICMR-NIN nutrition threshold rules."""
    path = DATA_DIR / "nutrition_rules.json"
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def _to_float(value: Optional[Decimal]) -> Optional[float]:
    if value is None:
        return None
    return float(value)


def _compute_per_serving(
    per_100g: Optional[float], serving_size_g: Optional[float]
) -> Optional[float]:
    if per_100g is None or serving_size_g is None or serving_size_g <= 0:
        return None
    return round(per_100g * (serving_size_g / 100.0), 2)


def _evaluate_rule(rule: Dict[str, Any], value: Optional[float]) -> str:
    if value is None:
        return "unknown"

    if rule["nutrient"] == "dietary_fiber_g":
        if value >= rule["high_min"]:
            return "high_fiber"
        if value >= rule["good_min"]:
            return "good_source"
        return "low"

    if value <= rule["low_max"]:
        return "low"
    if value >= rule["high_min"]:
        return "high"
    return "moderate"


def analyze_nutrition(product: FoodProduct) -> NutritionAnalysisResponse:
    """Compute per-100g/per-serving metrics and traceable threshold flags."""
    rules_doc = load_nutrition_rules()
    dataset_version = str(rules_doc.get("version", "1.0.0"))
    facts: Optional[NutritionFacts] = product.nutrition_facts
    serving_g = _to_float(product.serving_size_g)

    if facts is None:
        return NutritionAnalysisResponse(
            product_id=product.id,
            nutrition_available=False,
            basis="unavailable",
            serving_size_text=product.serving_size_text,
            serving_size_g=serving_g,
            dataset_version=dataset_version,
            metrics={},
            threshold_flags=[],
            missing_nutrients=list(NUTRIENT_UNITS.keys()),
            notes=[
                "Nutrition facts are not available for this product; "
                "missing values are never substituted with 0."
            ],
        )

    metrics: Dict[str, NutrientValuePair] = {}
    missing_nutrients: List[str] = []

    for field, unit in NUTRIENT_UNITS.items():
        val_100g = _to_float(getattr(facts, field))
        if val_100g is None:
            missing_nutrients.append(field)
        val_serving = (
            _compute_per_serving(val_100g, serving_g)
            if facts.basis == "per_100g"
            else None
        )
        metrics[field] = NutrientValuePair(
            per_100g=val_100g if facts.basis == "per_100g" else None,
            per_serving=val_serving if facts.basis == "per_100g" else val_100g,
            unit=unit,
        )

    threshold_flags: List[NutritionThresholdFlag] = []
    for rule in rules_doc.get("rules", []):
        nutrient = rule["nutrient"]
        val_100g = metrics[nutrient].per_100g
        level = _evaluate_rule(rule, val_100g)
        threshold_flags.append(
            NutritionThresholdFlag(
                nutrient=nutrient,
                label=rule["label"],
                value_per_100g=val_100g,
                unit=rule["unit"],
                level=level,
                rule_type=rule.get("rule_type", "reference_screening_threshold"),
                source=rule["source"],
                daily_guideline=rule.get("daily_guideline"),
                version=rule["version"],
                explanation=rule["explanation"],
            )
        )

    notes = [
        f"Nutrition basis reported by source: {facts.basis}.",
        "Missing nutrients remain null/unknown and are never substituted with 0.",
        "Per-100g screening thresholds apply to solid-food per-100g data and are distinct from daily intake guidelines.",
    ]
    if serving_g is None or serving_g <= 0:
        notes.append(
            "Valid numeric serving size in grams is unavailable; per-serving values could not be derived."
        )

    return NutritionAnalysisResponse(
        product_id=product.id,
        nutrition_available=True,
        basis=facts.basis,
        serving_size_text=product.serving_size_text,
        serving_size_g=serving_g,
        dataset_version=dataset_version,
        metrics=metrics,
        threshold_flags=threshold_flags,
        missing_nutrients=missing_nutrients,
        notes=notes,
    )
