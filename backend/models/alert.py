"""Table of alerts: raised by step 4, judged by a human in step 5.

Course concept: *élévation*, seeing a tendency in partial data (Chapter 3,
§3.2), followed by a human check to avoid a wrong interpretation (Chapter 2,
§3.1.4, "respecter le sens de l'information").
"""

from datetime import datetime

from sqlalchemy import JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from backend.models.base import Base, UtcDateTime


class Alert(Base):
    """Something unusual that deserves a human look."""

    __tablename__ = "alerts"

    id: Mapped[int] = mapped_column(primary_key=True)
    kind: Mapped[str] = mapped_column(String(20))  # "rising_term" or "negative_tone"
    # The term that is rising, or the brand with a bad tone.
    subject: Mapped[str] = mapped_column(String(100), index=True)
    message: Mapped[str] = mapped_column(Text)  # one French sentence for the analyst
    created_at: Mapped[datetime] = mapped_column(UtcDateTime, index=True)
    # The items that prove the alert, so that it can always be traced back.
    evidence_item_ids: Mapped[list[int]] = mapped_column(JSON, default=list)

    # The human verdict: "pending", then "confirmed" or "rejected".
    status: Mapped[str] = mapped_column(String(10), default="pending", index=True)
    analyst_note: Mapped[str | None] = mapped_column(Text)
    reviewed_at: Mapped[datetime | None] = mapped_column(UtcDateTime)
