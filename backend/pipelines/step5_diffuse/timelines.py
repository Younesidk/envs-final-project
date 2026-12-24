"""Place the mentions in time: the live timeline and the history of past days.

Pipeline: step 5, *diffuser l'information* (Chapter 2, §3.1.5).
Course concept: *chronologie*, one of the elevation techniques: putting facts in
order of time reveals a tendency (Chapter 3, §3.2).

These functions only read. They never change the database.
"""

from collections import Counter
from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.core.clock import now_utc
from backend.models import DailyIndicator, Item, ItemBrand
from backend.schemas.mentions import DailyIndicatorView, TimelinePoint

# All slices are counted from this moment. See `find_slice_start`.
START_OF_UNIX_TIME = datetime(1970, 1, 1, tzinfo=UTC)


def build_timeline(session: Session, since: datetime, slice_minutes: int) -> list[TimelinePoint]:
    """Return the mentions of each brand in each slice of time, oldest first.

    An item with two brands gives one mention to each. A slice without any
    mention is left out. The first slice can start a little before `since`, but
    it contains only the items published after it.
    """
    # We cut time into slices here and not in SQL, because PostgreSQL and SQLite
    # do it with different functions.
    rows = session.execute(
        select(Item.published_at, ItemBrand.brand)
        .join(ItemBrand.item)
        .where(Item.published_at >= since)
    )
    mentions = Counter(
        (find_slice_start(published_at, slice_minutes), brand) for published_at, brand in rows
    )

    return [
        TimelinePoint(slice_start=slice_start, brand=brand, mention_count=mention_count)
        for (slice_start, brand), mention_count in sorted(mentions.items())
    ]


def find_slice_start(moment: datetime, slice_minutes: int) -> datetime:
    """Return the start of the slice of time that contains a moment.

    Slices are aligned on UTC: with 60 minutes, 14:47 belongs to the slice that
    starts at 14:00. Without this, the bars of the chart would move at each
    refresh of the screen.
    """
    slice_length = timedelta(minutes=slice_minutes)
    time_since_slice_start = (moment - START_OF_UNIX_TIME) % slice_length
    return moment - time_since_slice_start


def read_daily_history(session: Session, days: int) -> list[DailyIndicatorView]:
    """Return the daily totals archived by step 6 for the last `days` days, oldest first."""
    today = now_utc().date()
    indicators = session.scalars(
        select(DailyIndicator)
        .where(DailyIndicator.day > today - timedelta(days=days))
        .order_by(DailyIndicator.day, DailyIndicator.brand, DailyIndicator.source_type)
    )
    return [
        DailyIndicatorView.model_validate(indicator, from_attributes=True)
        for indicator in indicators
    ]
