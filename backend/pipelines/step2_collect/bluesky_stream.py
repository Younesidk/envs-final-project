"""Stay connected to Bluesky and hand over its posts one by one.

Pipeline: step 2, *collecter*. Used by the live collector and by the recording.

Bluesky offers a free public service called Jetstream. We open one connection (a
websocket) and the server pushes every new post through it: no account, no key.

The service also remembers recent events. If we give it a `cursor` (a moment in
the past), it first sends everything since that moment, then continues live. We
use this twice: to lose nothing after a disconnection, and to record history.
"""

import logging
from collections.abc import Iterator
from datetime import datetime, timedelta
from threading import Event
from urllib.parse import urlencode

from websockets.exceptions import WebSocketException
from websockets.sync.client import ClientConnection, connect

from backend.core.messages import DeletedItem, RawItem
from backend.pipelines.step1_define_needs import SocialSource
from backend.pipelines.step2_collect.bluesky_events import (
    POST_COLLECTION,
    UNIX_EPOCH,
    BlueskyEvent,
    read_event,
    translate_event,
)
from backend.pipelines.step2_collect.growing_pause import GrowingPause

logger = logging.getLogger(__name__)

USER_AGENT = "VeilleBot/1.0"
SECONDS_TO_CONNECT = 10
SECONDS_TO_DISCONNECT = 1
# How long we wait for a post before checking if we were asked to stop.
SECONDS_BETWEEN_STOP_CHECKS = 1

# After a disconnection we restart slightly before the last event received, as
# Bluesky recommends, because events of the same instant could be missed.
# Receiving a post twice is harmless: it has the same external_id both times.
REWIND_MICROSECONDS = 2_000_000

# Do not fill the log if Bluesky changes its format and every event is malformed.
MALFORMED_EVENTS_PER_WARNING = 1000


class BlueskyStream:
    """A connection to Bluesky that repairs itself."""

    def __init__(self, source: SocialSource, start_at: datetime | None = None) -> None:
        """Choose where to start: `start_at` in the past, or now if it is None."""
        self._source = source
        self._cursor = _count_microseconds(start_at) if start_at else None
        self._pause = GrowingPause()
        self._malformed_event_count = 0

    def read_messages(self, stop: Event) -> Iterator[RawItem | DeletedItem]:
        """Give each post and each deletion as it arrives, until `stop` is set.

        A lost connection is logged and opened again. The caller sees nothing.
        """
        while not stop.is_set():
            try:
                yield from self._read_one_connection(stop)
            except (OSError, WebSocketException) as error:
                seconds = self._pause.next_seconds()
                logger.warning(
                    "%s connection lost (%s). New try in %d s.", self._source.name, error, seconds
                )
                stop.wait(seconds)

    def _read_one_connection(self, stop: Event) -> Iterator[RawItem | DeletedItem]:
        """Connect once and read until `stop` is set or the connection breaks."""
        address = build_address(self._source.url, self._cursor)
        with connect(
            address,
            user_agent_header=USER_AGENT,
            open_timeout=SECONDS_TO_CONNECT,
            close_timeout=SECONDS_TO_DISCONNECT,
        ) as connection:
            logger.info("Connected to %s.", self._source.name)
            while not stop.is_set():
                event = self._receive_event(connection)
                if event is None:
                    continue

                message = translate_event(event, self._source.name)
                if message is not None:
                    yield message

    def _receive_event(self, connection: ClientConnection) -> BlueskyEvent | None:
        """Wait a moment for the next event. None means that none can be used."""
        try:
            json_text = connection.recv(timeout=SECONDS_BETWEEN_STOP_CHECKS)
        except TimeoutError:
            # Nothing was written during this second. This is not an error.
            return None

        event = read_event(json_text)
        if event is None:
            self._count_malformed_event()
            return None

        # The connection works. Remember where we are, in case it breaks.
        self._pause.reset()
        self._cursor = event.time_us - REWIND_MICROSECONDS
        return event

    def _count_malformed_event(self) -> None:
        """Log the first malformed event, then only one from time to time."""
        if self._malformed_event_count % MALFORMED_EVENTS_PER_WARNING == 0:
            logger.warning(
                "%s sent a malformed event, ignored (%d before it).",
                self._source.name,
                self._malformed_event_count,
            )
        self._malformed_event_count += 1


def build_address(service_url: str, cursor: int | None) -> str:
    """Return the address to connect to, asking only for posts.

    `cursor` is a moment in microseconds since 1970, or None to start now.
    """
    parameters: dict[str, str | int] = {"wantedCollections": POST_COLLECTION}
    if cursor is not None:
        parameters["cursor"] = cursor
    return f"{service_url}?{urlencode(parameters)}"


def _count_microseconds(moment: datetime) -> int:
    """Return the number of microseconds between 1970 and `moment`."""
    return (moment - UNIX_EPOCH) // timedelta(microseconds=1)
