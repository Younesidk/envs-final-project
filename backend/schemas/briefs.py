"""JSON shapes for the briefs."""

from datetime import datetime

from pydantic import BaseModel, Field


class BriefRequest(BaseModel):
    """What the user asks for: a brief about the last `hours` hours."""

    hours: int = Field(default=24, ge=1, le=720)


class BriefSection(BaseModel):
    """A heading and its lines."""

    heading: str
    lines: list[str]


class BriefView(BaseModel):
    """One brief, ready to be displayed."""

    id: int
    title: str
    period_start: datetime
    period_end: datetime
    created_at: datetime
    sections: list[BriefSection]
