"""Table of rising terms, refreshed by step 4 (analyser).

Course concept: these are candidate *signaux faibles* (Chapter 2, §1.1,
definition 4). The machine proposes them; only a human can judge them.
"""

from datetime import datetime

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from backend.models.base import Base, UtcDateTime


class TermTrend(Base):
    """How often a term appears now, compared with its usual level.

    The table holds only the latest calculation: step 4 replaces all the rows.
    """

    __tablename__ = "term_trends"

    id: Mapped[int] = mapped_column(primary_key=True)
    term: Mapped[str] = mapped_column(String(100), unique=True)
    recent_count: Mapped[int]  # different authors or articles using it recently
    # The count we would expect in a period of the same length, judging by the past.
    usual_count: Mapped[float]
    rising_ratio: Mapped[float]  # 3.0 means "three times more than usual"
    calculated_at: Mapped[datetime] = mapped_column(UtcDateTime)
