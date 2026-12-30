"""Allergen provenance separation and FSSAI labelling checks."""

import re
from typing import List, Set

from app.models.product import FoodProduct
from app.schemas.analysis import (
    AllergenEntry,
    AllergenRegulatoryResponse,
    FssaiCheckItem,
    IngredientAnalysisResponse,
)

ALLERGEN_KEYWORD_MAP = {
    "gluten": ("gluten / wheat", True),
    "wheat": ("gluten / wheat", True),
    "maida": ("gluten / wheat", True),
    "milk": ("milk", True),
    "whey": ("milk", True),
    "butter": ("milk", True),
    "soy": ("soy", True),
    "soya": ("soy", True),
    "peanut": ("peanuts", True),
    "almond": ("tree nuts", True),
    "cashew": ("tree nuts", True),
    "walnut": ("tree nuts", True),
    "egg": ("egg", True),
    "fish": ("fish", True),
    "sulphite": ("sulphites", True),
    "sulfite": ("sulphites", True),
}


def analyze_allergens_and_regulatory(
    product: FoodProduct,
    ingredient_analysis: IngredientAnalysisResponse,
) -> AllergenRegulatoryResponse:
    """Separate confirmed label allergens, may-contain warnings, and FSSAI checks."""
    confirmed: List[AllergenEntry] = []
    may_contain: List[AllergenEntry] = []
    confirmed_names: Set[str] = set()

    for pa in product.allergens:
        if pa.allergen is None:
            continue
        entry = AllergenEntry(
            name=pa.allergen.name,
            fssai_major_allergen=pa.allergen.fssai_major_allergen,
            source_type=pa.presence_type,
        )
        if pa.presence_type == "may_contain":
            may_contain.append(entry)
        else:
            confirmed.append(entry)
            confirmed_names.add(pa.allergen.name.lower())

    inferred: List[AllergenEntry] = []
    seen_inferred: Set[str] = set()
    raw_lower = (product.raw_ingredients_text or "").lower()
    # Strip explicit "-free" / "free from" phrases before keyword inference
    sanitized_for_inference = re.sub(
        r"\b(?:gluten|wheat|milk|dairy|soy|soya|peanut|nut|egg)[-\s]+free\b",
        " ",
        raw_lower,
    )

    for keyword, (allergen_name, is_major) in ALLERGEN_KEYWORD_MAP.items():
        if re.search(rf"\b{re.escape(keyword)}\w*\b", sanitized_for_inference):
            # Only add to inferred if not already explicitly confirmed on label
            if not any(keyword in c or allergen_name.split()[0] in c for c in confirmed_names):
                if allergen_name not in seen_inferred:
                    seen_inferred.add(allergen_name)
                    inferred.append(
                        AllergenEntry(
                            name=allergen_name,
                            fssai_major_allergen=is_major,
                            source_type="inferred_ingredient",
                        )
                    )

    # FSSAI Labelling & Display Regulations (2020) checks
    fssai_checks: List[FssaiCheckItem] = []

    if not ingredient_analysis.raw_ingredients_present:
        fssai_checks.append(
            FssaiCheckItem(
                check_name="Ingredient List Declaration",
                status="insufficient_data",
                detail="Ingredient list is missing; FSSAI ingredient declaration checks cannot be completed.",
                regulation="FSSAI (Labelling and Display) Regulations, 2020 — Reg. 5(2)",
            )
        )
    else:
        fssai_checks.append(
            FssaiCheckItem(
                check_name="Ingredient List Declaration",
                status="passed",
                detail=f"Ingredient declaration present with {ingredient_analysis.total_ingredients} parsed item(s).",
                regulation="FSSAI (Labelling and Display) Regulations, 2020 — Reg. 5(2)",
            )
        )

        # Generic "vegetable oil" check (FSSAI requires specific plant source)
        if re.search(r"\bvegetable oil\b(?!\s*\()", raw_lower):
            fssai_checks.append(
                FssaiCheckItem(
                    check_name="Specific Edible Vegetable Oil Source",
                    status="attention",
                    detail="Generic 'vegetable oil' detected without specific plant source (e.g., palm, sunflower) in text.",
                    regulation="FSSAI (Labelling and Display) Regulations, 2020 — Reg. 5(2)(c)",
                )
            )

        # Major allergen declaration check
        if inferred and not confirmed:
            fssai_checks.append(
                FssaiCheckItem(
                    check_name="Major Allergen Declaration",
                    status="attention",
                    detail=(
                        "Potential major allergen keywords detected in ingredients "
                        f"({', '.join(a.name for a in inferred)}), but structured allergen tags were not provided by source."
                    ),
                    regulation="FSSAI (Labelling and Display) Regulations, 2020 — Reg. 5(14)",
                )
            )
        elif confirmed:
            fssai_checks.append(
                FssaiCheckItem(
                    check_name="Major Allergen Declaration",
                    status="passed",
                    detail=f"Confirmed label allergen(s): {', '.join(a.name for a in confirmed)}.",
                    regulation="FSSAI (Labelling and Display) Regulations, 2020 — Reg. 5(14)",
                )
            )

        # Detect conflicting allergen claims (e.g., "gluten-free" alongside wheat/gluten)
        if re.search(r"\bgluten[-\s]+free\b", raw_lower) and (
            any("gluten" in a.name or "wheat" in a.name for a in confirmed + inferred)
        ):
            fssai_checks.append(
                FssaiCheckItem(
                    check_name="Conflicting Allergen Claim",
                    status="attention",
                    detail="Text contains a 'gluten-free' claim alongside gluten/wheat ingredients or declarations.",
                    regulation="FSSAI (Labelling and Display) Regulations, 2020 — Reg. 5(14)",
                )
            )

    notes = [
        "Confirmed label declarations, 'may contain' traces, and ingredient-inferred allergens are kept strictly separate.",
        "Absence of allergen tags does not guarantee a product is allergen-free when label data is incomplete.",
    ]

    return AllergenRegulatoryResponse(
        product_id=product.id,
        confirmed_allergens=confirmed,
        inferred_allergens=inferred,
        may_contain_warnings=may_contain,
        fssai_checks=fssai_checks,
        notes=notes,
    )
