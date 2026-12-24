"""Ready-made items and alerts, shared by the tests of step 5 and of the API.

This file contains no test. Each function builds a valid object, and a test
changes only the values it cares about.
"""

from datetime import timedelta
from itertools import count

from backend.core.clock import now_utc
from backend.models import Alert, Item, ItemBrand, TermTrend

next_number = count(1)


def make_item(brands=("ChatGPT",), minutes_ago=10, **changes) -> Item:
    """Build an informal, positive, already analysed post."""
    number = next(next_number)
    published_at = now_utc() - timedelta(minutes=minutes_ago)
    values = {
        "external_id": f"at://example/{number}",
        "source_type": "informal",
        "source_name": "Bluesky",
        "url": f"https://example.org/{number}",
        "text": "Un message sur les assistants IA",
        "language": "fr",
        "published_at": published_at,
        "collected_at": published_at,
        "watch_type": "technologique",
        "text_fingerprint": f"fingerprint-{number}",
        "analysed_at": published_at,
        "tone": "positive",
        "reliability": 2,
        "reputation": 2,
        "objectivity": 3,
        "accuracy": 3,
        "freshness": 5,
        "credibility": 60,
    }
    return Item(**(values | changes), brands=[ItemBrand(brand=brand) for brand in brands])


def make_article(brands=("ChatGPT",), **changes) -> Item:
    """Build a press article: a formal source."""
    values = {"source_type": "formal", "source_name": "Numerama", "title": "Un article"}
    return make_item(brands, **(values | changes))


def make_alert(**changes) -> Alert:
    """Build a rising-term alert that nobody has judged yet."""
    values = {
        "kind": "rising_term",
        "subject": "mode agent",
        "message": "« mode agent » est en forte hausse.",
        "created_at": now_utc(),
        "evidence_item_ids": [],
        "status": "pending",
    }
    return Alert(**(values | changes))


def make_trend(term="mode agent", **changes) -> TermTrend:
    """Build a term used three times more than usual."""
    values = {
        "recent_count": 12,
        "usual_count": 4.0,
        "rising_ratio": 3.0,
        "calculated_at": now_utc(),
    }
    return TermTrend(term=term, **(values | changes))


def save(sessions, *rows) -> None:
    """Store some rows in the temporary database."""
    with sessions() as session:
        session.add_all(rows)
        session.commit()
