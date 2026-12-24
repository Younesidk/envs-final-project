"""`GET /items` and `GET /sources/credibility`: the items, and what they are worth."""

from typing import Annotated, Literal

from fastapi import APIRouter, Query

from backend.controllers.dependencies import DatabaseSession, StartOfPeriod
from backend.core.messages import SourceType
from backend.pipelines.step5_diffuse import (
    ItemFilters,
    measure_source_credibility,
    search_items,
)
from backend.schemas.items import ItemPageView, SourceCredibilityView

router = APIRouter(tags=["Étape 5 : publications et sources"])


@router.get("/items")
def read_items(
    session: DatabaseSession,
    since: StartOfPeriod,
    brand: str | None = None,
    source_type: SourceType | None = None,
    tone: Literal["positive", "neutral", "negative"] | None = None,
    watch_type: str | None = None,
    search: Annotated[str | None, Query(max_length=200)] = None,
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> ItemPageView:
    """Return one page of items, newest first. Filters can be combined."""
    filters = ItemFilters(
        since=since,
        brand=brand,
        source_type=source_type,
        tone=tone,
        watch_type=watch_type,
        search=search,
    )
    return search_items(session, filters, limit, offset)


@router.get("/sources/credibility")
def read_source_credibility(
    session: DatabaseSession, since: StartOfPeriod
) -> list[SourceCredibilityView]:
    """Return the average marks of each source, most credible first."""
    return measure_source_credibility(session, since)
