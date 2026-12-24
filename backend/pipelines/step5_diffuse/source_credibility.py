"""Average the credibility marks of each source.

Pipeline: step 5, *diffuser l'information* (Chapter 2, §3.1.5).
Course concept: the five *critères de l'information*, fiabilité, réputation,
objectivité, exactitude and actualité (Chapter 3, §1.2). Step 4 estimates them
for each item. They are estimates made by simple rules, never proven facts.
"""

from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.models import Item
from backend.schemas.items import SourceCredibilityView


def measure_source_credibility(session: Session, since: datetime) -> list[SourceCredibilityView]:
    """Return the average marks of each source, most credible first.

    Only items already marked by step 4 are counted, so a source that has no
    marked item yet does not appear.
    """
    average_credibility = func.avg(Item.credibility)
    rows = session.execute(
        select(
            Item.source_name,
            Item.source_type,
            func.count().label("item_count"),
            func.avg(Item.reliability).label("reliability"),
            func.avg(Item.reputation).label("reputation"),
            func.avg(Item.objectivity).label("objectivity"),
            func.avg(Item.accuracy).label("accuracy"),
            func.avg(Item.freshness).label("freshness"),
            average_credibility.label("credibility"),
        )
        .where(Item.published_at >= since, Item.credibility.is_not(None))
        .group_by(Item.source_name, Item.source_type)
        .order_by(average_credibility.desc(), Item.source_name)
    )
    return [
        SourceCredibilityView(
            source_name=row.source_name,
            source_type=row.source_type,
            item_count=row.item_count,
            reliability=_round_mark(row.reliability),
            reputation=_round_mark(row.reputation),
            objectivity=_round_mark(row.objectivity),
            accuracy=_round_mark(row.accuracy),
            freshness=_round_mark(row.freshness),
            credibility=_round_mark(row.credibility),
        )
        for row in rows
    ]


def _round_mark(average: float) -> float:
    # PostgreSQL gives an exact Decimal and SQLite a float: make both a float.
    # One decimal is enough for an estimate.
    return round(float(average), 1)
