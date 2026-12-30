"""Database persistence and query service for food products."""

import uuid
from decimal import Decimal
from typing import Any, Dict, List, Optional, Tuple

from sqlalchemy import or_, select
from sqlalchemy.orm import Session, selectinload

from app.models.ingredient import Allergen, ProductAllergen
from app.models.product import FoodProduct, NutritionFacts
from app.schemas.product import (
    NutritionFactsResponse,
    PackagingInfoResponse,
    ProductAllergenResponse,
    ProductComparisonItem,
    ProductDetailResponse,
    ProductSummaryResponse,
)
from app.services.openfoodfacts_service import (
    OpenFoodFactsError,
    fetch_product_by_barcode,
    search_off_products,
)

FSSAI_MAJOR_ALLERGEN_KEYWORDS = {
    "gluten",
    "wheat",
    "milk",
    "soy",
    "soybeans",
    "peanuts",
    "nuts",
    "tree nuts",
    "egg",
    "eggs",
    "fish",
    "crustaceans",
    "sulphites",
    "sulfites",
}


def _to_decimal(value: Optional[float]) -> Optional[Decimal]:
    if value is None:
        return None
    return Decimal(str(round(value, 2)))


def _to_float(value: Optional[Decimal]) -> Optional[float]:
    if value is None:
        return None
    return float(value)


def _build_packaging_info(product: FoodProduct) -> PackagingInfoResponse:
    missing_fields = []
    if not product.packaging_type:
        missing_fields.append("packaging type")
    if not product.packaging_material:
        missing_fields.append("material")
    if not product.recyclability_info:
        missing_fields.append("recyclability")

    if not missing_fields:
        limitations = (
            "Displays label/source-reported packaging metadata only; "
            "lifecycle carbon footprint is not computed."
        )
    elif len(missing_fields) == 3:
        limitations = (
            "Packaging type, material, and recyclability are not available from the source."
        )
    else:
        limitations = (
            f"Missing {', '.join(missing_fields)} from source; "
            "unsupported sustainability claims are omitted."
        )

    return PackagingInfoResponse(
        packaging_type=product.packaging_type,
        packaging_material=product.packaging_material,
        recyclability_info=product.recyclability_info,
        data_source=product.data_source,
        limitations=limitations,
    )


def _to_nutrition_response(facts: Optional[NutritionFacts]) -> Optional[NutritionFactsResponse]:
    if facts is None:
        return None
    return NutritionFactsResponse(
        basis=facts.basis,
        calories_kcal=_to_float(facts.calories_kcal),
        protein_g=_to_float(facts.protein_g),
        carbohydrates_g=_to_float(facts.carbohydrates_g),
        sugar_g=_to_float(facts.sugar_g),
        total_fat_g=_to_float(facts.total_fat_g),
        saturated_fat_g=_to_float(facts.saturated_fat_g),
        sodium_mg=_to_float(facts.sodium_mg),
        dietary_fiber_g=_to_float(facts.dietary_fiber_g),
    )


def to_product_summary(
    product: FoodProduct, result_origin: str = "cached"
) -> ProductSummaryResponse:
    """Serialize a FoodProduct ORM object to ProductSummaryResponse."""
    return ProductSummaryResponse(
        id=product.id,
        barcode=product.barcode,
        name=product.name,
        brand=product.brand,
        image_url=product.image_url,
        serving_size_text=product.serving_size_text,
        data_source=product.data_source,
        result_origin=result_origin,
        has_ingredients=bool((product.raw_ingredients_text or "").strip()),
        has_nutrition=product.nutrition_facts is not None,
        nutrition_facts=_to_nutrition_response(product.nutrition_facts),
    )


def to_product_detail(product: FoodProduct) -> ProductDetailResponse:
    """Serialize a FoodProduct ORM object to ProductDetailResponse."""
    allergens = [
        ProductAllergenResponse(
            name=pa.allergen.name,
            fssai_major_allergen=pa.allergen.fssai_major_allergen,
            presence_type=pa.presence_type,
        )
        for pa in product.allergens
        if pa.allergen is not None
    ]

    return ProductDetailResponse(
        id=product.id,
        barcode=product.barcode,
        name=product.name,
        brand=product.brand,
        image_url=product.image_url,
        serving_size_text=product.serving_size_text,
        serving_size_g=_to_float(product.serving_size_g),
        raw_ingredients_text=product.raw_ingredients_text,
        data_source=product.data_source,
        created_at=product.created_at,
        nutrition_facts=_to_nutrition_response(product.nutrition_facts),
        allergens=allergens,
        packaging=_build_packaging_info(product),
    )


