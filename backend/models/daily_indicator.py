"""Table of daily totals: the long-term memory of the veille (step 6).

Raw texts expire after some days, but these numbers stay. They contain nothing
personal, so they can be kept and compared from one month to the next.
"""

from datetime import date

from sqlalchemy import Date, String
from sqlalchemy.orm import Mapped, mapped_column

from backend.models.base import Base


class DailyIndicator(Base):
    """The totals of one brand, for one day (UTC) and one type of source."""

    __tablename__ = "daily_indicators"

    day: Mapped[date] = mapped_column(Date, primary_key=True)
    brand: Mapped[str] = mapped_column(String(100), primary_key=True)
    source_type: Mapped[str] = mapped_column(String(10), primary_key=True)
    mention_count: Mapped[int]
    positive_count: Mapped[int]
    neutral_count: Mapped[int]
    negative_count: Mapped[int]
