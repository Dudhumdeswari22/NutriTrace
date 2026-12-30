"""Pydantic v2 schemas for deterministic NutriTrace product analyses."""

import uuid
from datetime import datetime
from typing import Dict, List, Optional

from pydantic import BaseModel, Field


class SourceCitation(BaseModel):
    """Traceable reference for a deterministic rule or dataset entry."""

    org: str
    title: str
    version: str
    url: Optional[str] = None


class AnalyzedIngredientItem(BaseModel):
    """Normalized ingredient with preserved label wording and regulatory metadata."""

    position: int
    original_text: str
    normalized_name: str
    ins_e_number: Optional[str] = None
    known: bool
    categories: List[str] = Field(default_factory=list)
    function_explanation: str
    regulatory_status: str
    regulatory_note: str
    nova_marker: Optional[str] = None
    dietary_flags: Dict[str, Optional[bool]] = Field(default_factory=dict)
    source: Optional[SourceCitation] = None


class IngredientAnalysisResponse(BaseModel):
    """Complete ingredient normalization and regulatory summary for a product."""

    product_id: uuid.UUID
    raw_ingredients_present: bool
    total_ingredients: int
    known_ingredients: int
    unknown_ingredients: int
    dataset_version: str
    items: List[AnalyzedIngredientItem] = Field(default_factory=list)
    notes: List[str] = Field(default_factory=list)


class NutrientValuePair(BaseModel):
    """Per-100g and optional per-serving values; missing values remain None."""

    per_100g: Optional[float] = None
    per_serving: Optional[float] = None
    unit: str


class NutritionThresholdFlag(BaseModel):
    """Traceable threshold evaluation for a single nutrient."""

    nutrient: str
    label: str
    value_per_100g: Optional[float] = None
    unit: str
    level: str  # low | moderate | high | good_source | high_fiber | unknown
    rule_type: str = "reference_screening_threshold"
    source: str
    daily_guideline: Optional[str] = None
    version: str
    explanation: str


class NutritionAnalysisResponse(BaseModel):
    """Deterministic nutrition summary with explicit missing-value tracking."""

    product_id: uuid.UUID
    nutrition_available: bool
    basis: str
    serving_size_text: Optional[str] = None
    serving_size_g: Optional[float] = None
    dataset_version: str
    metrics: Dict[str, NutrientValuePair] = Field(default_factory=dict)
    threshold_flags: List[NutritionThresholdFlag] = Field(default_factory=list)
    missing_nutrients: List[str] = Field(default_factory=list)
    notes: List[str] = Field(default_factory=list)


class NovaClassificationResponse(BaseModel):
    """Complete-product NOVA classification (Groups 1-4 or uncertain)."""

    product_id: uuid.UUID
    nova_group: Optional[int] = None  # 1, 2, 3, 4, or None when uncertain
    group_name: str
    status: str  # classified | insufficient_evidence
    reasoning: str
    evidence_markers: List[str] = Field(default_factory=list)
    source: str
    version: str


class AllergenEntry(BaseModel):
    """Allergen entry with explicit provenance."""

    name: str
    fssai_major_allergen: bool
    source_type: str  # confirmed_label | inferred_ingredient | may_contain


class FssaiCheckItem(BaseModel):
    """Individual FSSAI labelling check outcome."""

    check_name: str
    status: str  # passed | attention | insufficient_data
    detail: str
    regulation: str


class AllergenRegulatoryResponse(BaseModel):
    """Allergen separation and applicable FSSAI labelling checks."""

    product_id: uuid.UUID
    confirmed_allergens: List[AllergenEntry] = Field(default_factory=list)
    inferred_allergens: List[AllergenEntry] = Field(default_factory=list)
    may_contain_warnings: List[AllergenEntry] = Field(default_factory=list)
    fssai_checks: List[FssaiCheckItem] = Field(default_factory=list)
    notes: List[str] = Field(default_factory=list)


class SuitabilityCheckItem(BaseModel):
    """Single preference or health-related nutritional observation."""

    criterion: str
    category: str  # dietary_preference | health_observation
    status: str  # Suitable | Caution | Not suitable | Insufficient information
    reason: str


class DietarySuitabilityResponse(BaseModel):
    """Personalized suitability separating dietary preferences from health observations."""

    product_id: uuid.UUID
    overall_preference_status: str
    overall_health_observation_status: str
    preference_checks: List[SuitabilityCheckItem] = Field(default_factory=list)
    health_observations: List[SuitabilityCheckItem] = Field(default_factory=list)
    disclaimer: str


class EnvironmentalAssessmentResponse(BaseModel):
    """Source-supported packaging & recyclability assessment without invented scores."""

    product_id: uuid.UUID
    packaging_type: Optional[str] = None
    packaging_material: Optional[str] = None
    recyclability_info: Optional[str] = None
    recyclability_status: str  # available | partial | unavailable
    carbon_footprint_status: str = "Not available"
    data_source: str
    limitations: str


class FullProductAnalysisResponse(BaseModel):
    """Complete deterministic analysis bundle for a food product."""

    analysis_id: uuid.UUID
    product_id: uuid.UUID
    product_name: str
    created_at: datetime
    ingredients: IngredientAnalysisResponse
    nutrition: NutritionAnalysisResponse
    nova: NovaClassificationResponse
    allergen_regulatory: AllergenRegulatoryResponse
    suitability: DietarySuitabilityResponse
    environmental: EnvironmentalAssessmentResponse
    ai_explanation_text: Optional[str] = None
