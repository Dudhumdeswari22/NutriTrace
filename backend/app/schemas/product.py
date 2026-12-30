"""Pydantic schemas for food products, nutrition facts, packaging, and comparison."""

import uuid
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class NutritionFactsResponse(BaseModel):
    """Normalized nutrition facts; missing values remain None (never 0)."""

    model_config = ConfigDict(from_attributes=True)

    basis: str
    calories_kcal: Optional[float] = None
    protein_g: Optional[float] = None
    carbohydrates_g: Optional[float] = None
    sugar_g: Optional[float] = None
    total_fat_g: Optional[float] = None
    saturated_fat_g: Optional[float] = None
    sodium_mg: Optional[float] = None
    dietary_fiber_g: Optional[float] = None


class ProductAllergenResponse(BaseModel):
    """Allergen entry with explicit provenance (confirmed_label vs inferred)."""

    name: str
    fssai_major_allergen: bool
    presence_type: str


class PackagingInfoResponse(BaseModel):
    """Supported packaging metadata with explicit limitations."""

    packaging_type: Optional[str] = None
    packaging_material: Optional[str] = None
    recyclability_info: Optional[str] = None
    data_source: str
    limitations: str


class ProductSummaryResponse(BaseModel):
    """Compact product representation for search results."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    barcode: Optional[str] = None
    name: str
    brand: Optional[str] = None
    image_url: Optional[str] = None
    serving_size_text: Optional[str] = None
    data_source: str
    result_origin: str = "cached"  # live | cached
    has_ingredients: bool = False
    has_nutrition: bool = False
    nutrition_facts: Optional[NutritionFactsResponse] = None


class ProductDetailResponse(BaseModel):
    """Full normalized product details including nutrition, ingredients, allergens, and packaging."""

    id: uuid.UUID
    barcode: Optional[str] = None
    name: str
    brand: Optional[str] = None
    image_url: Optional[str] = None
    serving_size_text: Optional[str] = None
    serving_size_g: Optional[float] = None
    raw_ingredients_text: Optional[str] = None
    data_source: str
    created_at: datetime
    nutrition_facts: Optional[NutritionFactsResponse] = None
    allergens: List[ProductAllergenResponse] = Field(default_factory=list)
    packaging: PackagingInfoResponse


class ProductSearchResponse(BaseModel):
    """Paginated product search response with optional external-source warnings."""

    query: str
    page: int
    page_size: int
    total_returned: int
    source_status: str = "live"  # live | cached_fallback | unavailable
    items: List[ProductSummaryResponse]
    warnings: List[str] = Field(default_factory=list)


class ProductCompareRequest(BaseModel):
    """Request payload for comparing 2 to 6 products on a standardized basis."""

    product_ids: List[uuid.UUID] = Field(..., min_length=2, max_length=6)


class ProductComparisonItem(BaseModel):
    """Single product column in a standardized comparison response."""

    id: uuid.UUID
    barcode: Optional[str] = None
    name: str
    brand: Optional[str] = None
    serving_size_text: Optional[str] = None
    serving_size_g: Optional[float] = None
    data_source: str
    nutrition_facts: Optional[NutritionFactsResponse] = None
    packaging: PackagingInfoResponse


class ProductCompareResponse(BaseModel):
    """Standardized multi-product comparison response."""

    basis: str = "per_100g"
    products: List[ProductComparisonItem]
    notes: List[str] = Field(default_factory=list)
