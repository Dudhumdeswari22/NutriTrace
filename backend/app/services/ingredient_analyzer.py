"""Ingredient intelligence analyzer."""

from app.models.product import FoodProduct
from app.schemas.analysis import (
    AnalyzedIngredientItem,
    IngredientAnalysisResponse,
    SourceCitation,
)
from app.services.ingredient_normalizer import (
    load_ingredients_dataset,
    normalize_ingredients_list,
)


def analyze_ingredients(product: FoodProduct) -> IngredientAnalysisResponse:
    """Normalize and analyze all ingredients for a product."""
    dataset = load_ingredients_dataset()
    dataset_version = str(dataset.get("version", "1.0.0"))
    raw_text = (product.raw_ingredients_text or "").strip()

    if not raw_text:
        return IngredientAnalysisResponse(
            product_id=product.id,
            raw_ingredients_present=False,
            total_ingredients=0,
            known_ingredients=0,
            unknown_ingredients=0,
            dataset_version=dataset_version,
            items=[],
            notes=[
                "Ingredient list is not available for this product; "
                "ingredient normalization and additive checks could not be performed."
            ],
        )

    normalized = normalize_ingredients_list(raw_text)
    items: list[AnalyzedIngredientItem] = []
    known_count = 0

    for idx, entry in enumerate(normalized, start=1):
        if entry["known"]:
            known_count += 1
        src = entry.get("source")
        items.append(
            AnalyzedIngredientItem(
                position=idx,
                original_text=entry["original_text"],
                normalized_name=entry["normalized_name"],
                ins_e_number=entry.get("ins_e_number"),
                known=entry["known"],
                categories=entry["categories"],
                function_explanation=entry["function_explanation"],
                regulatory_status=entry["regulatory_status"],
                regulatory_note=entry["regulatory_note"],
                nova_marker=entry.get("nova_marker"),
                dietary_flags=entry.get("dietary_flags", {}),
                source=SourceCitation(**src) if src else None,
            )
        )

    unknown_count = len(items) - known_count
    notes = [
        "Original label wording is preserved alongside normalized names and INS/E-number equivalents."
    ]
    if unknown_count > 0:
        notes.append(
            f"{unknown_count} ingredient(s) were not found in the curated reference dataset "
            "and are marked as 'Insufficient evidence' rather than assumed harmful."
        )

    return IngredientAnalysisResponse(
        product_id=product.id,
        raw_ingredients_present=True,
        total_ingredients=len(items),
        known_ingredients=known_count,
        unknown_ingredients=unknown_count,
        dataset_version=dataset_version,
        items=items,
        notes=notes,
    )
