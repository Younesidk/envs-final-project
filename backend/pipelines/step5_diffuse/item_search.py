"""Find the stored items that match the filters chosen on screen.

Pipeline: step 5, *diffuser l'information* (Chapter 2, §3.1.5). This is how an
analyst goes from a number on a chart back to the posts behind it.
"""

from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import ColumnElement, func, or_, select
from sqlalchemy.orm import Session

from backend.models import Item, ItemBrand
from backend.pipelines.step5_diffuse.item_views import show_item
from backend.schemas.items import ItemPageView


@dataclass(frozen=True)
class ItemFilters:
    """What the user is looking for. A filter left at None accepts everything."""

    since: datetime
    brand: str | None = None
    source_type: str | None = None
    tone: str | None = None
    watch_type: str | None = None
    # Words to find in the title or in the text, in upper or lower case.
    search: str | None = None


def search_items(session: Session, filters: ItemFilters, limit: int, offset: int) -> ItemPageView:
    """Return one page of matching items, newest first, and the total number of matches."""
    conditions = _list_conditions(filters)
    total = session.scalar(select(func.count()).select_from(Item).where(*conditions))
    items = session.scalars(
        select(Item)
        .where(*conditions)
        # Two items can have the same date. The id then decides, so that an item
        # never appears on two pages.
        .order_by(Item.published_at.desc(), Item.id.desc())
        .limit(limit)
        .offset(offset)
    )
    return ItemPageView(total=total, items=[show_item(item) for item in items])


def _list_conditions(filters: ItemFilters) -> list[ColumnElement[bool]]:
    """Translate each filter that was filled in into one database condition."""
    conditions = [Item.published_at >= filters.since]
    if filters.brand:
        conditions.append(Item.brands.any(ItemBrand.brand == filters.brand))
    if filters.source_type:
        conditions.append(Item.source_type == filters.source_type)
    if filters.tone:
        conditions.append(Item.tone == filters.tone)
    if filters.watch_type:
        conditions.append(Item.watch_type == filters.watch_type)
    if filters.search and filters.search.strip():
        conditions.append(_title_or_text_contains(filters.search.strip()))
    return conditions


def _title_or_text_contains(words: str) -> ColumnElement[bool]:
    # In SQL, % and _ mean "anything". autoescape makes them ordinary characters,
    # so that searching "100%" really finds "100%".
    return or_(
        Item.title.icontains(words, autoescape=True),
        Item.text.icontains(words, autoescape=True),
    )