def _get_or_create_allergen(db: Session, name: str) -> Allergen:
    normalized = name.strip().lower()
    existing = db.scalar(select(Allergen).where(Allergen.name == normalized))
    if existing is not None:
        return existing

    is_major = any(keyword in normalized for keyword in FSSAI_MAJOR_ALLERGEN_KEYWORDS)
    allergen = Allergen(name=normalized, fssai_major_allergen=is_major)
    db.add(allergen)
    db.flush()
    return allergen


def upsert_normalized_product(db: Session, data: Dict[str, Any]) -> FoodProduct:
    """Insert or update a normalized product record by barcode."""
    barcode = data.get("barcode")
    product: Optional[FoodProduct] = None
    if barcode:
        product = db.scalar(
            select(FoodProduct)
            .options(
                selectinload(FoodProduct.nutrition_facts),
                selectinload(FoodProduct.allergens).selectinload(ProductAllergen.allergen),
            )
            .where(FoodProduct.barcode == barcode)
        )

    if product is None:
        product = FoodProduct(
            barcode=barcode,
            name=data["name"],
            brand=data.get("brand"),
            image_url=data.get("image_url"),
            serving_size_text=data.get("serving_size_text"),
            serving_size_g=_to_decimal(data.get("serving_size_g")),
            raw_ingredients_text=data.get("raw_ingredients_text"),
            packaging_type=data.get("packaging_type"),
            packaging_material=data.get("packaging_material"),
            recyclability_info=data.get("recyclability_info"),
            data_source=data["data_source"],
        )
        db.add(product)
        db.flush()
    else:
        product.name = data["name"]
        product.brand = data.get("brand") or product.brand
        product.image_url = data.get("image_url") or product.image_url
        product.serving_size_text = data.get("serving_size_text") or product.serving_size_text
        if data.get("serving_size_g") is not None:
            product.serving_size_g = _to_decimal(data.get("serving_size_g"))
        product.raw_ingredients_text = (
            data.get("raw_ingredients_text") or product.raw_ingredients_text
        )
        product.packaging_type = data.get("packaging_type") or product.packaging_type
        product.packaging_material = data.get("packaging_material") or product.packaging_material
        product.recyclability_info = data.get("recyclability_info") or product.recyclability_info

    nut = data.get("nutrition")
    if nut is not None:
        if product.nutrition_facts is None:
            facts = NutritionFacts(
                product_id=product.id,
                basis=nut.get("basis", "per_100g"),
                calories_kcal=_to_decimal(nut.get("calories_kcal")),
                protein_g=_to_decimal(nut.get("protein_g")),
                carbohydrates_g=_to_decimal(nut.get("carbohydrates_g")),
                sugar_g=_to_decimal(nut.get("sugar_g")),
                total_fat_g=_to_decimal(nut.get("total_fat_g")),
                saturated_fat_g=_to_decimal(nut.get("saturated_fat_g")),
                sodium_mg=_to_decimal(nut.get("sodium_mg")),
                dietary_fiber_g=_to_decimal(nut.get("dietary_fiber_g")),
            )
            db.add(facts)
        else:
            facts = product.nutrition_facts
            facts.basis = nut.get("basis", facts.basis)
            facts.calories_kcal = _to_decimal(nut.get("calories_kcal"))
            facts.protein_g = _to_decimal(nut.get("protein_g"))
            facts.carbohydrates_g = _to_decimal(nut.get("carbohydrates_g"))
            facts.sugar_g = _to_decimal(nut.get("sugar_g"))
            facts.total_fat_g = _to_decimal(nut.get("total_fat_g"))
            facts.saturated_fat_g = _to_decimal(nut.get("saturated_fat_g"))
            facts.sodium_mg = _to_decimal(nut.get("sodium_mg"))
            facts.dietary_fiber_g = _to_decimal(nut.get("dietary_fiber_g"))

    allergens_data = data.get("allergens") or []
    if allergens_data:
        existing_pairs = {
            (pa.allergen.name, pa.presence_type)
            for pa in product.allergens
            if pa.allergen is not None
        }
        for item in allergens_data:
            name = item["name"].strip().lower()
            presence = item["presence_type"]
            if (name, presence) not in existing_pairs:
                allergen = _get_or_create_allergen(db, name)
                db.add(
                    ProductAllergen(
                        product_id=product.id,
                        allergen_id=allergen.id,
                        presence_type=presence,
                    )
                )
                existing_pairs.add((name, presence))

    db.commit()
    return get_product_by_id(db, product.id)  # type: ignore[return-value]


