"""`GET /trends`: the rising terms found by step 4, candidate *signaux faibles*."""

from typing import Annotated

from fastapi import APIRouter, Query
from sqlalchemy import select

from backend.controllers.dependencies import DatabaseSession
from backend.models import TermTrend
from backend.schemas.analysis import TermTrendView

router = APIRouter(tags=["Étape 4 : signaux faibles"])


@router.get("/trends")
def read_trends(
    session: DatabaseSession, limit: Annotated[int, Query(ge=1, le=200)] = 30
) -> list[TermTrendView]:
    """Return the latest calculation of step 4, strongest rise first."""
    trends = session.scalars(
        select(TermTrend)
        .order_by(TermTrend.rising_ratio.desc(), TermTrend.recent_count.desc())
        .limit(limit)
    )
    return [TermTrendView.model_validate(trend, from_attributes=True) for trend in trends]
