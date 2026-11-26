"""Scientific sources and regulatory evidence ORM models."""

import uuid
from datetime import date
from typing import Optional

from sqlalchemy import Date, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, GUID


class ScientificSource(Base):
    """Verified authoritative source (FSSAI, EFSA, JECFA, WHO, ICMR-NIN, FAO)."""

    __tablename__ = "scientific_sources"

    id: Mapped[uuid.UUID] = mapped_column(GUID(), primary_key=True, default=uuid.uuid4)
    organization: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    publication_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    jurisdiction: Mapped[str] = mapped_column(String(100), nullable=False)
    url: Mapped[str] = mapped_column(Text, nullable=False)


class RegulatoryEvidence(Base):
    """Curated, versioned regulatory status and limits for ingredients/additives."""

    __tablename__ = "regulatory_evidence"

    id: Mapped[uuid.UUID] = mapped_column(GUID(), primary_key=True, default=uuid.uuid4)
    canonical_ingredient_name: Mapped[str] = mapped_column(
        String(255), nullable=False, index=True
    )
    ins_e_number: Mapped[Optional[str]] = mapped_column(String(32), nullable=True, index=True)
    jurisdiction: Mapped[str] = mapped_column(String(100), nullable=False)
    food_category: Mapped[str] = mapped_column(String(150), nullable=False)
    status: Mapped[str] = mapped_column(String(64), nullable=False)
    max_limit_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    conditions_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    source_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("scientific_sources.id", ondelete="RESTRICT"), nullable=False
    )
    version: Mapped[str] = mapped_column(String(32), nullable=False)

    source: Mapped["ScientificSource"] = relationship()