def get_product_by_id(db: Session, product_id: uuid.UUID) -> Optional[FoodProduct]:
    """Load a product with nutrition facts and allergens."""
    return db.scalar(
        select(FoodProduct)
        .options(
            selectinload(FoodProduct.nutrition_facts),
            selectinload(FoodProduct.allergens).selectinload(ProductAllergen.allergen),
        )
        .where(FoodProduct.id == product_id)
    )


def get_product_by_barcode(
    db: Session, barcode: str
) -> Tuple[Optional[FoodProduct], bool]:
    """Return (product, fetched_from_off). Checks local DB first, then Open Food Facts."""
    cleaned = barcode.strip()
    local = db.scalar(
        select(FoodProduct)
        .options(
            selectinload(FoodProduct.nutrition_facts),
            selectinload(FoodProduct.allergens).selectinload(ProductAllergen.allergen),
        )
        .where(FoodProduct.barcode == cleaned)
    )
    if local is not None:
        return local, False

    remote = fetch_product_by_barcode(cleaned)
    if remote is None:
        return None, True

    saved = upsert_normalized_product(db, remote)
    return saved, True


def search_products(
    db: Session, query: str, page: int = 1, page_size: int = 20
) -> Tuple[List[Tuple[FoodProduct, str]], List[str], str]:
    """Search Open Food Facts (live) and local DB cache, tracking result origin cleanly."""
    cleaned = query.strip()
    warnings: List[str] = []

    pattern = f"%{cleaned}%"
    offset = (page - 1) * page_size
    local_results = list(
        db.scalars(
            select(FoodProduct)
            .options(selectinload(FoodProduct.nutrition_facts))
            .where(
                or_(
                    FoodProduct.name.ilike(pattern),
                    FoodProduct.brand.ilike(pattern),
                    FoodProduct.barcode.ilike(pattern),
                )
            )
            .order_by(FoodProduct.created_at.desc())
            .offset(offset)
            .limit(page_size)
        )
    )

    combined: List[Tuple[FoodProduct, str]] = []
    seen_ids: set[uuid.UUID] = set()
    seen_barcodes: set[str] = set()
    source_status = "live"

    try:
        off_items = search_off_products(cleaned, page=page, page_size=page_size)
        for item in off_items:
            barcode = item.get("barcode")
            if barcode and barcode in seen_barcodes:
                continue
            saved = upsert_normalized_product(db, item)
            if saved.id not in seen_ids:
                combined.append((saved, "live"))
                seen_ids.add(saved.id)
                if saved.barcode:
                    seen_barcodes.add(saved.barcode)
    except OpenFoodFactsError as exc:
        if local_results:
            source_status = "cached_fallback"
            warnings.append(
                f"{exc} Showing previously retrieved product results."
            )
        else:
            source_status = "unavailable"
            warnings.append(str(exc))

    # Include any matching local products not already in live results
    for local_prod in local_results:
        if local_prod.id not in seen_ids and (
            not local_prod.barcode or local_prod.barcode not in seen_barcodes
        ):
            combined.append((local_prod, "cached"))
            seen_ids.add(local_prod.id)
            if local_prod.barcode:
                seen_barcodes.add(local_prod.barcode)

    return combined[:page_size], warnings, source_status


def build_comparison_items(
    db: Session, product_ids: List[uuid.UUID]
) -> Tuple[List[ProductComparisonItem], List[uuid.UUID]]:
    """Return comparison items in requested order and any missing product IDs."""
    products = list(
        db.scalars(
            select(FoodProduct)
            .options(selectinload(FoodProduct.nutrition_facts))
            .where(FoodProduct.id.in_(product_ids))
        )
    )
    by_id = {p.id: p for p in products}
    missing = [pid for pid in product_ids if pid not in by_id]
    if missing:
        return [], missing

    items = [
        ProductComparisonItem(
            id=by_id[pid].id,
            barcode=by_id[pid].barcode,
            name=by_id[pid].name,
            brand=by_id[pid].brand,
            serving_size_text=by_id[pid].serving_size_text,
            serving_size_g=_to_float(by_id[pid].serving_size_g),
            data_source=by_id[pid].data_source,
            nutrition_facts=_to_nutrition_response(by_id[pid].nutrition_facts),
            packaging=_build_packaging_info(by_id[pid]),
        )
        for pid in product_ids
    ]
    return items, []
