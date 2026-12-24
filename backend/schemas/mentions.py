"""JSON shapes for the mention figures: volume, share of voice and tone."""

from datetime import date, datetime

from pydantic import BaseModel


class OverviewView(BaseModel):
    """The key figures at the top of the first screen."""

    item_count: int
    formal_count: int
    informal_count: int
    positive_count: int
    neutral_count: int
    negative_count: int
    not_analysed_count: int
    average_credibility: float | None  # None when nothing is analysed yet
    pending_alert_count: int
    last_item_published_at: datetime | None


class TimelinePoint(BaseModel):
    """Mentions of one brand during one slice of time."""

    slice_start: datetime
    brand: str
    mention_count: int


class ShareOfVoiceView(BaseModel):
    """Part of the conversation taken by one brand (*part de voix*)."""

    brand: str
    mention_count: int
    share_percent: float


class BrandToneView(BaseModel):
    """Tone of the items that mention one brand (*e-réputation*)."""

    brand: str
    positive_count: int
    neutral_count: int
    negative_count: int


class WatchTypeCountView(BaseModel):
    """Number of items for one *type de veille*."""

    watch_type: str
    item_count: int


class DailyIndicatorView(BaseModel):
    """Archived totals of one brand for one day (step 6)."""

    day: date
    brand: str
    source_type: str
    mention_count: int
    positive_count: int
    neutral_count: int
    negative_count: int
