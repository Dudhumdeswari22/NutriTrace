"""Product search, barcode lookup, detail, and comparison endpoints."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.product import (
    ProductCompareRequest,
    ProductCompareResponse,
    ProductDetailResponse,
    ProductSearchResponse,
)
from app.services.openfoodfacts_service import OpenFoodFactsError
from app.services.product_service import (
    build_comparison_items,
    get_product_by_barcode,
    get_product_by_id,
    search_products,
    to_product_detail,
    to_product_summary,
)

router = APIRouter(prefix="/products", tags=["products"])


@router.get("/search", response_model=ProductSearchResponse)
def search_products_endpoint(
    q: str = Query(..., min_length=1, max_length=120, description="Product name, brand, or barcode"),
    page: int = Query(1, ge=1, le=50),
    page_size: int = Query(20, ge=1, le=50),
    db: Session = Depends(get_db),
) -> ProductSearchResponse:
    """Search products across local cache and Open Food Facts."""
    items_with_origin, warnings, source_status = search_products(
        db, q, page=page, page_size=page_size
    )
    summaries = [
        to_product_summary(p, result_origin=origin) for p, origin in items_with_origin
    ]
    return ProductSearchResponse(
        query=q.strip(),
        page=page,
        page_size=page_size,
        total_returned=len(summaries),
        source_status=source_status,
        items=summaries,
        warnings=warnings,
    )


@router.get("/barcode/{barcode}", response_model=ProductDetailResponse)
def lookup_barcode_endpoint(
    barcode: str,
    db: Session = Depends(get_db),
) -> ProductDetailResponse:
    """Lookup a product by EAN/UPC barcode (local cache first, then Open Food Facts)."""
    cleaned = barcode.strip()
    if not cleaned or not cleaned.replace("-", "").isalnum():
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Invalid barcode format. Provide an alphanumeric EAN/UPC barcode.",
        )

    try:
        product, _ = get_product_by_barcode(db, cleaned)
    except OpenFoodFactsError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc),
        ) from exc

    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Product not found for barcode '{cleaned}'. You can upload a label image for OCR instead.",
        )

    return to_product_detail(product)


@router.post("/compare", response_model=ProductCompareResponse)
def compare_products_endpoint(
    payload: ProductCompareRequest,
    db: Session = Depends(get_db),
) -> ProductCompareResponse:
    """Compare 2 to 6 products on standardized per-100g nutrition and packaging."""
    items, missing_ids = build_comparison_items(db, payload.product_ids)
    if missing_ids:
        missing_str = ", ".join(str(pid) for pid in missing_ids)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"One or more products were not found: {missing_str}",
        )

    return ProductCompareResponse(
        basis="per_100g",
        products=items,
        notes=[
            "Values are compared on a standardized per-100g basis where available.",
            "Missing nutrient values remain null and are never substituted with 0.",
            "Comparison is informational only and does not claim any product is universally healthier.",
        ],
    )


@router.get("/{product_id}", response_model=ProductDetailResponse)
def get_product_detail_endpoint(
    product_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> ProductDetailResponse:
    """Fetch normalized product details, nutrition, ingredients, allergens, and packaging."""
    product = get_product_by_id(db, product_id)
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Product '{product_id}' not found.",
        )
    return to_product_detail(product)
