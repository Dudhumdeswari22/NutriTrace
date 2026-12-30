"""User and optional dietary profile ORM models."""

import uuid
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import Boolean, DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, GUID


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    """Registered NutriTrace user account."""

    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(GUID(), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    password_hash: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )

    dietary_profile: Mapped[Optional["UserDietaryProfile"]] = relationship(
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
    )
    saved_products: Mapped[list["SavedProduct"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
    )
    analysis_history: Mapped[list["AnalysisHistory"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
    )


class UserDietaryProfile(Base):
    """Optional dietary preferences and declared conditions (non-medical)."""

    __tablename__ = "user_dietary_profiles"

    id: Mapped[uuid.UUID] = mapped_column(GUID(), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    vegetarian: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    vegan: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    gluten_avoidance: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    lactose_avoidance: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    no_dietary_preference: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    other_dietary_preference: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    ingredients_to_avoid: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    allergies_intolerances: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    diabetes: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    high_bp: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    low_bp: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    other_health_observation: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    additional_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False
    )

    user: Mapped["User"] = relationship(back_populates="dietary_profile")
