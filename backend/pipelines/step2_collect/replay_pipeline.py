"""Send a recording to the queue as if it had just happened.

Pipeline: step 2, *collecter*. It takes the place of the live collectors during a
demonstration without internet. The file comes from `record_pipeline.py`.

The rest of the application only looks at recent items. So every date is moved by
the same duration, chosen so that the newest item is dated "now". The content and
the time between two items stay exactly as they were.
"""

import logging
from datetime import datetime
from pathlib import Path

from backend.core.clock import now_utc
from backend.core.message_queue import MessageQueue
from backend.core.messages import RAW_ITEMS_TOPIC, RawItem

logger = logging.getLogger(__name__)

RECORD_COMMAND = "python -m backend.run_pipeline record"


class ReplayPipeline:
    """Publishes the items of a recording, moved to the present."""

    def __init__(self, queue: MessageQueue, path: Path) -> None:
        """Choose the queue to fill and the recording to read."""
        self._queue = queue
        self._path = path

    def run(self) -> None:
        """Publish the whole recording once."""
        recorded_items = read_recording(self._path)
        for item in move_to_present(recorded_items, present=now_utc()):
            self._queue.publish(RAW_ITEMS_TOPIC, item)
        logger.info("%d recorded items sent to the queue.", len(recorded_items))


def read_recording(path: Path) -> list[RawItem]:
    """Return the items of a recording. Explain what to do if there are none."""
    if not path.exists():
        raise FileNotFoundError(
            f"Enregistrement introuvable : {path}. Créez-le avec : {RECORD_COMMAND}"
        )

    with path.open(encoding="utf-8") as file:
        items = [RawItem.model_validate_json(line) for line in file]
    if not items:
        raise ValueError(f"L'enregistrement {path} est vide. Recréez-le avec : {RECORD_COMMAND}")
    return items


def move_to_present(items: list[RawItem], present: datetime) -> list[RawItem]:
    """Return copies of the items, all moved so that the newest is dated `present`.

    Example: items dated Monday 10:00 and Monday 11:00, moved to Friday 15:00,
    become Friday 14:00 and Friday 15:00.
    """
    newest_date = max(item.published_at for item in items)
    offset = present - newest_date
    return [item.model_copy(update={"published_at": item.published_at + offset}) for item in items]
