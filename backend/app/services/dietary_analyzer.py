"""Personalized dietary preference matching and non-medical health observations."""

from typing import List, Optional

from app.models.product import FoodProduct
from app.models.user import UserDietaryProfile
from app.schemas.analysis import (
    AllergenRegulatoryResponse,
    DietarySuitabilityResponse,
    IngredientAnalysisResponse,
    NutritionAnalysisResponse,
    SuitabilityCheckItem,
)

NON_MEDICAL_DISCLAIMER = (
    "Informational only — not medical advice, diagnosis, or treatment. "
    "Consult a qualified healthcare professional or registered dietitian for personal medical guidance."
)


def _worst_status(statuses: List[str]) -> str:
    if not statuses:
        return "Suitable"
    if "Not suitable" in statuses:
        return "Not suitable"
    if "Caution" in statuses:
        return "Caution"
    if "Insufficient information" in statuses:
        return "Insufficient information"
    return "Suitable"


def analyze_dietary_suitability(
    product: FoodProduct,
    profile: Optional[UserDietaryProfile],
    ingredient_analysis: IngredientAnalysisResponse,
    nutrition_analysis: NutritionAnalysisResponse,
    allergen_analysis: AllergenRegulatoryResponse,
) -> DietarySuitabilityResponse:
    """Evaluate dietary preferences separately from health-related nutritional observations."""
    pref_checks: List[SuitabilityCheckItem] = []
    health_obs: List[SuitabilityCheckItem] = []

    if profile is None:
        return DietarySuitabilityResponse(
            product_id=product.id,
            overall_preference_status="Insufficient information",
            overall_health_observation_status="Insufficient information",
            preference_checks=[
                SuitabilityCheckItem(
                    criterion="Dietary Profile",
                    category="dietary_preference",
                    status="Insufficient information",
                    reason="No user dietary preferences or conditions were provided.",
                )
            ],
            health_observations=[],
            disclaimer=NON_MEDICAL_DISCLAIMER,
        )

    items = ingredient_analysis.items
    raw_present = ingredient_analysis.raw_ingredients_present

    # 1. Vegetarian preference
    if profile.vegetarian:
        if not raw_present:
            pref_checks.append(
                SuitabilityCheckItem(
                    criterion="Vegetarian",
                    category="dietary_preference",
                    status="Insufficient information",
                    reason="Ingredient list is missing; vegetarian status cannot be verified.",
                )
            )
        else:
            non_veg = [i.normalized_name for i in items if i.dietary_flags.get("vegetarian") is False]
            uncertain_veg = [
                i.normalized_name for i in items if i.dietary_flags.get("vegetarian") is None
            ]
            if non_veg:
                pref_checks.append(
                    SuitabilityCheckItem(
                        criterion="Vegetarian",
                        category="dietary_preference",
                        status="Not suitable",
                        reason=f"Contains non-vegetarian ingredient(s): {', '.join(non_veg)}.",
                    )
                )
            elif uncertain_veg:
                pref_checks.append(
                    SuitabilityCheckItem(
                        criterion="Vegetarian",
                        category="dietary_preference",
                        status="Caution",
                        reason=(
                            "No confirmed meat/gelatin found, but origin is unverified for: "
                            f"{', '.join(uncertain_veg[:4])}."
                        ),
                    )
                )
            else:
                pref_checks.append(
                    SuitabilityCheckItem(
                        criterion="Vegetarian",
                        category="dietary_preference",
                        status="Suitable",
                        reason="All matched ingredients are compatible with a vegetarian diet.",
                    )
                )

    # 2. Vegan preference
    if profile.vegan:
        if not raw_present:
            pref_checks.append(
                SuitabilityCheckItem(
                    criterion="Vegan",
                    category="dietary_preference",
                    status="Insufficient information",
                    reason="Ingredient list is missing; vegan status cannot be verified.",
                )
            )
        else:
            non_vegan = [i.normalized_name for i in items if i.dietary_flags.get("vegan") is False]
            uncertain_vegan = [
                i.normalized_name for i in items if i.dietary_flags.get("vegan") is None
            ]
            if non_vegan:
                pref_checks.append(
                    SuitabilityCheckItem(
                        criterion="Vegan",
                        category="dietary_preference",
                        status="Not suitable",
                        reason=f"Contains animal-derived ingredient(s): {', '.join(non_vegan)}.",
                    )
                )
            elif uncertain_vegan:
                pref_checks.append(
                    SuitabilityCheckItem(
                        criterion="Vegan",
                        category="dietary_preference",
                        status="Caution",
                        reason=(
                            "No confirmed animal ingredients found, but source is unverified for: "
                            f"{', '.join(uncertain_vegan[:4])}."
                        ),
                    )
                )
            else:
                pref_checks.append(
                    SuitabilityCheckItem(
                        criterion="Vegan",
                        category="dietary_preference",
                        status="Suitable",
                        reason="All matched ingredients are compatible with a vegan diet.",
                    )
                )

    # 3. Gluten avoidance
    if profile.gluten_avoidance:
        confirmed_gluten = any(
            "gluten" in a.name.lower() or "wheat" in a.name.lower()
            for a in allergen_analysis.confirmed_allergens + allergen_analysis.inferred_allergens
        )
        gluten_ingredients = [
            i.normalized_name for i in items if i.dietary_flags.get("gluten_source") is True
        ]
        if confirmed_gluten or gluten_ingredients:
            pref_checks.append(
                SuitabilityCheckItem(
                    criterion="Gluten Avoidance",
                    category="dietary_preference",
                    status="Not suitable",
                    reason="Gluten/wheat source detected in ingredients or confirmed allergens.",
                )
            )
        elif any(
            "gluten" in a.name.lower() or "wheat" in a.name.lower()
            for a in allergen_analysis.may_contain_warnings
        ):
            pref_checks.append(
                SuitabilityCheckItem(
                    criterion="Gluten Avoidance",
                    category="dietary_preference",
                    status="Caution",
                    reason="Product carries a 'may contain gluten/wheat' cross-contamination warning.",
                )
            )
        elif not raw_present:
            pref_checks.append(
                SuitabilityCheckItem(
                    criterion="Gluten Avoidance",
                    category="dietary_preference",
                    status="Insufficient information",
                    reason="Ingredient list is missing; gluten-free status cannot be verified.",
                )
            )
        else:
            pref_checks.append(
                SuitabilityCheckItem(
                    criterion="Gluten Avoidance",
                    category="dietary_preference",
                    status="Suitable",
                    reason="No gluten-containing ingredients or warnings were detected in available data.",
                )
            )

    # 3b. Lactose avoidance
    if getattr(profile, "lactose_avoidance", False):
        dairy_allergen = any(
            "milk" in a.name.lower() or "lactose" in a.name.lower() or "dairy" in a.name.lower()
            for a in allergen_analysis.confirmed_allergens + allergen_analysis.inferred_allergens
        )
        dairy_ing = [
            i.normalized_name
            for i in items
            if any(
                kw in i.normalized_name.lower()
                for kw in ("milk", "whey", "butter", "cream", "cheese", "lactose", "casein")
            )
        ]
        if dairy_allergen or dairy_ing:
            pref_checks.append(
                SuitabilityCheckItem(
                    criterion="Lactose Avoidance",
                    category="dietary_preference",
                    status="Not suitable",
                    reason="Dairy/lactose-containing ingredient or milk allergen detected.",
                )
            )
        elif not raw_present:
            pref_checks.append(
                SuitabilityCheckItem(
                    criterion="Lactose Avoidance",
                    category="dietary_preference",
                    status="Insufficient information",
                    reason="Ingredient list is missing; lactose-free status cannot be verified.",
                )
            )
        else:
            pref_checks.append(
                SuitabilityCheckItem(
                    criterion="Lactose Avoidance",
                    category="dietary_preference",
                    status="Suitable",
                    reason="No dairy or lactose-containing ingredients were detected.",
                )
            )

    # 3c. Custom ingredients to avoid
    avoid_raw = (getattr(profile, "ingredients_to_avoid", None) or "").strip()
    if avoid_raw and raw_present:
        avoid_terms = [t.strip().lower() for t in avoid_raw.split(",") if t.strip()]
        raw_ing_lower = (product.raw_ingredients_text or "").lower()
        matched_avoid = [t for t in avoid_terms if t in raw_ing_lower]
        if matched_avoid:
            pref_checks.append(
                SuitabilityCheckItem(
                    criterion="Ingredients to Avoid",
                    category="dietary_preference",
                    status="Not suitable",
                    reason=f"Matched avoided ingredient(s): {', '.join(matched_avoid)}.",
                )
            )

    # Health-related nutritional observations (kept strictly separate from preferences)
    flags_by_nutrient = {f.nutrient: f for f in nutrition_analysis.threshold_flags}

    if profile.diabetes:
        sugar_flag = flags_by_nutrient.get("sugar_g")
        if sugar_flag is None or sugar_flag.level == "unknown":
            health_obs.append(
                SuitabilityCheckItem(
                    criterion="Diabetes (Sugar Observation)",
                    category="health_observation",
                    status="Insufficient information",
                    reason="Sugar content per 100g is unavailable; cannot evaluate sugar density.",
                )
            )
        elif sugar_flag.level == "high":
            health_obs.append(
                SuitabilityCheckItem(
                    criterion="Diabetes (Sugar Observation)",
                    category="health_observation",
                    status="Not suitable",
                    reason=f"High sugar density ({sugar_flag.value_per_100g} g/100g) exceeds WHO/ICMR-NIN high-sugar threshold.",
                )
            )
        elif sugar_flag.level == "moderate":
            health_obs.append(
                SuitabilityCheckItem(
                    criterion="Diabetes (Sugar Observation)",
                    category="health_observation",
                    status="Caution",
                    reason=f"Moderate sugar density ({sugar_flag.value_per_100g} g/100g); monitor portion size.",
                )
            )
        else:
            health_obs.append(
                SuitabilityCheckItem(
                    criterion="Diabetes (Sugar Observation)",
                    category="health_observation",
                    status="Caution",
                    reason=(
                        f"Low sugar ({sugar_flag.value_per_100g} g/100g), though total carbohydrates "
                        "and portion size should still be considered."
                    ),
                )
            )

    if profile.high_bp:
        sodium_flag = flags_by_nutrient.get("sodium_mg")
        if sodium_flag is None or sodium_flag.level == "unknown":
            health_obs.append(
                SuitabilityCheckItem(
                    criterion="High Blood Pressure (Sodium Observation)",
                    category="health_observation",
                    status="Insufficient information",
                    reason="Sodium content per 100g is unavailable; cannot evaluate sodium density.",
                )
            )
        elif sodium_flag.level == "high":
            health_obs.append(
                SuitabilityCheckItem(
                    criterion="High Blood Pressure (Sodium Observation)",
                    category="health_observation",
                    status="Not suitable",
                    reason=f"High sodium density ({sodium_flag.value_per_100g} mg/100g) exceeds 600 mg/100g threshold.",
                )
            )
        elif sodium_flag.level == "moderate":
            health_obs.append(
                SuitabilityCheckItem(
                    criterion="High Blood Pressure (Sodium Observation)",
                    category="health_observation",
                    status="Caution",
                    reason=f"Moderate sodium density ({sodium_flag.value_per_100g} mg/100g); consider daily sodium budget.",
                )
            )
        else:
            health_obs.append(
                SuitabilityCheckItem(
                    criterion="High Blood Pressure (Sodium Observation)",
                    category="health_observation",
                    status="Suitable",
                    reason=(
                        f"Low sodium density ({sodium_flag.value_per_100g} mg/100g) relative to "
                        "the per-100g screening reference; overall diet and clinical guidance still apply."
                    ),
                )
            )

    if profile.low_bp:
        sodium_flag = flags_by_nutrient.get("sodium_mg")
        val = sodium_flag.value_per_100g if sodium_flag else None
        if val is None:
            health_obs.append(
                SuitabilityCheckItem(
                    criterion="Low Blood Pressure (Sodium Observation)",
                    category="health_observation",
                    status="Insufficient information",
                    reason="Sodium content is unavailable.",
                )
            )
        else:
            health_obs.append(
                SuitabilityCheckItem(
                    criterion="Low Blood Pressure (Sodium Observation)",
                    category="health_observation",
                    status="Caution",
                    reason=(
                        f"Contains {val} mg sodium/100g. Dietary sodium adjustments for low blood pressure "
                        "should be guided by a clinician."
                    ),
                )
            )

    overall_pref = (
        _worst_status([c.status for c in pref_checks])
        if pref_checks
        else "Insufficient information"
    )
    overall_health = (
        _worst_status([c.status for c in health_obs])
        if health_obs
        else "Insufficient information"
    )

    return DietarySuitabilityResponse(
        product_id=product.id,
        overall_preference_status=overall_pref,
        overall_health_observation_status=overall_health,
        preference_checks=pref_checks,
        health_observations=health_obs,
        disclaimer=NON_MEDICAL_DISCLAIMER,
    )
