"""Respect the authors who delete their posts: our copy disappears too.

Pipeline: step 3, *regrouper*. See "Privacy choices" in docs/ARCHITECTURE.md.

The trap: posts and deletions travel in two separate lines of the queue, and
nothing guarantees their order between the two. After a pause, we may read "post X
was deleted" before post X itself. Deleting is then useless, and X would be stored
a moment later and stay. So we also remember the recent deletions.

Limit: Bluesky tells us about a deletion once, when it happens. If the application
is stopped at that moment, our copy stays until it expires (step 6).
"""

from sqlalchemy import delete
from sqlalchemy.orm import Session

from backend.models import Item

# Several hours of deletions, for about 15 MB of memory.
MAXIMUM_REMEMBERED_DELETIONS = 100_000


def delete_items(session: Session, external_ids: list[str]) -> int:
    """Delete our copies of these items and return how many we had.

    The database deletes their brands at the same time (`ON DELETE CASCADE`).
    """
    if not external_ids:
        return 0
    result = session.execute(delete(Item).where(Item.external_id.in_(external_ids)))
    return result.rowcount


class RecentDeletions:
    """Remembers the latest deleted identifiers, and forgets the oldest ones.

    A deleted post never comes back: Bluesky does not reuse an identifier. The
    memory is lost when the program restarts, which is a known limit.
    """

    def __init__(self, maximum: int = MAXIMUM_REMEMBERED_DELETIONS) -> None:
        """Start with an empty memory of `maximum` places."""
        self._maximum = maximum
        # A dictionary, used only for its keys: searching is immediate, as in a
        # set, but it also keeps the order of arrival.
        self._external_ids: dict[str, None] = {}

    def remember(self, external_ids: list[str]) -> None:
        """Add identifiers. The oldest ones leave when there is no place left."""
        for external_id in external_ids:
            self._external_ids[external_id] = None
        while len(self._external_ids) > self._maximum:
            oldest_id = next(iter(self._external_ids))
            del self._external_ids[oldest_id]

    def __contains__(self, external_id: str) -> bool:
        """Allow to write `external_id in recent_deletions`."""
        return external_id in self._external_ids
