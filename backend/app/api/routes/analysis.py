"""Deterministic analysis API endpoints under /api/v1/analysis."""

import uuid
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_optional_current_user
from app.db.session import get_db
from app.models.product import FoodProduct
from app.models.user import User, UserDietaryProfile
from app.schemas.analysis import (
    DietarySuitabilityResponse,
    FullProductAnalysisResponse,
    IngredientAnalysisResponse,
    NovaClassificationResponse,
    NutritionAnalysisResponse,
)
from app.services.allergen_analyzer import analyze_allergens_and_regulatory
from app.services.analysis_orchestrator import (
    get_analysis_by_id,
    get_latest_analysis,
    run_full_analysis,
)
from app.services.dietary_analyzer import analyze_dietary_suitability
from app.services.ingredient_analyzer import analyze_ingredients
from app.services.nova_classifier import classify_nova
from app.services.nutrition_analyzer import analyze_nutrition
from app.services.product_service import get_product_by_id

router = APIRouter(prefix="/analysis", tags=["analysis"])


def _require_product(db: Session, product_id: uuid.UUID) -> FoodProduct:
    product = get_product_by_id(db, product_id)
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Product '{product_id}' not found.",
        )
    return product


@router.post("/{product_id}", response_model=FullProductAnalysisResponse, status_code=status.HTTP_201_CREATED)
def run_complete_analysis_endpoint(
    product_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
) -> FullProductAnalysisResponse:
    """Run all deterministic analysis engines and persist the analysis snapshot."""
    product = _require_product(db, product_id)
    return run_full_analysis(db, product, user=current_user)


@router.get("/by-id/{analysis_id}", response_model=FullProductAnalysisResponse)
def get_analysis_by_id_endpoint(
    analysis_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> FullProductAnalysisResponse:
    """Retrieve a specific historical analysis snapshot by analysis_id."""
    analysis = get_analysis_by_id(db, analysis_id)
    if analysis is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Analysis '{analysis_id}' not found.",
        )
    return analysis


@router.get("/{product_id}", response_model=FullProductAnalysisResponse)
def get_analysis_endpoint(
    product_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> FullProductAnalysisResponse:
    """Retrieve the latest persisted deterministic analysis for a product."""
    product = _require_product(db, product_id)
    analysis = get_latest_analysis(db, product.id, product.name)
    if analysis is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No analysis found for product '{product_id}'. Run POST /api/v1/analysis/{product_id} first.",
        )
    return analysis


@router.get("/{product_id}/nutrition", response_model=NutritionAnalysisResponse)
def get_nutrition_analysis_endpoint(
    product_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> NutritionAnalysisResponse:
    """Compute deterministic nutrition analysis and threshold flags."""
    product = _require_product(db, product_id)
    return analyze_nutrition(product)


@router.get("/{product_id}/ingredients", response_model=IngredientAnalysisResponse)
def get_ingredient_analysis_endpoint(
    product_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> IngredientAnalysisResponse:
    """Normalize ingredients, INS/E-numbers, categories, and regulatory metadata."""
    product = _require_product(db, product_id)
    return analyze_ingredients(product)


@router.get("/{product_id}/nova", response_model=NovaClassificationResponse)
def get_nova_classification_endpoint(
    product_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> NovaClassificationResponse:
    """Compute complete-product NOVA classification (Groups 1-4 or insufficient_evidence)."""
    product = _require_product(db, product_id)
    ingredient_analysis = analyze_ingredients(product)
    return classify_nova(product, ingredient_analysis)


@router.get("/{product_id}/suitability", response_model=DietarySuitabilityResponse)
def get_suitability_endpoint(
    product_id: uuid.UUID,
    vegetarian: Optional[bool] = Query(None),
    vegan: Optional[bool] = Query(None),
    gluten_avoidance: Optional[bool] = Query(None),
    diabetes: Optional[bool] = Query(None),
    high_bp: Optional[bool] = Query(None),
    low_bp: Optional[bool] = Query(None),
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
) -> DietarySuitabilityResponse:
    """Evaluate dietary preferences and health-related nutritional observations."""
    product = _require_product(db, product_id)

    has_query_flags = any(
        flag is not None
        for flag in (vegetarian, vegan, gluten_avoidance, diabetes, high_bp, low_bp)
    )
    if has_query_flags:
        profile: Optional[UserDietaryProfile] = UserDietaryProfile(
            vegetarian=bool(vegetarian),
            vegan=bool(vegan),
            gluten_avoidance=bool(gluten_avoidance),
            diabetes=bool(diabetes),
            high_bp=bool(high_bp),
            low_bp=bool(low_bp),
        )
    else:
        profile = current_user.dietary_profile if current_user is not None else None

    ingredient_analysis = analyze_ingredients(product)
    nutrition_analysis = analyze_nutrition(product)
    allergen_analysis = analyze_allergens_and_regulatory(product, ingredient_analysis)
    return analyze_dietary_suitability(
        product, profile, ingredient_analysis, nutrition_analysis, allergen_analysis
    )
