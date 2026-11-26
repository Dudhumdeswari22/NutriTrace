"""Food product and nutrition facts ORM models."""

import uuid
from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional

from sqlalchemy import DateTime, ForeignKey, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, GUID


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class FoodProduct(Base):
    """Normalized food product record from Open Food Facts, OCR, or manual entry."""

    __tablename__ = "food_products"

    id: Mapped[uuid.UUID] = mapped_column(GUID(), primary_key=True, default=uuid.uuid4)
    barcode: Mapped[Optional[str]] = mapped_column(String(64), unique=True, nullable=True, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    brand: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    image_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    serving_size_text: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    serving_size_g: Mapped[Optional[Decimal]] = mapped_column(Numeric(8, 2), nullable=True)
    raw_ingredients_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    packaging_type: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    packaging_material: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    recyclability_info: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    data_source: Mapped[str] = mapped_column(String(64), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )

    nutrition_facts: Mapped[Optional["NutritionFacts"]] = relationship(
        back_populates="product",
        uselist=False,
        cascade="all, delete-orphan",
    )
    ingredients: Mapped[list["ProductIngredient"]] = relationship(
        back_populates="product",
        cascade="all, delete-orphan",
    )
    allergens: Mapped[list["ProductAllergen"]] = relationship(
        back_populates="product",
        cascade="all, delete-orphan",
    )


class NutritionFacts(Base):
    """Deterministic nutrition values; missing values remain NULL (never substituted with 0)."""

    __tablename__ = "nutrition_facts"

    id: Mapped[uuid.UUID] = mapped_column(GUID(), primary_key=True, default=uuid.uuid4)
    product_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("food_products.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    basis: Mapped[str] = mapped_column(String(20), nullable=False)
    calories_kcal: Mapped[Optional[Decimal]] = mapped_column(Numeric(8, 2), nullable=True)
    protein_g: Mapped[Optional[Decimal]] = mapped_column(Numeric(8, 2), nullable=True)
    carbohydrates_g: Mapped[Optional[Decimal]] = mapped_column(Numeric(8, 2), nullable=True)
    sugar_g: Mapped[Optional[Decimal]] = mapped_column(Numeric(8, 2), nullable=True)
    total_fat_g: Mapped[Optional[Decimal]] = mapped_column(Numeric(8, 2), nullable=True)
    saturated_fat_g: Mapped[Optional[Decimal]] = mapped_column(Numeric(8, 2), nullable=True)
    sodium_mg: Mapped[Optional[Decimal]] = mapped_column(Numeric(8, 2), nullable=True)
    dietary_fiber_g: Mapped[Optional[Decimal]] = mapped_column(Numeric(8, 2), nullable=True)

    product: Mapped["FoodProduct"] = relationship(back_populates="nutrition_facts")
