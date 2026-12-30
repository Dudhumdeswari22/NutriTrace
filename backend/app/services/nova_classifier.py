"""Complete-product NOVA classification (Groups 1-4 or insufficient_evidence)."""

import json
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List

from app.models.product import FoodProduct
from app.schemas.analysis import IngredientAnalysisResponse, NovaClassificationResponse

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


@lru_cache
def load_nova_rules() -> Dict[str, Any]:
    """Load versioned FAO NOVA classification rules."""
    path = DATA_DIR / "nova_rules.json"
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def classify_nova(
    product: FoodProduct,
    ingredient_analysis: IngredientAnalysisResponse,
) -> NovaClassificationResponse:
    """Classify the complete food product into NOVA Groups 1-4 or insufficient_evidence."""
    rules = load_nova_rules()
    source = str(rules["source"])
    version = str(rules["source_version"])
    groups = rules["groups"]

    if not ingredient_analysis.raw_ingredients_present or ingredient_analysis.total_ingredients == 0:
        return NovaClassificationResponse(
            product_id=product.id,
            nova_group=None,
            group_name="Unable to classify reliably",
            status="insufficient_evidence",
            reasoning=(
                "Complete ingredient declaration is unavailable for this product, "
                "so a reliable complete-product NOVA classification cannot be made."
            ),
            evidence_markers=[],
            source=source,
            version=version,
        )

    items = ingredient_analysis.items
    markers = [item.nova_marker for item in items]

    industrial_items = [
        item.normalized_name
        for item in items
        if item.nova_marker == "industrial_formulation"
    ]
    cosmetic_items = [
        item.normalized_name
        for item in items
        if item.nova_marker == "cosmetic_additive"
    ]
    culinary_items = [
        item.normalized_name
        for item in items
        if item.nova_marker == "processed_culinary_ingredient"
    ]
    base_items = [
        item.normalized_name
        for item in items
        if item.nova_marker in {"base_food", "culinary_ingredient"}
    ]

    # Group 4: Presence of industrial formulations or cosmetic additives in a multi-ingredient product
    if industrial_items or (cosmetic_items and len(items) >= 3):
        evidence = [f"Industrial formulation: {n}" for n in industrial_items] + [
            f"Cosmetic/texturizing additive: {n}" for n in cosmetic_items
        ]
        return NovaClassificationResponse(
            product_id=product.id,
            nova_group=4,
            group_name=groups["4"]["name"],
            status="classified",
            reasoning=(
                "Classified as NOVA Group 4 based on the complete product formulation "
                "containing industrial food substances and/or cosmetic additives "
                f"({', '.join(industrial_items + cosmetic_items)})."
            ),
            evidence_markers=evidence,
            source=source,
            version=version,
        )

    # If fewer than half of the ingredients are recognized (and no Group 4 markers were found),
    # refuse to guess Groups 1-3 from partial information.
    known_ratio = ingredient_analysis.known_ingredients / max(1, ingredient_analysis.total_ingredients)
    if ingredient_analysis.known_ingredients == 0 or known_ratio < 0.5:
        return NovaClassificationResponse(
            product_id=product.id,
            nova_group=None,
            group_name="Unable to classify reliably",
            status="insufficient_evidence",
            reasoning=(
                "Too few listed ingredients matched the curated NOVA marker dataset; "
                "refusing to auto-classify without sufficient complete-product evidence."
            ),
            evidence_markers=[],
            source=source,
            version=version,
        )

    # Group 3: Base/culinary foods combined with salt, sugar, or oil (no cosmetic/industrial markers)
    if base_items and culinary_items:
        evidence = [f"Base/culinary food: {n}" for n in base_items] + [
            f"Processed culinary ingredient: {n}" for n in culinary_items
        ]
        return NovaClassificationResponse(
            product_id=product.id,
            nova_group=3,
            group_name=groups["3"]["name"],
            status="classified",
            reasoning=(
                "Classified as NOVA Group 3 because the product combines whole/culinary foods "
                "with processed culinary ingredients (such as salt, sugar, or oil) without "
                "detected industrial formulations or cosmetic additives."
            ),
            evidence_markers=evidence,
            source=source,
            version=version,
        )

    # Group 2: Single processed culinary ingredient (e.g., pure oil, sugar, salt)
    if len(items) == 1 and markers[0] == "processed_culinary_ingredient":
        return NovaClassificationResponse(
            product_id=product.id,
            nova_group=2,
            group_name=groups["2"]["name"],
            status="classified",
            reasoning=(
                f"Classified as NOVA Group 2 because the product consists solely of a "
                f"processed culinary ingredient ({items[0].normalized_name})."
            ),
            evidence_markers=[f"Processed culinary ingredient: {items[0].normalized_name}"],
            source=source,
            version=version,
        )

    # Group 1: Single/minimal base foods with no added culinary or industrial ingredients
    if base_items and not culinary_items and not industrial_items and not cosmetic_items:
        return NovaClassificationResponse(
            product_id=product.id,
            nova_group=1,
            group_name=groups["1"]["name"],
            status="classified",
            reasoning=(
                "Classified as NOVA Group 1 because only minimally processed base foods "
                "were detected with no added salt, sugar, oils, or additives."
            ),
            evidence_markers=[f"Minimally processed food: {n}" for n in base_items],
            source=source,
            version=version,
        )

    return NovaClassificationResponse(
        product_id=product.id,
        nova_group=None,
        group_name="Unable to classify reliably",
        status="insufficient_evidence",
        reasoning=(
            "Available ingredient markers are mixed or incomplete; "
            "product cannot be reliably assigned to a single NOVA group."
        ),
        evidence_markers=[f"Known ingredient: {i.normalized_name}" for i in items if i.known],
        source=source,
        version=version,
    )
