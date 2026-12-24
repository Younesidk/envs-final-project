"""Start any pipeline of the project from the command line.

    uv run python -m backend.run_pipeline collect     step 2, until Ctrl+C
    uv run python -m backend.run_pipeline group       step 3, until Ctrl+C
    uv run python -m backend.run_pipeline analyse     step 4, every minute
    uv run python -m backend.run_pipeline store       step 6, every minute

Two more commands prepare a demonstration that works without internet:

    uv run python -m backend.run_pipeline record --hours 24
    uv run python -m backend.run_pipeline replay

Ctrl+C lets a step finish its current work. Press it twice to stop at once.

Each step runs in its own terminal. If one stops, the others carry on. Step 1 is
a file (`config/watch_sheet.yaml`) and step 5 runs inside the API, on request.

This file only connects the parts together. The work is done in each step.
"""

import argparse
import logging
import signal
import time
from collections.abc import Callable
from threading import Event
from types import FrameType

from sqlalchemy.exc import OperationalError

from backend.core.database import create_tables, get_session_factory
from backend.core.logging_setup import set_up_logging
from backend.core.message_queue import KafkaQueue
from backend.core.messages import DELETED_ITEMS_TOPIC, RAW_ITEMS_TOPIC
from backend.core.settings import PROJECT_FOLDER, PUBLIC_AUTHOR_CODE_SECRET, get_settings
from backend.pipelines.step1_define_needs import WatchSheet, load_watch_sheet
from backend.pipelines.step2_collect import CollectPipeline, RecordPipeline, ReplayPipeline
from backend.pipelines.step3_group import GroupPipeline
from backend.pipelines.step4_analyse import AnalysePipeline, TransformerToneModel
from backend.pipelines.step6_store import StorePipeline

logger = logging.getLogger(__name__)

RECORDING_PATH = PROJECT_FOLDER / "data" / "recording.jsonl"
SECONDS_BETWEEN_ANALYSES = 60
# Archiving takes less than a second, so today's totals can stay almost up to date.
SECONDS_BETWEEN_ARCHIVES = 60
SECONDS_BETWEEN_DATABASE_TRIES = 3
# On Windows, Ctrl+C is only noticed between two waits, so waits must be short.
SECONDS_BETWEEN_STOP_CHECKS = 1


def main() -> None:
    """Read the command and start the pipeline it names."""
    arguments = read_arguments()
    set_up_logging()
    sheet = load_watch_sheet(get_settings().watch_sheet_path)

    # These two end by themselves. Ctrl+C interrupts them as any Python program.
    if arguments.pipeline == "record":
        RecordPipeline(sheet, RECORDING_PATH).run(arguments.hours)
    elif arguments.pipeline == "replay":
        run_replay()
    else:
        run_until_control_c(arguments.pipeline, sheet)


def read_arguments() -> argparse.Namespace:
    """Describe the command line and return what the user typed."""
    parser = argparse.ArgumentParser(description="Start one pipeline of the veille.")
    parser.add_argument(
        "pipeline", choices=["collect", "group", "analyse", "store", "record", "replay"]
    )
    parser.add_argument(
        "--hours", type=float, default=24, help="for 'record': how much of the past to save"
    )
    return parser.parse_args()


def run_until_control_c(pipeline: str, sheet: WatchSheet) -> None:
    """Start one of the four steps that never end by themselves."""
    stop = stop_on_control_c()
    if pipeline == "collect":
        run_collect(sheet, stop)
    elif pipeline == "group":
        run_group(sheet, stop)
    elif pipeline == "analyse":
        run_analyse(sheet, stop)
    elif pipeline == "store":
        run_store(sheet, stop)


def stop_on_control_c() -> Event:
    """Return an event that Ctrl+C sets, so that each step can finish cleanly."""
    stop = Event()

    def ask_to_stop(_signal_number: int, _frame: FrameType | None) -> None:
        stop.set()
        # The current work can be long (thousands of posts to analyse). From now on,
        # Ctrl+C has its usual effect again: it stops the program at once.
        signal.signal(signal.SIGINT, signal.default_int_handler)

    signal.signal(signal.SIGINT, ask_to_stop)
    return stop


def prepare_database(stop: Event) -> None:
    """Create the missing tables. Wait for the database if it is still starting."""
    while not stop.is_set():
        try:
            create_tables()
            return
        except OperationalError as error:
            logger.warning(
                "The database does not answer. Is Docker running? New try in %d s. (%s)",
                SECONDS_BETWEEN_DATABASE_TRIES,
                error.orig,
            )
            stop.wait(SECONDS_BETWEEN_DATABASE_TRIES)


def run_collect(sheet: WatchSheet, stop: Event) -> None:
    """Step 2: send posts and articles to the queue."""
    queue = KafkaQueue(get_settings().kafka_servers)
    try:
        CollectPipeline(queue, sheet).run(stop)
    finally:
        queue.close()


def run_group(sheet: WatchSheet, stop: Event) -> None:
    """Step 3: read the queue, keep what matters, save it."""
    prepare_database(stop)
    settings = get_settings()
    if settings.author_code_secret == PUBLIC_AUTHOR_CODE_SECRET:
        logger.warning(
            "The author codes use the public default secret, so they protect nobody. "
            "Choose your own VEILLE_AUTHOR_CODE_SECRET in the .env file."
        )
    queue = KafkaQueue(settings.kafka_servers, [RAW_ITEMS_TOPIC, DELETED_ITEMS_TOPIC])
    try:
        GroupPipeline(queue, get_session_factory(), sheet, settings.author_code_secret).run(stop)
    finally:
        queue.close()


def run_analyse(sheet: WatchSheet, stop: Event) -> None:
    """Step 4: analyse the new items, again and again."""
    prepare_database(stop)
    pipeline = AnalysePipeline(get_session_factory(), sheet, TransformerToneModel())

    def analyse_all_waiting_items() -> None:
        """Make passes without pause until every waiting item is analysed."""
        items_are_waiting = True
        while items_are_waiting and not stop.is_set():
            items_are_waiting = pipeline.run()

    repeat(analyse_all_waiting_items, SECONDS_BETWEEN_ANALYSES, stop)


def run_store(sheet: WatchSheet, stop: Event) -> None:
    """Step 6: archive the totals and delete what is too old, again and again."""
    prepare_database(stop)
    pipeline = StorePipeline(get_session_factory(), sheet)
    repeat(pipeline.run, SECONDS_BETWEEN_ARCHIVES, stop)


def run_replay() -> None:
    """Send the recorded items to the queue, as if they were published now."""
    queue = KafkaQueue(get_settings().kafka_servers)
    try:
        ReplayPipeline(queue, RECORDING_PATH).run()
    finally:
        queue.close()


def repeat(work: Callable[[], object], pause_seconds: int, stop: Event) -> None:
    """Do the work, wait, and start again until `stop` is set."""
    while not stop.is_set():
        try:
            work()
        except Exception:
            # One bad pass (a database restart, for example) must not end the
            # veille. The full error is logged, and we try again after the pause.
            logger.exception("This pass failed. Trying again in %s seconds.", pause_seconds)
        wait_or_stop(pause_seconds, stop)


def wait_or_stop(seconds: int, stop: Event) -> None:
    """Wait for some seconds, or less if `stop` is set in the meantime."""
    end = time.monotonic() + seconds
    while not stop.is_set() and time.monotonic() < end:
        stop.wait(SECONDS_BETWEEN_STOP_CHECKS)


if __name__ == "__main__":
    main()
