"""The rules shared by the two kinds of alerts, above all: do not repeat yourself.

Pipeline: step 4, *analyser les informations*, last part of the pass. Course
concept: *élévation*, seeing a tendency in partial data (Chapter 3, §3.2).

An alert says "please look at this". It is not a conclusion: a human confirms or
rejects it in the app. Too many alerts would make people stop reading them, so a
subject that already has an alert stays quiet for a while.

The two kinds of alerts are in `rising_term_alerts.py` and
`negative_tone_alerts.py`.
"""

from datetime import datetime, timedelta

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from backend.models import Alert
from backend.pipelines.step1_define_needs import WatchSheet

# After an alert, the same subject stays quiet for 6 recent windows (6 hours with
# the current watch sheet), even when a human has already judged it. The step runs
# every few minutes: without this pause, one event would raise dozens of alerts.
QUIET_WINDOWS = 6

# Enough to judge an alert without reading everything.
MAXIMUM_EVIDENCE_ITEMS = 10


def read_active_alerts(
    session: Session, kind: str, sheet: WatchSheet, now: datetime
) -> list[Alert]:
    """Return the alerts that forbid a new one about the same subject.

    These are the alerts still waiting for a verdict, whatever their age, and all
    those raised during the quiet period.
    """
    query = select(Alert).where(
        Alert.kind == kind,
        or_(Alert.status == "pending", Alert.created_at >= find_quiet_period_start(sheet, now)),
    )
    return list(session.scalars(query))


def find_quiet_period_start(sheet: WatchSheet, now: datetime) -> datetime:
    """Return the date after which an alert silences its own subject."""
    return now - QUIET_WINDOWS * timedelta(minutes=sheet.alerts.recent_minutes)


def describe_recent_window(sheet: WatchSheet) -> str:
    """Return the recent window in French, such as "au cours de la dernière heure"."""
    minutes = sheet.alerts.recent_minutes
    if minutes == 60:
        return "au cours de la dernière heure"
    if minutes % 60 == 0:
        return f"au cours des {minutes // 60} dernières heures"
    return f"au cours des {minutes} dernières minutes"


def write_french_number(number: float) -> str:
    """Write a number with one decimal and a comma: 3.25 gives "3,2", 4.0 gives "4"."""
    return f"{number:.1f}".removesuffix(".0").replace(".", ",")
