"""Orchestrates all deterministic analysis modules and persists ProductAnalysis."""

import uuid
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.analysis import AnalysisHistory, NovaAssessment, ProductAnalysis
from app.models.product import FoodProduct
from app.models.user import User, UserDietaryProfile
from app.schemas.analysis import (
    AllergenRegulatoryResponse,
    DietarySuitabilityResponse,
    EnvironmentalAssessmentResponse,
    FullProductAnalysisResponse,
    IngredientAnalysisResponse,
    NovaClassificationResponse,
    NutritionAnalysisResponse,
)
from app.services.allergen_analyzer import analyze_allergens_and_regulatory
from app.services.dietary_analyzer import analyze_dietary_suitability
from app.services.environmental_analyzer import analyze_environment
from app.services.ingredient_analyzer import analyze_ingredients
from app.services.nova_classifier import classify_nova
from app.services.nutrition_analyzer import analyze_nutrition


def run_full_analysis(
    db: Session,
    product: FoodProduct,
    user: Optional[User] = None,
    profile_override: Optional[UserDietaryProfile] = None,
) -> FullProductAnalysisResponse:
    """Run all 6 deterministic modules and persist the analysis snapshot."""
    profile = profile_override or (user.dietary_profile if user is not None else None)

    ingredients_res = analyze_ingredients(product)
    nutrition_res = analyze_nutrition(product)
    nova_res = classify_nova(product, ingredients_res)
    allergen_res = analyze_allergens_and_regulatory(product, ingredients_res)
    suitability_res = analyze_dietary_suitability(
        product, profile, ingredients_res, nutrition_res, allergen_res
    )
    env_res = analyze_environment(product)

    record = ProductAnalysis(
        product_id=product.id,
        user_id=user.id if user is not None else None,
        nutrition_summary_json=nutrition_res.model_dump(mode="json"),
        suitability_result_json=suitability_res.model_dump(mode="json"),
        risk_summary_json={
            "ingredients": ingredients_res.model_dump(mode="json"),
            "allergen_regulatory": allergen_res.model_dump(mode="json"),
            "environmental": env_res.model_dump(mode="json"),
        },
        ai_explanation_text=None,
    )
    db.add(record)
    db.flush()

    nova_row = NovaAssessment(
        analysis_id=record.id,
        nova_group=nova_res.nova_group,
        status=nova_res.status,
        reasoning_text=nova_res.reasoning,
        evidence_markers_json={
            "group_name": nova_res.group_name,
            "evidence_markers": nova_res.evidence_markers,
            "source": nova_res.source,
            "version": nova_res.version,
        },
    )
    db.add(nova_row)

    if user is not None:
        db.add(
            AnalysisHistory(
                user_id=user.id,
                analysis_id=record.id,
                input_method="product_lookup",
            )
        )

    db.commit()
    db.refresh(record)

    return FullProductAnalysisResponse(
        analysis_id=record.id,
        product_id=product.id,
        product_name=product.name,
        created_at=record.created_at,
        ingredients=ingredients_res,
        nutrition=nutrition_res,
        nova=nova_res,
        allergen_regulatory=allergen_res,
        suitability=suitability_res,
        environmental=env_res,
        ai_explanation_text=record.ai_explanation_text,
    )


def get_analysis_by_id(
    db: Session,
    analysis_id: uuid.UUID,
) -> Optional[FullProductAnalysisResponse]:
    """Retrieve a specific persisted historical analysis by its ID."""
    record = db.scalar(
        select(ProductAnalysis)
        .options(selectinload(ProductAnalysis.nova_assessment))
        .where(ProductAnalysis.id == analysis_id)
    )
    if record is None or record.nova_assessment is None:
        return None
    product = db.scalar(select(FoodProduct).where(FoodProduct.id == record.product_id))
    product_name = product.name if product is not None else "Unknown Product"
    return _hydrate_analysis_response(record, record.product_id, product_name)


def get_latest_analysis(
    db: Session,
    product_id: uuid.UUID,
    product_name: str,
) -> Optional[FullProductAnalysisResponse]:
    """Retrieve the most recent persisted deterministic analysis for a product."""
    record = db.scalar(
        select(ProductAnalysis)
        .options(selectinload(ProductAnalysis.nova_assessment))
        .where(ProductAnalysis.product_id == product_id)
        .order_by(ProductAnalysis.created_at.desc())
    )
    if record is None or record.nova_assessment is None:
        return None
    return _hydrate_analysis_response(record, product_id, product_name)


def _hydrate_analysis_response(
    record: ProductAnalysis,
    product_id: uuid.UUID,
    product_name: str,
) -> FullProductAnalysisResponse:
    nova_row = record.nova_assessment
    assert nova_row is not None
    nova_meta = nova_row.evidence_markers_json or {}
    nova_res = NovaClassificationResponse(
        product_id=product_id,
        nova_group=nova_row.nova_group,
        group_name=nova_meta.get("group_name", "Unable to classify reliably"),
        status=nova_row.status,
        reasoning=nova_row.reasoning_text,
        evidence_markers=nova_meta.get("evidence_markers", []),
        source=nova_meta.get("source", "FAO NOVA"),
        version=nova_meta.get("version", "2019"),
    )

    risk_json = record.risk_summary_json or {}
    return FullProductAnalysisResponse(
        analysis_id=record.id,
        product_id=product_id,
        product_name=product_name,
        created_at=record.created_at,
        ingredients=IngredientAnalysisResponse(**risk_json["ingredients"]),
        nutrition=NutritionAnalysisResponse(**record.nutrition_summary_json),
        nova=nova_res,
        allergen_regulatory=AllergenRegulatoryResponse(**risk_json["allergen_regulatory"]),
        suitability=DietarySuitabilityResponse(**record.suitability_result_json),
        environmental=EnvironmentalAssessmentResponse(**risk_json["environmental"]),
        ai_explanation_text=record.ai_explanation_text,
    )
