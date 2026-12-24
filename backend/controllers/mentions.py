"""`GET /mentions/...`: volume, share of voice, tone and history of the mentions.

The calculations are in step 5 (`mention_figures.py` and `timelines.py`).
"""

from typing import Annotated

from fastapi import APIRouter, Query

from backend.controllers.dependencies import CurrentWatchSheet, DatabaseSession, StartOfPeriod
from backend.pipelines.step5_diffuse import (
    build_timeline,
    count_watch_types,
    measure_brand_tone,
    measure_overview,
    measure_share_of_voice,
    read_daily_history,
)
from backend.schemas.mentions import (
    BrandToneView,
    DailyIndicatorView,
    OverviewView,
    ShareOfVoiceView,
    TimelinePoint,
    WatchTypeCountView,
)

router = APIRouter(prefix="/mentions", tags=["Étape 5 : chiffres des mentions"])

MINUTES_IN_ONE_DAY = 1440


@router.get("/overview")
def read_overview(session: DatabaseSession, since: StartOfPeriod) -> OverviewView:
    """Return the key figures of the period."""
    return measure_overview(session, since)


@router.get("/timeline")
def read_timeline(
    session: DatabaseSession,
    since: StartOfPeriod,
    slice_minutes: Annotated[int, Query(ge=1, le=MINUTES_IN_ONE_DAY)] = 60,
) -> list[TimelinePoint]:
    """Return the mentions of each brand over time. Empty slices are left out."""
    return build_timeline(session, since, slice_minutes)


@router.get("/share-of-voice")
def read_share_of_voice(
    session: DatabaseSession, since: StartOfPeriod, sheet: CurrentWatchSheet
) -> list[ShareOfVoiceView]:
    """Return the *part de voix* of each brand, largest first."""
    return measure_share_of_voice(session, since, sheet)


@router.get("/tone")
def read_brand_tone(
    session: DatabaseSession, since: StartOfPeriod, sheet: CurrentWatchSheet
) -> list[BrandToneView]:
    """Return the tone of the items about each brand (*e-réputation*)."""
    return measure_brand_tone(session, since, sheet)


@router.get("/watch-types")
def read_watch_types(
    session: DatabaseSession, since: StartOfPeriod, sheet: CurrentWatchSheet
) -> list[WatchTypeCountView]:
    """Return the number of items of each *type de veille*, largest first."""
    return count_watch_types(session, since, sheet)


@router.get("/history")
def read_history(
    session: DatabaseSession, days: Annotated[int, Query(ge=1, le=365)] = 30
) -> list[DailyIndicatorView]:
    """Return the daily totals kept by step 6, oldest first."""
    return read_daily_history(session, days)
