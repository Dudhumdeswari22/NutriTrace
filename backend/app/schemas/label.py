"""Versioned Pydantic v2 schemas for food label upload, OCR extraction, and human verification."""

import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field

from app.schemas.analysis import FullProductAnalysisResponse


class OCRLineBox(BaseModel):
    """Single OCR-detected text line with bounding box and confidence score."""

    text: str
    confidence: float = Field(..., ge=0.0, le=1.0)
    bbox: Optional[List[List[float]]] = None


class ExtractedField(BaseModel):
    """Field-level extraction with raw OCR text, confidence, and verification status."""

    value: Optional[str] = None
    raw_text: Optional[str] = None
    confidence: float = Field(0.0, ge=0.0, le=1.0)
    status: str = "missing"  # extracted | low_confidence | missing | user_corrected
    bbox: Optional[List[List[float]]] = None


class ExtractedProductInfo(BaseModel):
    """Product metadata extracted from a food label."""

    product_name: ExtractedField = Field(default_factory=ExtractedField)
    brand: ExtractedField = Field(default_factory=ExtractedField)
    net_quantity: ExtractedField = Field(default_factory=ExtractedField)
    manufacturer: ExtractedField = Field(default_factory=ExtractedField)
    fssai_license: ExtractedField = Field(default_factory=ExtractedField)
    barcode: ExtractedField = Field(default_factory=ExtractedField)


class ExtractedNutritionTable(BaseModel):
    """Structured nutrition values extracted from label; missing values remain None."""

    basis: str = "per_100g"  # per_100g | per_serving | unknown
    serving_size_text: Optional[str] = None
    serving_size_g: Optional[float] = None
    calories_kcal: Optional[float] = None
    protein_g: Optional[float] = None
    carbohydrates_g: Optional[float] = None
    total_sugars_g: Optional[float] = None
    added_sugars_g: Optional[float] = None
    total_fat_g: Optional[float] = None
    saturated_fat_g: Optional[float] = None
    trans_fat_g: Optional[float] = None
    dietary_fiber_g: Optional[float] = None
    sodium_mg: Optional[float] = None
    per_serving_values: Dict[str, Optional[float]] = Field(default_factory=dict)
    raw_lines: List[str] = Field(default_factory=list)
    confidence: float = Field(0.0, ge=0.0, le=1.0)
    field_confidences: Dict[str, float] = Field(default_factory=dict)


class ExtractedIngredientsBlock(BaseModel):
    """Extracted ingredient declaration with compound items, INS/E-numbers, and percentages."""

    raw_ingredients_text: Optional[str] = None
    parsed_items: List[Dict[str, Any]] = Field(default_factory=list)
    ins_e_numbers: List[str] = Field(default_factory=list)
    declared_percentages: Dict[str, str] = Field(default_factory=dict)
    confidence: float = Field(0.0, ge=0.0, le=1.0)
    raw_lines: List[str] = Field(default_factory=list)


class ExtractedAllergenBlock(BaseModel):
    """Extracted allergen statements separated by provenance."""

    contains_statements: List[str] = Field(default_factory=list)
    may_contain_statements: List[str] = Field(default_factory=list)
    raw_lines: List[str] = Field(default_factory=list)
    confidence: float = Field(0.0, ge=0.0, le=1.0)


class ExtractionValidationReport(BaseModel):
    """Validation summary flagging low-confidence and missing fields."""

    validation_status: str  # needs_review | low_confidence | incomplete | verified
    requires_human_verification: bool = True
    overall_confidence: float = Field(0.0, ge=0.0, le=1.0)
    low_confidence_fields: List[str] = Field(default_factory=list)
    missing_fields: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)


class LabelExtractionPayload(BaseModel):
    """Versioned structured extraction output from OCR."""

    schema_version: str = "1.0.0"
    ocr_engine: str
    raw_ocr_text: str
    product_info: ExtractedProductInfo
    nutrition: ExtractedNutritionTable
    ingredients: ExtractedIngredientsBlock
    allergens: ExtractedAllergenBlock
    validation: ExtractionValidationReport


class LabelUploadResponse(BaseModel):
    """Response returned on label upload and GET /labels/{label_id}."""

    label_id: uuid.UUID
    status: str
    original_filename: str
    mime_type: str
    file_size_bytes: int
    image_width: int
    image_height: int
    ocr_engine: str
    product_id: Optional[uuid.UUID] = None
    created_at: datetime
    updated_at: datetime
    confirmed_at: Optional[datetime] = None
    extraction: LabelExtractionPayload
    corrected_data: Optional[Dict[str, Any]] = None


class LabelCorrectionRequest(BaseModel):
    """Human-in-the-loop corrections submitted before confirming a product."""

    product_name: Optional[str] = Field(None, min_length=1, max_length=255)
    brand: Optional[str] = Field(None, max_length=255)
    net_quantity: Optional[str] = Field(None, max_length=100)
    manufacturer: Optional[str] = Field(None, max_length=255)
    fssai_license: Optional[str] = Field(None, max_length=64)
    barcode: Optional[str] = Field(None, max_length=64)
    serving_size_text: Optional[str] = Field(None, max_length=100)
    serving_size_g: Optional[float] = Field(None, gt=0)
    raw_ingredients_text: Optional[str] = None
    contains_allergens: Optional[List[str]] = None
    may_contain_allergens: Optional[List[str]] = None
    nutrition_basis: Optional[str] = Field(None, pattern="^(per_100g|per_serving)$")
    calories_kcal: Optional[float] = Field(None, ge=0)
    protein_g: Optional[float] = Field(None, ge=0)
    carbohydrates_g: Optional[float] = Field(None, ge=0)
    total_sugars_g: Optional[float] = Field(None, ge=0)
    total_fat_g: Optional[float] = Field(None, ge=0)
    saturated_fat_g: Optional[float] = Field(None, ge=0)
    dietary_fiber_g: Optional[float] = Field(None, ge=0)
    sodium_mg: Optional[float] = Field(None, ge=0)


class LabelConfirmResponse(BaseModel):
    """Response after user confirms OCR/corrected data and Phase 1 analysis runs."""

    label_id: uuid.UUID
    product_id: uuid.UUID
    status: str
    confirmed_at: datetime
    analysis: FullProductAnalysisResponse
