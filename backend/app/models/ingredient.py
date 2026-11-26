"""Ingredient intelligence and allergen ORM models."""

import uuid
from typing import Optional

from sqlalchemy import Boolean, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, GUID


class IngredientCategory(Base):
    """Functional ingredient category (e.g., Preservative, Emulsifier, Base Ingredient)."""

    __tablename__ = "ingredient_categories"

    id: Mapped[uuid.UUID] = mapped_column(GUID(), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)


class ProductIngredient(Base):
    """Parsed ingredient linked to a product while preserving original label text."""

    __tablename__ = "product_ingredients"

    id: Mapped[uuid.UUID] = mapped_column(GUID(), primary_key=True, default=uuid.uuid4)
    product_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("food_products.id", ondelete="CASCADE"), nullable=False, index=True
    )
    original_text: Mapped[str] = mapped_column(Text, nullable=False)
    normalized_name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    scientific_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    ins_e_number: Mapped[Optional[str]] = mapped_column(String(32), nullable=True, index=True)
    category_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        GUID(), ForeignKey("ingredient_categories.id", ondelete="SET NULL"), nullable=True
    )
    position_order: Mapped[int] = mapped_column(Integer, nullable=False)

    product: Mapped["FoodProduct"] = relationship(back_populates="ingredients")
    category: Mapped[Optional["IngredientCategory"]] = relationship()


class IngredientAlias(Base):
    """Maps alternate names, INS/E-numbers, and aliases to canonical ingredient names."""

    __tablename__ = "ingredient_aliases"

    id: Mapped[uuid.UUID] = mapped_column(GUID(), primary_key=True, default=uuid.uuid4)
    alias_text: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    canonical_name: Mapped[str] = mapped_column(String(255), nullable=False)
    ins_e_number: Mapped[Optional[str]] = mapped_column(String(32), nullable=True, index=True)
    ingredient_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        GUID(), ForeignKey("product_ingredients.id", ondelete="SET NULL"), nullable=True
    )


class Allergen(Base):
    """Reference allergen table."""

    __tablename__ = "allergens"

    id: Mapped[uuid.UUID] = mapped_column(GUID(), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    fssai_major_allergen: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class ProductAllergen(Base):
    """Allergen presence linked to a product with explicit provenance."""

    __tablename__ = "product_allergens"

    id: Mapped[uuid.UUID] = mapped_column(GUID(), primary_key=True, default=uuid.uuid4)
    product_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("food_products.id", ondelete="CASCADE"), nullable=False, index=True
    )
    allergen_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("allergens.id", ondelete="CASCADE"), nullable=False
    )
    presence_type: Mapped[str] = mapped_column(String(32), nullable=False)

    product: Mapped["FoodProduct"] = relationship(back_populates="allergens")
    allergen: Mapped["Allergen"] = relationship()
