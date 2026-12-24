"""JSON shapes for the alerts and the human verdicts."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel

from backend.schemas.items import ItemView


class AlertView(BaseModel):
    """One alert, with the items that prove it."""

    id: int
    kind: str  # "rising_term" or "negative_tone"
    subject: str
    message: str
    created_at: datetime
    status: str  # "pending", "confirmed" or "rejected"
    analyst_note: str | None
    reviewed_at: datetime | None
    evidence: list[ItemView]


class AlertVerdict(BaseModel):
    """What the analyst sends after judging an alert."""

    status: Literal["confirmed", "rejected"]
    analyst_note: str | None = None


class RefinementView(BaseModel):
    """A suggestion to improve the watch sheet (feedback loop to step 1)."""

    action: Literal["add_keyword", "ignore_term"]
    term: str
    reason: str
