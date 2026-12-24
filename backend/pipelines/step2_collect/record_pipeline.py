"""Save the last hours of real posts and articles to a file.

Pipeline: step 2, *collecter*. The file is then sent to the queue again by
`replay_pipeline.py`. This allows a demonstration without internet, with real
history instead of invented data.

The file has one item per line, in JSON, from the oldest to the newest.
"""

import logging
import time
from datetime import datetime, timedelta
from pathlib import Path
from threading import Event

from backend.core.clock import now_utc
from backend.core.messages import DeletedItem, RawItem
from backend.pipelines.step1_define_needs import WatchSheet
from backend.pipelines.step2_collect.author_codes import AuthorCoder
from backend.pipelines.step2_collect.bluesky_stream import BlueskyStream
from backend.pipelines.step2_collect.brand_prefilter import BrandPrefilter
from backend.pipelines.step2_collect.press_feed_reader import read_feed

logger = logging.getLogger(__name__)

SECONDS_BETWEEN_REPORTS = 5
# Bluesky forgets old events. Beyond this gap, we say that history is missing.
ACCEPTABLE_GAP = timedelta(minutes=5)


class RecordPipeline:
    """Records the recent past, as fast as Bluesky can send it."""

    def __init__(self, sheet: WatchSheet, path: Path) -> None:
        """Choose the watch sheet that says what is on topic, and the file to write."""
        self._sheet = sheet
        self._path = path
        self._prefilter = BrandPrefilter(sheet)

    def run(self, hours: float) -> None:
        """Record the on-topic posts of the past `hours` and the current articles.

        An existing file is replaced, but only at the end, when all is collected.
        """
        recording_started_at = now_utc()
        oldest_moment = recording_started_at - timedelta(hours=hours)

        posts = self._collect_past_posts(oldest_moment, recording_started_at)
        articles = self._collect_current_articles()
        if not posts and not articles:
            logger.error("Nothing on topic was found, so no file was written.")
            return

        write_recording(posts + articles, self._path)
        logger.info(
            "Recording finished: %d posts and %d articles in %s.",
            len(posts),
            len(articles),
            self._path,
        )

    def _collect_past_posts(self, start: datetime, end: datetime) -> list[RawItem]:
        """Read the history of Bluesky from `start` to `end`. Keep what is on topic."""
        # The key is the external_id, so that a deletion can find its post.
        kept_posts: dict[str, RawItem] = {}
        is_over = Event()
        is_first_post = True
        last_report_at = time.monotonic()

        for message in BlueskyStream(self._sheet.social_source, start).read_messages(is_over):
            self.update_kept_posts(kept_posts, message)
            # A deletion has no date, so it cannot tell us how far we are.
            if isinstance(message, DeletedItem):
                continue

            if is_first_post:
                _warn_if_history_is_missing(start, message.published_at)
                is_first_post = False

            # After the past, the server continues with live posts, for ever. We
            # stop when we reach the moment when the recording was started.
            if message.published_at >= end:
                is_over.set()

            if time.monotonic() - last_report_at >= SECONDS_BETWEEN_REPORTS:
                _report_progress(start, end, message.published_at, len(kept_posts))
                last_report_at = time.monotonic()

        return list(kept_posts.values())

    def update_kept_posts(
        self, kept_posts: dict[str, RawItem], message: RawItem | DeletedItem
    ) -> None:
        """Apply one event of the past to the posts kept so far.

        `kept_posts` is modified. Its keys are the `external_id` of the posts.
        """
        # A deleted post must not be in the file. An edited post is judged again,
        # because its new text may be off topic. So the old version always goes.
        kept_posts.pop(message.external_id, None)

        if isinstance(message, RawItem) and self._prefilter.may_be_on_topic(message):
            kept_posts[message.external_id] = message

    def _collect_current_articles(self) -> list[RawItem]:
        """Read every press feed once. A feed that fails is logged and skipped."""
        kept_articles = []
        for feed in self._sheet.press_feeds:
            try:
                articles = read_feed(feed)
            except Exception as error:
                # Any error is caught: one broken feed must not ruin the recording.
                logger.warning("%s could not be read (%s). It is skipped.", feed.name, error)
                continue
            kept_articles += [
                article for article in articles if self._prefilter.may_be_on_topic(article)
            ]
        return kept_articles


def write_recording(items: list[RawItem], path: Path) -> None:
    """Write the items to `path`, oldest first, with the authors replaced by codes."""
    author_coder = AuthorCoder()
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as file:
        for item in sorted(items, key=lambda item: item.published_at):
            file.write(author_coder.hide_authors(item).model_dump_json() + "\n")


def _warn_if_history_is_missing(asked: datetime, received: datetime) -> None:
    """Warn when Bluesky no longer has the beginning of the period we asked for."""
    if received - asked > ACCEPTABLE_GAP:
        logger.warning(
            "Bluesky's history only starts at %s UTC: the recording will be shorter than asked.",
            received.strftime("%Y-%m-%d %H:%M"),
        )


def _report_progress(start: datetime, end: datetime, reached: datetime, kept_count: int) -> None:
    """Log how much of the period has been read."""
    percent = 100 * (reached - start) / (end - start)
    logger.info("%.0f %% of the period read, %d posts kept.", percent, kept_count)
