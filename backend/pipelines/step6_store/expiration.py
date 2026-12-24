"""Delete the items that we have kept long enough.

Pipeline: step 6, *stockage de l'information* (Chapter 2, §3.1.6).

Old texts are no longer useful for a real-time veille, and they link to real
people. Deleting them protects the authors and keeps the database small.
"""

from datetime import date

from sqlalchemy import delete
from sqlalchemy.orm import Session

from backend.models import Item
from backend.pipelines.step6_store.utc_days import start_of_day


def delete_items_before(session: Session, first_kept_day: date) -> int:
    """Delete all the items published before this day. Return how many.

    Call it only after archiving. The database deletes the brands of the items at
    the same time (`ON DELETE CASCADE`).
    """
    result = session.execute(delete(Item).where(Item.published_at < start_of_day(first_kept_day)))
    return result.rowcount
