"""Export all SQLAlchemy ORM models so metadata registration is complete."""

from app.models.analysis import (
    AnalysisHistory,
    NovaAssessment,
    ProductAnalysis,
    SavedProduct,
)
from app.models.evidence import RegulatoryEvidence, ScientificSource
from app.models.ingredient import (
    Allergen,
    IngredientAlias,
    IngredientCategory,
    ProductAllergen,
    ProductIngredient,
)
from app.models.label import LabelUpload
from app.models.product import FoodProduct, NutritionFacts
from app.models.rag import RagChunk, RagDocument
from app.models.user import User, UserDietaryProfile

__all__ = [
    "Allergen",
    "AnalysisHistory",
    "FoodProduct",
    "IngredientAlias",
    "IngredientCategory",
    "LabelUpload",
    "NovaAssessment",
    "NutritionFacts",
    "ProductAllergen",
    "ProductAnalysis",
    "ProductIngredient",
    "RagChunk",
    "RagDocument",
    "RegulatoryEvidence",
    "SavedProduct",
    "ScientificSource",
    "User",
    "UserDietaryProfile",
]
