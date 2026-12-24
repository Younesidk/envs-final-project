"""Leave out the items that we already have.

Pipeline: step 3, *regrouper*, just before storing.

Two different things are called a copy here:
- the same item received twice (same `external_id`): press feeds repeat their
  articles at every visit, and the queue repeats its messages after a crash;
- the same text published several times (same fingerprint): often a robot. If we
  counted each copy, one robot could create a false tendency.

In both cases we keep the first one received. So a post that is edited later stays
in its first version.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.models import Item


def remove_copies(session: Session, items: list[Item]) -> list[Item]:
    """Return the items that are neither in the database nor twice in the list."""
    if not items:
        return []

    # Two questions for the whole batch, instead of two per item.
    external_ids = [item.external_id for item in items]
    fingerprints = [item.text_fingerprint for item in items]
    known_ids = set(
        session.scalars(select(Item.external_id).where(Item.external_id.in_(external_ids)))
    )
    known_fingerprints = set(
        session.scalars(
            select(Item.text_fingerprint).where(Item.text_fingerprint.in_(fingerprints))
        )
    )

    new_items = []
    for item in items:
        if item.external_id in known_ids or item.text_fingerprint in known_fingerprints:
            continue
        new_items.append(item)
        # From now on this item is known too, for the rest of the batch.
        known_ids.add(item.external_id)
        known_fingerprints.add(item.text_fingerprint)
    return new_items
