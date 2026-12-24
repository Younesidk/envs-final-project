"""Collect everything that is written on Bluesky, as it happens.

Pipeline: step 2, *collecter les sources d'informations* (Chapter 2, §3.1.2).

Course concept: social networks are *informal* sources (Chapter 3, §1.4). They
are fast and spontaneous, but not verified.

Every post goes to the queue, even off topic: choosing is the job of step 3.
"""

import logging
import time
from threading import Event

from backend.core.message_queue import MessageQueue
from backend.core.messages import DELETED_ITEMS_TOPIC, RAW_ITEMS_TOPIC, DeletedItem
from backend.pipelines.step1_define_needs import SocialSource
from backend.pipelines.step2_collect.bluesky_stream import BlueskyStream

logger = logging.getLogger(__name__)

SECONDS_BETWEEN_REPORTS = 60


class BlueskyCollector:
    """Sends the posts of Bluesky, and their deletions, to the queue."""

    def __init__(self, queue: MessageQueue, source: SocialSource) -> None:
        """Prepare the connection. It opens when `run` is called."""
        self._queue = queue
        # Kept here so that a second call to `run` continues where we stopped.
        self._stream = BlueskyStream(source)

    def run(self, stop: Event) -> None:
        """Collect until `stop` is set."""
        post_count = 0
        last_report_at = time.monotonic()

        for message in self._stream.read_messages(stop):
            # When an author deletes a post, step 3 must delete our copy as well.
            if isinstance(message, DeletedItem):
                self._queue.publish(DELETED_ITEMS_TOPIC, message)
                continue

            self._queue.publish(RAW_ITEMS_TOPIC, message)
            post_count += 1

            if time.monotonic() - last_report_at >= SECONDS_BETWEEN_REPORTS:
                logger.info("%d Bluesky posts collected since the last report.", post_count)
                post_count = 0
                last_report_at = time.monotonic()
