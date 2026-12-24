"""Table of collected items: posts and press articles that match our subject.

Step 3 (regrouper) creates the rows. Step 4 (analyser) fills the columns of the
"analysis" part. Step 6 (stockage) deletes the rows that are too old.

Course concept: once grouped and given a context, a *donnée* becomes an
*information* (Chapter 3, §1.1).
"""

from datetime import datetime

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.models.base import Base, UtcDateTime


class Item(Base):
    """One post or one article."""

    __tablename__ = "items"

    id: Mapped[int] = mapped_column(primary_key=True)

    # ── Where it comes from ──────────────────────────────────────────────────
    external_id: Mapped[str] = mapped_column(String(1000), unique=True)
    source_type: Mapped[str] = mapped_column(String(10), index=True)  # "formal" or "informal"
    source_name: Mapped[str] = mapped_column(String(100), index=True)
    # The link lets an analyst check the original. It is how we cite our source.
    url: Mapped[str] = mapped_column(String(1000))

    # ── What it says ─────────────────────────────────────────────────────────
    title: Mapped[str | None] = mapped_column(Text)
    text: Mapped[str] = mapped_column(Text)
    language: Mapped[str | None] = mapped_column(String(10))
    published_at: Mapped[datetime] = mapped_column(UtcDateTime, index=True)
    collected_at: Mapped[datetime] = mapped_column(UtcDateTime)

    # ── How it is filed (step 3) ─────────────────────────────────────────────
    # One of the "types de veille" of the watch sheet, such as "technologique".
    watch_type: Mapped[str] = mapped_column(String(30), index=True)
    # Fingerprint of the cleaned text. Two equal fingerprints mean a copy.
    text_fingerprint: Mapped[str] = mapped_column(String(64), index=True)
    # Codes that replace the real identifiers. They are used by the reply graph.
    author_code: Mapped[str | None] = mapped_column(String(16), index=True)
    reply_to_author_code: Mapped[str | None] = mapped_column(String(16))
    brands: Mapped[list["ItemBrand"]] = relationship(
        back_populates="item", cascade="all, delete-orphan", lazy="selectin"
    )

    # ── Analysis (step 4). Empty until the item has been analysed. ───────────
    analysed_at: Mapped[datetime | None] = mapped_column(UtcDateTime, index=True)
    tone: Mapped[str | None] = mapped_column(String(10))  # positive / neutral / negative
    tone_confidence: Mapped[float | None]  # from 0 to 1
    # The five "critères de l'information" (Chapter 3, §1.2), each from 1 to 5.
    # They are estimates made by simple rules, not proven facts.
    reliability: Mapped[int | None]  # fiabilité de la source
    reputation: Mapped[int | None]  # réputation de l'auteur
    objectivity: Mapped[int | None]  # objectivité
    accuracy: Mapped[int | None]  # exactitude
    freshness: Mapped[int | None]  # actualité
    # Average of the five criteria, turned into a mark from 0 to 100.
    credibility: Mapped[int | None]


class ItemBrand(Base):
    """Says that an item mentions a brand. One item can mention several."""

    __tablename__ = "item_brands"

    item_id: Mapped[int] = mapped_column(
        ForeignKey("items.id", ondelete="CASCADE"), primary_key=True
    )
    brand: Mapped[str] = mapped_column(String(100), primary_key=True, index=True)
    item: Mapped[Item] = relationship(back_populates="brands")
