"""Raise an alert when a term rises strongly.

Pipeline: step 4, *analyser les informations*. Course concept: *signaux faibles*
(Chapter 2, §1.1, definition 4) and *élévation* (Chapter 3, §3.2).

One event makes many terms rise together. A breakdown gives "panne", "panne
mondiale", "connexion impossible"... The analyst needs one alert, not ten. So we
start with the strongest term and skip those that describe the same phenomenon.

The frontend recognises the sentence written here to show it in English. When you change it,
change it too in `frontend/src/language/backendText/alertSentences.ts`.
"""

from dataclasses import dataclass
from datetime import datetime

from sqlalchemy.orm import Session

from backend.models import Alert
from backend.pipelines.step1_define_needs import WatchSheet
from backend.pipelines.step4_analyse.alert_rules import (
    MAXIMUM_EVIDENCE_ITEMS,
    describe_recent_window,
    find_quiet_period_start,
    read_active_alerts,
    write_french_number,
)
from backend.pipelines.step4_analyse.rising_terms import RisingTerm

KIND = "rising_term"

# Two terms found in the same items describe the same event. Half of the shorter
# list is enough, because people do not all use the same words.
SAME_PHENOMENON_SHARE = 0.5


@dataclass(frozen=True)
class Phenomenon:
    """Something that already has an alert: its term, and the items about it."""

    term: str
    item_ids: set[int]


def raise_rising_term_alerts(
    session: Session, sheet: WatchSheet, rising_terms: list[RisingTerm], now: datetime
) -> int:
    """Add the new alerts to the session. Return how many. The caller commits.

    `rising_terms` must be sorted, strongest rise first. Ignored terms are not in
    this list any more: `rising_terms.py` has already removed them.
    """
    active_alerts = read_active_alerts(session, KIND, sheet, now)
    subjects_with_alert = {alert.subject for alert in active_alerts}
    already_told = _list_recent_phenomena(active_alerts, sheet, rising_terms, now)

    new_alert_count = 0
    for rising in rising_terms:
        if not _is_strong_enough(rising, sheet) or rising.term in subjects_with_alert:
            continue
        phenomenon = Phenomenon(rising.term, set(rising.item_ids))
        if any(_is_same_phenomenon(phenomenon, known) for known in already_told):
            continue
        session.add(_create_alert(rising, sheet, now))
        already_told.append(phenomenon)
        new_alert_count += 1
    return new_alert_count


def _is_strong_enough(rising: RisingTerm, sheet: WatchSheet) -> bool:
    """Apply the two thresholds of the watch sheet."""
    has_enough_mentions = rising.recent_count >= sheet.alerts.minimum_mentions
    return has_enough_mentions and rising.rising_ratio >= sheet.alerts.rising_ratio


def _list_recent_phenomena(
    active_alerts: list[Alert], sheet: WatchSheet, rising_terms: list[RisingTerm], now: datetime
) -> list[Phenomenon]:
    """Return what the alerts of the quiet period were about.

    Older alerts are left out. An alert "panne" forgotten since last week forbids
    a second alert "panne", but it must not hide today's "panne mondiale".
    """
    items_by_term = {rising.term: rising.item_ids for rising in rising_terms}
    quiet_period_start = find_quiet_period_start(sheet, now)
    phenomena = []
    for alert in active_alerts:
        if alert.created_at < quiet_period_start:
            continue
        # The event may still be growing: add the new items to the old evidence.
        new_item_ids = items_by_term.get(alert.subject, [])
        phenomena.append(Phenomenon(alert.subject, {*alert.evidence_item_ids, *new_item_ids}))
    return phenomena


def _is_same_phenomenon(first: Phenomenon, second: Phenomenon) -> bool:
    """Say whether two terms share a word, or are found in the same items."""
    if set(first.term.split()) & set(second.term.split()):
        return True
    smaller_size = min(len(first.item_ids), len(second.item_ids))
    if smaller_size == 0:
        return False
    shared_items = first.item_ids & second.item_ids
    return len(shared_items) / smaller_size >= SAME_PHENOMENON_SHARE


def _create_alert(rising: RisingTerm, sheet: WatchSheet, now: datetime) -> Alert:
    """Build the alert, with its French sentence and its evidence."""
    return Alert(
        kind=KIND,
        subject=rising.term,
        message=_write_message(rising, sheet),
        created_at=now,
        # The end of the list holds the newest items, the easiest to check.
        evidence_item_ids=rising.item_ids[-MAXIMUM_EVIDENCE_ITEMS:],
    )


def _write_message(rising: RisingTerm, sheet: WatchSheet) -> str:
    """Write the sentence that the analyst reads."""
    beginning = (
        f"« {rising.term} » est employé par {rising.recent_count} auteurs ou articles "
        f"différents {describe_recent_window(sheet)}"
    )
    # "12 fois plus" would be false when the term was almost never used before.
    if rising.usual_count < 1:
        return f"{beginning}, contre moins de 1 d'habitude."
    usual_count = write_french_number(rising.usual_count)
    ratio = write_french_number(rising.rising_ratio)
    return f"{beginning}, contre {usual_count} d'habitude (× {ratio})."
