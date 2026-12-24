"""Table of terms the analysts rejected: the memory of the feedback loop.

When an analyst rejects a rising-term alert, step 6 writes the term here and step
4 stops raising alerts about it. This is how the results of one veille improve
the next one (Chapter 2, §3.1.6).
"""

from datetime import datetime

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from backend.models.base import Base, UtcDateTime


class IgnoredTerm(Base):
    """A term that must not raise alerts any more."""

    __tablename__ = "ignored_terms"

    term: Mapped[str] = mapped_column(String(100), primary_key=True)
    reason: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(UtcDateTime)
