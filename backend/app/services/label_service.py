"""Service layer for label upload, human-in-the-loop correction, and Phase 1 integration."""

import os
import tempfile
import uuid
from datetime import datetime, timezone
from decimal import Decimal
from typing import Any, Dict, List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.ingredient import Allergen, ProductAllergen
from app.models.label import LabelUpload
from app.models.product import FoodProduct, NutritionFacts
from app.models.user import User
from app.schemas.label import (
    LabelConfirmResponse,
    LabelCorrectionRequest,
    LabelExtractionPayload,
    LabelUploadResponse,
)
from app.services.analysis_orchestrator import run_full_analysis
from app.services.image_preprocessor import validate_and_preprocess_image
from app.services.label_extractor import extract_label_structure
from app.services.ocr_engine import BaseOCREngine, get_ocr_engine
from app.services.product_service import get_product_by_id


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _to_decimal(value: Optional[float]) -> Optional[Decimal]:
    if value is None:
        return None
    return Decimal(str(round(value, 2)))


def to_label_response(record: LabelUpload) -> LabelUploadResponse:
    """Serialize a LabelUpload ORM record into LabelUploadResponse."""
    return LabelUploadResponse(
        label_id=record.id,
        status=record.status,
        original_filename=record.original_filename,
        mime_type=record.mime_type,
        file_size_bytes=record.file_size_bytes,
        image_width=record.image_width,
        image_height=record.image_height,
        ocr_engine=record.ocr_engine,
        product_id=record.product_id,
        created_at=record.created_at,
        updated_at=record.updated_at,
        confirmed_at=record.confirmed_at,
        extraction=LabelExtractionPayload(**record.extracted_data_json),
        corrected_data=record.corrected_data_json,
    )


