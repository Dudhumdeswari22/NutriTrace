"""Authenticated user analysis history endpoint."""

import uuid
from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.analysis import AnalysisHistory, ProductAnalysis
from app.models.product import FoodProduct
from app.models.user import User

router = APIRouter(prefix="/history", tags=["history"])


class HistoryItemResponse(BaseModel):
    """Summary of a past analysis viewed or created by the authenticated user."""

    history_id: uuid.UUID
    analysis_id: uuid.UUID
    product_id: uuid.UUID
    product_name: str
    nova_group: Optional[int] = None
    nova_status: str
    input_method: str
    viewed_at: datetime


@router.get("", response_model=List[HistoryItemResponse])
def list_user_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> List[HistoryItemResponse]:
    """Return the authenticated user's own analysis history (newest first)."""
    rows = db.scalars(
        select(AnalysisHistory)
        .where(AnalysisHistory.user_id == current_user.id)
        .order_by(AnalysisHistory.viewed_at.desc())
        .limit(50)
    ).all()

    if not rows:
        return []

    analysis_ids = [r.analysis_id for r in rows]
    analyses = db.scalars(
        select(ProductAnalysis)
        .options(selectinload(ProductAnalysis.nova_assessment))
        .where(ProductAnalysis.id.in_(analysis_ids))
    ).all()
    analysis_map = {a.id: a for a in analyses}

    product_ids = [a.product_id for a in analyses]
    products = db.scalars(
        select(FoodProduct).where(FoodProduct.id.in_(product_ids))
    ).all()
    product_map = {p.id: p for p in products}

    result: List[HistoryItemResponse] = []
    for row in rows:
        analysis = analysis_map.get(row.analysis_id)
        if analysis is None:
            continue
        product = product_map.get(analysis.product_id)
        nova = analysis.nova_assessment
        result.append(
            HistoryItemResponse(
                history_id=row.id,
                analysis_id=analysis.id,
                product_id=analysis.product_id,
                product_name=product.name if product else "Unknown Product",
                nova_group=nova.nova_group if nova else None,
                nova_status=nova.status if nova else "insufficient_evidence",
                input_method=row.input_method,
                viewed_at=row.viewed_at,
            )
        )
    return result
