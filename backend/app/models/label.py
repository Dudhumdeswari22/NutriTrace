"""Food label upload and OCR extraction ORM model."""

import uuid
from datetime import datetime, timezone
from typing import Any, Optional

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, GUID, JSONBCompat


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class LabelUpload(Base):
    """Stores uploaded food label metadata, raw OCR output, and human corrections."""

    __tablename__ = "label_uploads"

    id: Mapped[uuid.UUID] = mapped_column(GUID(), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True
    )
    product_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        GUID(), ForeignKey("food_products.id", ondelete="SET NULL"), nullable=True, index=True
    )
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    stored_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    mime_type: Mapped[str] = mapped_column(String(64), nullable=False)
    file_size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    image_width: Mapped[int] = mapped_column(Integer, nullable=False)
    image_height: Mapped[int] = mapped_column(Integer, nullable=False)
    ocr_engine: Mapped[str] = mapped_column(String(64), nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="extracted", nullable=False)
    raw_ocr_text: Mapped[str] = mapped_column(Text, default="", nullable=False)
    raw_ocr_lines_json: Mapped[list[dict[str, Any]]] = mapped_column(
        JSONBCompat(), default=list, nullable=False
    )
    extracted_data_json: Mapped[dict[str, Any]] = mapped_column(
        JSONBCompat(), default=dict, nullable=False
    )
    corrected_data_json: Mapped[Optional[dict[str, Any]]] = mapped_column(
        JSONBCompat(), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False
    )
    confirmed_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
