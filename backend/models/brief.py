"""Table of briefs: the one-page summaries given to the decision-maker (step 5).

Course concept: *distillation*, keeping only the essential (Chapter 3, §3.2).
"""

from datetime import datetime

from sqlalchemy import JSON, String
from sqlalchemy.orm import Mapped, mapped_column

from backend.models.base import Base, UtcDateTime


class Brief(Base):
    """One summary, for one period."""

    __tablename__ = "briefs"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    period_start: Mapped[datetime] = mapped_column(UtcDateTime)
    period_end: Mapped[datetime] = mapped_column(UtcDateTime)
    created_at: Mapped[datetime] = mapped_column(UtcDateTime)
    # List of {"heading": "...", "lines": ["...", "..."]}, in French. The same
    # content feeds the screen and the PDF, so the two can never disagree.
    sections: Mapped[list[dict]] = mapped_column(JSON)
