"""Gather, from the database, everything a brief talks about.

Pipeline: step 5, *diffuser l'information* (Chapter 2, §3.1.5). Reading the facts
(here) and wording them (`brief_sections.py`) are two separate jobs. So we can
test the wording without a database, and change a query without touching a text.
"""

from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.models import Alert, IgnoredTerm, TermTrend
from backend.pipelines.step1_define_needs import WatchSheet
from backend.pipelines.step5_diffuse.mention_figures import (
    measure_brand_tone,
    measure_overview,
    measure_share_of_voice,
)
from backend.schemas.mentions import BrandToneView, OverviewView, ShareOfVoiceView

# A brief fits on one page, so it names only the strongest rises.
MAXIMUM_RISING_TERMS = 3


@dataclass(frozen=True)
class BriefFacts:
    """All the facts of one period, before they are put into words."""

    period_start: datetime
    period_end: datetime
    overview: OverviewView
    shares_of_voice: list[ShareOfVoiceView]
    brand_tones: list[BrandToneView]
    rising_terms: list[TermTrend]
    confirmed_alerts: list[Alert]


def gather_brief_facts(
    session: Session, sheet: WatchSheet, period_start: datetime, period_end: datetime
) -> BriefFacts:
    """Read all the facts of one period."""
    return BriefFacts(
        period_start=period_start,
        period_end=period_end,
        overview=measure_overview(session, period_start),
        shares_of_voice=measure_share_of_voice(session, period_start, sheet),
        brand_tones=measure_brand_tone(session, period_start, sheet),
        rising_terms=_read_rising_terms(session, period_start),
        confirmed_alerts=_read_confirmed_alerts(session, period_start),
    )


def _read_rising_terms(session: Session, period_start: datetime) -> list[TermTrend]:
    """Return the strongest rises, without the terms that an analyst rejected."""
    rejected_terms = select(IgnoredTerm.term)
    query = (
        select(TermTrend)
        .where(
            TermTrend.rising_ratio > 1,
            # The table keeps the last calculation. If step 4 has been stopped for
            # a long time, that calculation says nothing about this period.
            TermTrend.calculated_at >= period_start,
            TermTrend.term.not_in(rejected_terms),
        )
        .order_by(TermTrend.rising_ratio.desc(), TermTrend.recent_count.desc())
        .limit(MAXIMUM_RISING_TERMS)
    )
    return list(session.scalars(query))


def _read_confirmed_alerts(session: Session, period_start: datetime) -> list[Alert]:
    """Return the alerts that a human confirmed during the period, newest first.

    We look at the date of the verdict, not at the date of the alert. Otherwise an
    alert raised last night and confirmed this morning could miss every brief.
    """
    query = (
        select(Alert)
        .where(Alert.status == "confirmed", Alert.reviewed_at >= period_start)
        .order_by(Alert.reviewed_at.desc(), Alert.id.desc())
    )
    return list(session.scalars(query))
