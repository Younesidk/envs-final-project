"""Read the queue, keep what matters, and store it in the database.

Pipeline: step 3, *regrouper les informations* (Chapter 2, §3.1.3), between the
queue filled by step 2 and the `items` table read by step 4.

Course concepts:
- *agrégation*, a form of curation: bringing together in one place the relevant
  content on one subject (Chapter 3, §3.2);
- fighting the *surcharge d'informations* (Chapter 3, §1.3): most of the posts
  are off topic, and we drop them before they reach the database.

How messages are never lost
---------------------------
The queue gives a batch only once, unless the program restarts. So we follow this
order: read a batch, save it in ONE transaction, and only then tell the queue that
it is done.

- If the database fails, nothing was saved. The batch stays in `_unfinished_batch`
  and the next call works on it again, instead of reading a new one.
- If the program stops in between, the queue was not told "done", so it gives the
  same messages again after the restart. Storing them twice is impossible, because
  known items are recognised (see `copy_removal.py`).
"""

import logging
from threading import Event

from sqlalchemy.exc import IntegrityError, InterfaceError, OperationalError

from backend.core.clock import now_utc
from backend.core.database import SessionFactory
from backend.core.message_queue import MessageQueue, QueuedMessage
from backend.pipelines.step1_define_needs import WatchSheet
from backend.pipelines.step3_group.copy_removal import remove_copies
from backend.pipelines.step3_group.deletions import RecentDeletions, delete_items
from backend.pipelines.step3_group.item_filing import ItemFiler
from backend.pipelines.step3_group.message_reader import read_messages

logger = logging.getLogger(__name__)

# Large enough to catch up quickly after a pause, small enough for a short transaction.
MAXIMUM_BATCH_SIZE = 500
SECONDS_TO_WAIT_FOR_MESSAGES = 1.0
SECONDS_BEFORE_RETRY = 5.0

# Failures that a new try can solve:
# - the first two mean that the database is stopped, restarting or unreachable;
# - IntegrityError means that another program has just stored one of our items. On
#   the next try, that item is recognised as known.
# Any other error is a bug. We let it stop the program, so that somebody sees it.
TEMPORARY_FAILURES = (OperationalError, InterfaceError, IntegrityError)


class GroupPipeline:
    """Turns the raw messages of the queue into filed items."""

    def __init__(
        self,
        queue: MessageQueue,
        sessions: SessionFactory,
        sheet: WatchSheet,
        author_code_secret: str,
    ) -> None:
        """Prepare the filters. Nothing is read before `run` is called."""
        self._queue = queue
        self._sessions = sessions
        self._filer = ItemFiler(sheet, author_code_secret)
        self._recent_deletions = RecentDeletions()
        # Messages read from the queue but not safely stored yet.
        self._unfinished_batch: list[QueuedMessage] = []

    def run(self, stop: Event) -> None:
        """Handle the messages as they arrive, until `stop` is set."""
        while not stop.is_set():
            try:
                self.process_waiting_messages()
            except TEMPORARY_FAILURES as error:
                # Only the kind of error: its full text would contain the posts.
                logger.warning(
                    "Database failure (%s). New try in %d s with the same %d messages.",
                    type(error).__name__,
                    SECONDS_BEFORE_RETRY,
                    len(self._unfinished_batch),
                )
                # Like a pause, but it ends at once if we are asked to stop.
                stop.wait(SECONDS_BEFORE_RETRY)

    def process_waiting_messages(self) -> int:
        """Handle one batch and return how many messages it contained.

        If the database fails, the error is raised and the batch is remembered:
        call this method again to retry the same messages.
        """
        if not self._unfinished_batch:
            self._unfinished_batch = self._queue.read_batch(
                MAXIMUM_BATCH_SIZE, SECONDS_TO_WAIT_FOR_MESSAGES
            )
        # Kafka refuses a confirmation when nothing was read, so we stop here.
        if not self._unfinished_batch:
            return 0

        self._store(self._unfinished_batch)
        self._queue.mark_batch_as_done()

        batch_size = len(self._unfinished_batch)
        self._unfinished_batch = []
        return batch_size

    def _store(self, messages: list[QueuedMessage]) -> None:
        """Apply a whole batch to the database, entirely or not at all."""
        raw_items, deleted_ids = read_messages(messages)

        # An item deleted by its author must not be stored, whichever of the two
        # messages comes first. That is why deletions are handled before items.
        self._recent_deletions.remember(deleted_ids)
        existing_items = [
            raw_item for raw_item in raw_items if raw_item.external_id not in self._recent_deletions
        ]
        relevant_items = self._filer.file_all(existing_items, now=now_utc())

        # `begin` commits at the end of the block, or cancels everything on error.
        with self._sessions.begin() as session:
            deleted_count = delete_items(session, deleted_ids)
            new_items = remove_copies(session, relevant_items)
            session.add_all(new_items)

        # Most batches change nothing: do not fill the log with them.
        if new_items or deleted_count:
            logger.info(
                "%d messages read: %d items stored, %d deleted by their author.",
                len(messages),
                len(new_items),
                deleted_count,
            )
