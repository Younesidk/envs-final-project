"""Run the two collectors side by side: Bluesky and the press.

Pipeline: step 2, *collecter les sources d'informations* (Chapter 2, §3.1.2).
The messages go to the queue, where step 3 reads them.

Course concept: a good veille crosses *informal* sources (what people say) with
*formal* ones (what journalists publish, Chapter 3, §1.4). Each kind has its own
thread, so a problem with one never stops the other.
"""

import logging
from collections.abc import Callable
from threading import Event, Thread

from backend.core.message_queue import MessageQueue
from backend.pipelines.step1_define_needs import WatchSheet
from backend.pipelines.step2_collect.bluesky_collector import BlueskyCollector
from backend.pipelines.step2_collect.growing_pause import GrowingPause
from backend.pipelines.step2_collect.press_collector import PressCollector

logger = logging.getLogger(__name__)

# On Windows, Ctrl+C is only noticed between two waits, so waits must be short.
SECONDS_BETWEEN_STOP_CHECKS = 1
# A collector may be in the middle of a download when we ask it to stop.
SECONDS_TO_FINISH = 5


class CollectPipeline:
    """Collects posts and articles until it is asked to stop."""

    def __init__(self, queue: MessageQueue, sheet: WatchSheet) -> None:
        """Prepare one collector per kind of source."""
        self._bluesky_collector = BlueskyCollector(queue, sheet.social_source)
        self._press_collector = PressCollector(queue, sheet.press_feeds)

    def run(self, stop: Event) -> None:
        """Collect from both kinds of source until `stop` is set."""
        threads = [
            _start_thread("Bluesky", self._bluesky_collector.run, stop),
            _start_thread("Press", self._press_collector.run, stop),
        ]

        try:
            while not stop.is_set():
                stop.wait(SECONDS_BETWEEN_STOP_CHECKS)
        finally:
            # Also reached after Ctrl+C: tell both threads to finish.
            stop.set()
            for thread in threads:
                thread.join(SECONDS_TO_FINISH)
        logger.info("Collection stopped.")


def _start_thread(source_name: str, collect: Callable[[Event], None], stop: Event) -> Thread:
    """Start one collector in its own thread."""
    # daemon=True: a slow download cannot prevent the program from closing.
    thread = Thread(
        target=_keep_collecting, args=(source_name, collect, stop), name=source_name, daemon=True
    )
    thread.start()
    return thread


def _keep_collecting(source_name: str, collect: Callable[[Event], None], stop: Event) -> None:
    """Run a collector, and start it again if it fails.

    The collectors already handle the usual network problems themselves. This is
    the safety net for everything else, such as a queue that refuses a message.
    """
    pause = GrowingPause()
    while not stop.is_set():
        try:
            collect(stop)
        except Exception:
            seconds = pause.next_seconds()
            logger.exception("%s collector failed. New try in %d s.", source_name, seconds)
            stop.wait(seconds)
