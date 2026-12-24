"""Raise an alert when a brand suddenly receives mostly negative messages.

Pipeline: step 4, *analyser les informations*. Course concept: *e-réputation*
(Chapter 3, §2), noticing a crisis early enough to answer it.

The frontend recognises the sentence written here to show it in English. When you change it,
change it too in `frontend/src/language/backendText/alertSentences.ts`.
"""

from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.models import Alert, Item, ItemBrand
from backend.pipelines.step1_define_needs import WatchSheet
from backend.pipelines.step4_analyse.alert_rules import (
    MAXIMUM_EVIDENCE_ITEMS,
    describe_recent_window,
    read_active_alerts,
)

KIND = "negative_tone"

# One angry person who writes ten posts is not a crisis.
MINIMUM_NEGATIVE_VOICES = 3


@dataclass
class BrandTone:
    """What was said recently about one brand."""

    analysed_count: int = 0
    negative_item_ids: list[int] = field(default_factory=list)
    # The authors of the negative items. Each press article counts as one voice.
    negative_voices: set[str] = field(default_factory=set)

    @property
    def negative_percent(self) -> float:
        """Share of negative items among the analysed ones, from 0 to 100."""
        return 100 * len(self.negative_item_ids) / self.analysed_count


def raise_negative_tone_alerts(session: Session, sheet: WatchSheet, now: datetime) -> int:
    """Add the new alerts to the session. Return how many. The caller commits."""
    already_told = {alert.subject for alert in read_active_alerts(session, KIND, sheet, now)}
    new_alert_count = 0
    for brand, brand_tone in _read_recent_tones(session, sheet, now).items():
        if brand in already_told or not _is_worrying(brand_tone, sheet):
            continue
        session.add(_create_alert(brand, brand_tone, sheet, now))
        new_alert_count += 1
    return new_alert_count


def _read_recent_tones(session: Session, sheet: WatchSheet, now: datetime) -> dict[str, BrandTone]:
    """Gather the tones of the recent window, brand by brand."""
    recent_start = now - timedelta(minutes=sheet.alerts.recent_minutes)
    query = (
        select(ItemBrand.brand, Item.id, Item.tone, Item.author_code)
        .join(Item, Item.id == ItemBrand.item_id)
        .where(
            Item.published_at > recent_start,
            Item.published_at <= now,
            Item.tone.is_not(None),
        )
        .order_by(Item.published_at)
    )
    tones: dict[str, BrandTone] = defaultdict(BrandTone)
    for brand, item_id, tone, author_code in session.execute(query):
        tones[brand].analysed_count += 1
        if tone == "negative":
            tones[brand].negative_item_ids.append(item_id)
            tones[brand].negative_voices.add(author_code or f"item {item_id}")
    return tones


def _is_worrying(brand_tone: BrandTone, sheet: WatchSheet) -> bool:
    """Apply the thresholds: enough items, enough negative ones, several voices."""
    return (
        brand_tone.analysed_count >= sheet.alerts.minimum_mentions
        and brand_tone.negative_percent >= sheet.alerts.negative_share_percent
        and len(brand_tone.negative_voices) >= MINIMUM_NEGATIVE_VOICES
    )


def _create_alert(brand: str, brand_tone: BrandTone, sheet: WatchSheet, now: datetime) -> Alert:
    """Build the alert, with its French sentence and its evidence."""
    message = (
        f"{brand} : {len(brand_tone.negative_item_ids)} publications négatives sur "
        f"{brand_tone.analysed_count} analysées {describe_recent_window(sheet)}, "
        f"soit {brand_tone.negative_percent:.0f} %."
    )
    return Alert(
        kind=KIND,
        subject=brand,
        message=message,
        created_at=now,
        # The end of the list holds the newest items, the easiest to check.
        evidence_item_ids=brand_tone.negative_item_ids[-MAXIMUM_EVIDENCE_ITEMS:],
    )
