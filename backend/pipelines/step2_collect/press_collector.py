"""Visit every press feed regularly and send the new articles to the queue.

Pipeline: step 2, *collecter les sources d'informations* (Chapter 2, §3.1.2).

Course concept: the press is a *formal* source (Chapter 3, §1.4). It is slower
than social networks, but it is written and checked by professionals.

A feed does not warn us when it changes, so we must come back and look. Each feed
has its own timetable: one site that is down does not delay the others.
"""

import logging
import time
from dataclasses import dataclass, field
from threading import Event

from backend.core.message_queue import MessageQueue
from backend.core.messages import RAW_ITEMS_TOPIC, RawItem
from backend.pipelines.step1_define_needs import PressFeed
from backend.pipelines.step2_collect.growing_pause import GrowingPause
from backend.pipelines.step2_collect.press_feed_reader import read_feed

logger = logging.getLogger(__name__)

# Newspapers publish a few articles per hour: visiting more often is impolite.
SECONDS_BETWEEN_VISITS = 5 * 60
# After a failure we come back sooner, then less and less often.
FIRST_PAUSE_AFTER_FAILURE = 30
LONGEST_PAUSE_AFTER_FAILURE = 60 * 60

SECONDS_BETWEEN_STOP_CHECKS = 1


@dataclass
class PlannedVisit:
    """The timetable of one feed."""

    feed: PressFeed
    # Compared with `time.monotonic()`. Zero means "as soon as possible".
    next_visit_at: float = 0.0
    pause_after_failure: GrowingPause = field(
        default_factory=lambda: GrowingPause(FIRST_PAUSE_AFTER_FAILURE, LONGEST_PAUSE_AFTER_FAILURE)
    )


class PressCollector:
    """Sends the articles of all the feeds to the queue, each one only once."""

    def __init__(self, queue: MessageQueue, feeds: list[PressFeed]) -> None:
        """Plan a first visit to every feed."""
        self._queue = queue
        self._planned_visits = [PlannedVisit(feed) for feed in feeds]
        # A feed lists the same articles for days: remember what was sent.
        self._published_ids: set[str] = set()

    def run(self, stop: Event) -> None:
        """Visit the feeds, each at its own time, until `stop` is set."""
        while not stop.is_set():
            for visit in self._planned_visits:
                if stop.is_set():
                    return
                if visit.next_visit_at <= time.monotonic():
                    self._visit_feed(visit, stop)
            stop.wait(SECONDS_BETWEEN_STOP_CHECKS)

    def _visit_feed(self, visit: PlannedVisit, stop: Event) -> None:
        """Read one feed, publish what is new, and plan the next visit."""
        try:
            articles = read_feed(visit.feed)
        except Exception as error:
            # Any error is caught, even an unexpected one: whatever is wrong with
            # this feed, the other feeds must still be visited.
            seconds = visit.pause_after_failure.next_seconds()
            visit.next_visit_at = time.monotonic() + seconds
            logger.warning(
                "%s could not be read (%s). New try in %d s.", visit.feed.name, error, seconds
            )
            return

        # The download may have been long: do not publish after a stop.
        if stop.is_set():
            return

        new_article_count = self.publish_new_articles(articles)
        visit.pause_after_failure.reset()
        visit.next_visit_at = time.monotonic() + SECONDS_BETWEEN_VISITS
        logger.info("%s: %d new articles.", visit.feed.name, new_article_count)

    def publish_new_articles(self, articles: list[RawItem]) -> int:
        """Send the articles not sent yet during this run. Return how many."""
        new_article_count = 0
        for article in articles:
            if article.external_id in self._published_ids:
                continue
            self._queue.publish(RAW_ITEMS_TOPIC, article)
            self._published_ids.add(article.external_id)
            new_article_count += 1
        return new_article_count
