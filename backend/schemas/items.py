"""JSON shapes for the collected items and the marks given to sources."""

from datetime import datetime

from pydantic import BaseModel


class ItemView(BaseModel):
    """One post or article, as shown on screen."""

    id: int
    source_type: str
    source_name: str
    url: str
    title: str | None
    excerpt: str  # short extract: the full text stays at its source
    language: str | None
    published_at: datetime
    brands: list[str]
    watch_type: str
    tone: str | None
    credibility: int | None


class ItemPageView(BaseModel):
    """One page of results, and the total number of matching items."""

    total: int
    items: list[ItemView]


class SourceCredibilityView(BaseModel):
    """Average marks of one source for the five criteria of the course (1 to 5)."""

    source_name: str
    source_type: str
    item_count: int
    reliability: float
    reputation: float
    objectivity: float
    accuracy: float
    freshness: float
    credibility: float  # from 0 to 100
