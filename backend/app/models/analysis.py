"""Product analyses, NOVA assessments, saved products, and history ORM models."""

import uuid
from datetime import datetime, timezone
from typing import Any, Optional

from sqlalchemy import DateTime, ForeignKey, SmallInteger, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, GUID, JSONBCompat


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class ProductAnalysis(Base):
    """Persisted deterministic analysis output and optional grounded AI explanation."""

    __tablename__ = "product_analyses"

    id: Mapped[uuid.UUID] = mapped_column(GUID(), primary_key=True, default=uuid.uuid4)
    product_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("food_products.id", ondelete="CASCADE"), nullable=False, index=True
    )
    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True
    )
    nutrition_summary_json: Mapped[dict[str, Any]] = mapped_column(JSONBCompat(), nullable=False)
    suitability_result_json: Mapped[dict[str, Any]] = mapped_column(JSONBCompat(), nullable=False)
    risk_summary_json: Mapped[dict[str, Any]] = mapped_column(JSONBCompat(), nullable=False)
    ai_explanation_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )

    nova_assessment: Mapped[Optional["NovaAssessment"]] = relationship(
        back_populates="analysis",
        uselist=False,
        cascade="all, delete-orphan",
    )


class NovaAssessment(Base):
    """Complete-product NOVA classification (Groups 1-4 or uncertain)."""

    __tablename__ = "nova_assessments"

    id: Mapped[uuid.UUID] = mapped_column(GUID(), primary_key=True, default=uuid.uuid4)
    analysis_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("product_analyses.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    nova_group: Mapped[Optional[int]] = mapped_column(SmallInteger, nullable=True)
    status: Mapped[str] = mapped_column(String(32), nullable=False)
    reasoning_text: Mapped[str] = mapped_column(Text, nullable=False)
    evidence_markers_json: Mapped[dict[str, Any]] = mapped_column(JSONBCompat(), nullable=False)

    analysis: Mapped["ProductAnalysis"] = relationship(back_populates="nova_assessment")


class SavedProduct(Base):
    """User-bookmarked product."""

    __tablename__ = "saved_products"
    __table_args__ = (UniqueConstraint("user_id", "product_id", name="uq_saved_user_product"),)

    id: Mapped[uuid.UUID] = mapped_column(GUID(), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    product_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("food_products.id", ondelete="CASCADE"), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )

    user: Mapped["User"] = relationship(back_populates="saved_products")


class AnalysisHistory(Base):
    """History log of analyses viewed by an authenticated user."""

    __tablename__ = "analysis_history"

    id: Mapped[uuid.UUID] = mapped_column(GUID(), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    analysis_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("product_analyses.id", ondelete="CASCADE"), nullable=False
    )
    input_method: Mapped[str] = mapped_column(String(32), nullable=False)
    viewed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )

    user: Mapped["User"] = relationship(back_populates="analysis_history")