def process_label_upload(
    db: Session,
    raw_bytes: bytes,
    filename: str,
    content_type: Optional[str],
    user: Optional[User] = None,
    ocr_engine: Optional[BaseOCREngine] = None,
) -> LabelUpload:
    """Validate, preprocess, OCR-extract, and persist a food label upload."""
    preprocessed = validate_and_preprocess_image(
        raw_bytes=raw_bytes,
        declared_content_type=content_type,
        original_filename=filename,
    )

    engine = ocr_engine or get_ocr_engine()

    # Safe temporary file handling (removed immediately after OCR completes)
    with tempfile.TemporaryDirectory(prefix="nutritrace_ocr_") as tmp_dir:
        tmp_path = os.path.join(tmp_dir, preprocessed.stored_filename)
        preprocessed.processed_image.save(tmp_path)
        lines = engine.extract_lines(preprocessed.processed_image)

    extraction = extract_label_structure(engine.name, lines)
    safe_orig = os.path.basename(filename or "label_upload")[:255]

    record = LabelUpload(
        user_id=user.id if user is not None else None,
        original_filename=safe_orig,
        stored_filename=preprocessed.stored_filename,
        mime_type=preprocessed.mime_type,
        file_size_bytes=preprocessed.file_size_bytes,
        image_width=preprocessed.original_width,
        image_height=preprocessed.original_height,
        ocr_engine=engine.name,
        status="extracted",
        raw_ocr_text=extraction.raw_ocr_text,
        raw_ocr_lines_json=[l.model_dump() for l in lines],
        extracted_data_json=extraction.model_dump(mode="json"),
        corrected_data_json=None,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def get_label_by_id(db: Session, label_id: uuid.UUID) -> Optional[LabelUpload]:
    """Fetch a LabelUpload record by ID."""
    return db.scalar(select(LabelUpload).where(LabelUpload.id == label_id))


def apply_label_corrections(
    db: Session,
    record: LabelUpload,
    corrections: LabelCorrectionRequest,
) -> LabelUpload:
    """Store user-submitted corrections without overwriting raw OCR provenance."""
    existing = dict(record.corrected_data_json or {})
    updates = corrections.model_dump(exclude_unset=True)
    existing.update(updates)

    record.corrected_data_json = existing
    record.status = "corrected"
    db.commit()
    db.refresh(record)
    return record


def _get_or_create_allergen(db: Session, name: str) -> Allergen:
    normalized = name.strip().lower()
    existing = db.scalar(select(Allergen).where(Allergen.name == normalized))
    if existing is not None:
        return existing
    is_major = any(
        kw in normalized
        for kw in ("gluten", "wheat", "milk", "soy", "peanut", "nut", "egg", "fish", "sulphite", "sulfite")
    )
    allergen = Allergen(name=normalized, fssai_major_allergen=is_major)
    db.add(allergen)
    db.flush()
    return allergen


def confirm_label_and_analyze(
    db: Session,
    record: LabelUpload,
    user: Optional[User] = None,
) -> LabelConfirmResponse:
    """Promote verified/corrected OCR fields into FoodProduct and run Phase 1 analysis."""
    extraction = LabelExtractionPayload(**record.extracted_data_json)
    corr: Dict[str, Any] = dict(record.corrected_data_json or {})

    product_name = (
        corr.get("product_name")
        or extraction.product_info.product_name.value
        or f"Uploaded Label ({record.original_filename})"
    )
    brand = corr.get("brand", extraction.product_info.brand.value)
    barcode = corr.get("barcode", extraction.product_info.barcode.value)
    serving_text = corr.get("serving_size_text", extraction.nutrition.serving_size_text)
    serving_g = corr.get("serving_size_g", extraction.nutrition.serving_size_g)
    raw_ingredients = corr.get(
        "raw_ingredients_text", extraction.ingredients.raw_ingredients_text
    )

    product = FoodProduct(
        barcode=barcode[:64] if barcode else None,
        name=str(product_name)[:255],
        brand=str(brand)[:255] if brand else None,
        serving_size_text=str(serving_text)[:100] if serving_text else None,
        serving_size_g=_to_decimal(serving_g),
        raw_ingredients_text=raw_ingredients,
        data_source="ocr_verified",
    )
    db.add(product)
    db.flush()

    basis = corr.get("nutrition_basis") or extraction.nutrition.basis
    if basis not in ("per_100g", "per_serving"):
        basis = "per_100g"

    facts = NutritionFacts(
        product_id=product.id,
        basis=basis,
        calories_kcal=_to_decimal(corr.get("calories_kcal", extraction.nutrition.calories_kcal)),
        protein_g=_to_decimal(corr.get("protein_g", extraction.nutrition.protein_g)),
        carbohydrates_g=_to_decimal(
            corr.get("carbohydrates_g", extraction.nutrition.carbohydrates_g)
        ),
        sugar_g=_to_decimal(corr.get("total_sugars_g", extraction.nutrition.total_sugars_g)),
        total_fat_g=_to_decimal(corr.get("total_fat_g", extraction.nutrition.total_fat_g)),
        saturated_fat_g=_to_decimal(
            corr.get("saturated_fat_g", extraction.nutrition.saturated_fat_g)
        ),
        sodium_mg=_to_decimal(corr.get("sodium_mg", extraction.nutrition.sodium_mg)),
        dietary_fiber_g=_to_decimal(
            corr.get("dietary_fiber_g", extraction.nutrition.dietary_fiber_g)
        ),
    )
    db.add(facts)

    contains_list: List[str] = corr.get(
        "contains_allergens", extraction.allergens.contains_statements
    )
    may_contain_list: List[str] = corr.get(
        "may_contain_allergens", extraction.allergens.may_contain_statements
    )
    seen_pairs: set[tuple[str, str]] = set()
    for name in contains_list:
        norm = name.strip().lower()
        if norm and (norm, "confirmed_label") not in seen_pairs:
            seen_pairs.add((norm, "confirmed_label"))
            allergen = _get_or_create_allergen(db, norm)
            db.add(
                ProductAllergen(
                    product_id=product.id,
                    allergen_id=allergen.id,
                    presence_type="confirmed_label",
                )
            )
    for name in may_contain_list:
        norm = name.strip().lower()
        if norm and (norm, "may_contain") not in seen_pairs:
            seen_pairs.add((norm, "may_contain"))
            allergen = _get_or_create_allergen(db, norm)
            db.add(
                ProductAllergen(
                    product_id=product.id,
                    allergen_id=allergen.id,
                    presence_type="may_contain",
                )
            )

    now = _utcnow()
    record.product_id = product.id
    record.status = "confirmed"
    record.confirmed_at = now
    db.commit()

    loaded_product = get_product_by_id(db, product.id)
    assert loaded_product is not None
    analysis = run_full_analysis(db, loaded_product, user=user)

    return LabelConfirmResponse(
        label_id=record.id,
        product_id=product.id,
        status=record.status,
        confirmed_at=now,
        analysis=analysis,
    )
