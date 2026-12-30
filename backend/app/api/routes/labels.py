"""Food label upload, OCR extraction, and human verification endpoints."""

import uuid
from typing import Optional

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.api.deps import get_optional_current_user
from app.db.session import get_db
from app.models.label import LabelUpload
from app.models.user import User
from app.schemas.label import (
    LabelConfirmResponse,
    LabelCorrectionRequest,
    LabelExtractionPayload,
    LabelUploadResponse,
)
from app.services.image_preprocessor import ImageValidationError
from app.services.label_service import (
    apply_label_corrections,
    confirm_label_and_analyze,
    get_label_by_id,
    process_label_upload,
    to_label_response,
)
from app.services.ocr_engine import OCREngineError

router = APIRouter(prefix="/labels", tags=["labels"])


def _require_owned_label(
    db: Session,
    label_id: uuid.UUID,
    current_user: Optional[User],
) -> LabelUpload:
    record = get_label_by_id(db, label_id)
    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Label '{label_id}' not found.",
        )
    if record.user_id is not None:
        if current_user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authentication required to access this uploaded label.",
            )
        if current_user.id != record.user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to access this uploaded label.",
            )
    return record


@router.post("/upload", response_model=LabelUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_label_endpoint(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
) -> LabelUploadResponse:
    """Upload a food product label image (JPG/JPEG/PNG) and run local OCR extraction."""
    raw_bytes = await file.read()
    try:
        record = process_label_upload(
            db=db,
            raw_bytes=raw_bytes,
            filename=file.filename or "label.png",
            content_type=file.content_type,
            user=current_user,
        )
    except ImageValidationError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc
    except OCREngineError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"OCR processing failed: {exc}",
        ) from exc

    return to_label_response(record)


@router.get("/{label_id}", response_model=LabelUploadResponse)
def get_label_endpoint(
    label_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
) -> LabelUploadResponse:
    """Retrieve uploaded label metadata, extraction payload, and any user corrections."""
    record = _require_owned_label(db, label_id, current_user)
    return to_label_response(record)


@router.get("/{label_id}/extraction", response_model=LabelExtractionPayload)
def get_label_extraction_endpoint(
    label_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
) -> LabelExtractionPayload:
    """Retrieve structured OCR extraction and field-level confidence for a label."""
    record = _require_owned_label(db, label_id, current_user)
    return LabelExtractionPayload(**record.extracted_data_json)


@router.put("/{label_id}/corrections", response_model=LabelUploadResponse)
def update_label_corrections_endpoint(
    label_id: uuid.UUID,
    payload: LabelCorrectionRequest,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
) -> LabelUploadResponse:
    """Submit manual human corrections for OCR-extracted fields before confirmation."""
    record = _require_owned_label(db, label_id, current_user)
    if record.status == "confirmed":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Label has already been confirmed and linked to a product.",
        )
    updated = apply_label_corrections(db, record, payload)
    return to_label_response(updated)


@router.post("/{label_id}/confirm", response_model=LabelConfirmResponse)
def confirm_label_endpoint(
    label_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
) -> LabelConfirmResponse:
    """Confirm verified label data, persist as a FoodProduct, and run Phase 1 analysis."""
    record = _require_owned_label(db, label_id, current_user)
    if record.status == "confirmed":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Label has already been confirmed.",
        )
    return confirm_label_and_analyze(db, record, user=current_user)
