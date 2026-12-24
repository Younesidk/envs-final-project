"""Keep the numbers for a long time, and the texts for a short time.

Pipeline: step 6, *stockage de l'information* (Chapter 2, §3.1.6). It reads the
items analysed by step 4 and fills the table of daily totals.

Why expire by WHOLE days
------------------------
The archive is recomputed at every pass, because the items of a day keep changing:
new ones arrive, step 4 gives them a tone, authors delete some.

Suppose we deleted the items hour by hour. At noon, half of the oldest day would be
gone, and recomputing it would replace "100 mentions" by "50". The archive would
shrink, then disappear, although its purpose is to stay.

So a day is always complete or completely gone: it is archived one last time, then
all its items are deleted, in the same transaction.
"""

import logging
from datetime import date, timedelta

from backend.core.clock import now_utc
from backend.core.database import SessionFactory
from backend.pipelines.step1_define_needs import WatchSheet
from backend.pipelines.step6_store.daily_archive import (
    archive_expiring_days,
    archive_kept_days,
)
from backend.pipelines.step6_store.expiration import delete_items_before

logger = logging.getLogger(__name__)


class StorePipeline:
    """Archives the daily totals, then deletes the items that are too old."""

    def __init__(self, sessions: SessionFactory, sheet: WatchSheet) -> None:
        """Remember how long the items must be kept."""
        self._sessions = sessions
        self._keep_items_days = sheet.storage.keep_items_days

    def run(self) -> None:
        """Do one pass. Running it again changes nothing if no item changed."""
        today = now_utc().date()
        first_kept_day = find_first_kept_day(today, self._keep_items_days)

        # One transaction: we never delete a day whose archive was not saved.
        with self._sessions.begin() as session:
            archive_expiring_days(session, first_kept_day)
            archive_kept_days(session, first_kept_day, today)
            deleted_count = delete_items_before(session, first_kept_day)

        logger.info("Daily totals archived. %d expired items deleted.", deleted_count)


def find_first_kept_day(today: date, keep_items_days: int) -> date:
    """Return the oldest day (UTC) whose items we still keep.

    Example with 30 days: on 31 January, the items of 1 January are kept, and those
    of 31 December are deleted. An item is never deleted early: it lives between 30
    and 31 days, because we wait for the end of its day.
    """
    return today - timedelta(days=keep_items_days)
