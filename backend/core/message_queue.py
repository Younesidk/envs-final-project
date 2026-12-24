"""The waiting line between collection (step 2) and grouping (step 3).

Why a queue? Posts arrive at their own rhythm, about 44 per second. If step 3 is
slow or restarts, the messages wait here instead of being lost.

There are two versions with the same methods:
- `KafkaQueue`, used by the real application;
- `InMemoryQueue`, used by the tests, which needs no Docker.
"""

import logging
from collections import deque
from dataclasses import dataclass
from typing import Protocol

from confluent_kafka import Consumer, KafkaError, KafkaException, Message, Producer
from pydantic import BaseModel

logger = logging.getLogger(__name__)

SECONDS_TO_SEND_THE_LAST_MESSAGES = 10
# When Kafka is down, thousands of messages are lost: do not write a line for each.
LOST_MESSAGES_PER_ERROR_LINE = 1000


@dataclass(frozen=True)
class QueuedMessage:
    """A message read from the queue: the topic it came from and its JSON text."""

    topic: str
    json_text: str


class MessageQueue(Protocol):
    """What every queue can do."""

    def publish(self, topic: str, message: BaseModel) -> None:
        """Add a message at the end of a topic."""
        ...

    def read_batch(self, maximum: int, wait_seconds: float) -> list[QueuedMessage]:
        """Return up to `maximum` waiting messages, or an empty list if none came."""
        ...

    def mark_batch_as_done(self) -> None:
        """Confirm that everything read so far is safely stored."""
        ...

    def close(self) -> None:
        """Send what is still waiting, then disconnect."""
        ...


class KafkaQueue:
    """The real queue, backed by Apache Kafka."""

    def __init__(self, servers: str, topics_to_read: list[str] | None = None) -> None:
        """Connect to Kafka. Give `topics_to_read` only if you want to read."""
        self._producer = Producer({"bootstrap.servers": servers})
        self._lost_message_count = 0
        self._consumer = self._create_consumer(servers, topics_to_read) if topics_to_read else None

    def publish(self, topic: str, message: BaseModel) -> None:
        """Add a message at the end of a topic.

        The message leaves a moment later, in the background. If Kafka stays
        unreachable for 5 minutes, the message is lost, and the log says so.
        """
        content = message.model_dump_json().encode("utf-8")
        try:
            self._producer.produce(topic, content, on_delivery=self._report_lost_message)
        except BufferError:
            # Our local buffer is full: wait until Kafka absorbs it, then retry.
            self._producer.flush()
            self._producer.produce(topic, content, on_delivery=self._report_lost_message)
        # Lets Kafka's library call `_report_lost_message` for the messages already sent.
        self._producer.poll(0)

    def read_batch(self, maximum: int, wait_seconds: float) -> list[QueuedMessage]:
        """Return up to `maximum` waiting messages, or an empty list if none came."""
        if self._consumer is None:
            raise RuntimeError("This queue was opened for writing only.")

        batch = []
        for message in self._consumer.consume(maximum, timeout=wait_seconds):
            error = message.error()
            if error is None:
                batch.append(QueuedMessage(message.topic(), self._read_text(message)))
            elif error.fatal():
                raise KafkaException(error)
            else:
                # For example, Kafka is restarting. The library reconnects by
                # itself, and an error contains no message, so nothing is lost.
                logger.warning("Kafka reported a temporary problem: %s", error)
        return batch

    def mark_batch_as_done(self) -> None:
        """Confirm that everything read so far is safely stored."""
        if self._consumer is None:
            return
        try:
            self._consumer.commit(asynchronous=False)
        except KafkaException as error:
            # Kafka is restarting, or it gave up on us because the database was down
            # for more than 5 minutes. It will give these messages again, which is
            # harmless: step 3 recognises the items that are already stored.
            logger.warning("Kafka did not record our progress: %s", error)

    def close(self) -> None:
        """Send what is still waiting, then disconnect."""
        unsent_count = self._producer.flush(SECONDS_TO_SEND_THE_LAST_MESSAGES)
        if unsent_count > 0:
            logger.error("Kafka did not answer: the last %d messages are lost.", unsent_count)
        if self._consumer is not None:
            self._consumer.close()

    def _report_lost_message(self, error: KafkaError | None, _message: Message) -> None:
        """Log a message that never arrived. Kafka's library calls this for each message."""
        if error is None:
            return
        if self._lost_message_count % LOST_MESSAGES_PER_ERROR_LINE == 0:
            logger.error(
                "A message could not be sent to Kafka and is lost, after %d others: %s",
                self._lost_message_count,
                error,
            )
        self._lost_message_count += 1

    @staticmethod
    def _read_text(message: Message) -> str:
        """Return the text of a message. A damaged one must not stop the reading."""
        # Step 3 recognises an empty or damaged text, logs it and skips it.
        return (message.value() or b"").decode("utf-8", errors="replace")

    @staticmethod
    def _create_consumer(servers: str, topics: list[str]) -> Consumer:
        consumer = Consumer(
            {
                "bootstrap.servers": servers,
                # Kafka remembers how far this group has read.
                "group.id": "veille-step3-group",
                "auto.offset.reset": "earliest",
                # We confirm by hand, only after saving to the database. If the
                # program crashes in between, the messages are read again.
                "enable.auto.commit": False,
                # Without this, reading fails when no message was ever published.
                "allow.auto.create.topics": True,
            }
        )
        consumer.subscribe(topics)
        return consumer


class InMemoryQueue:
    """A simple queue kept in memory, for the tests."""

    def __init__(self) -> None:
        """Start empty."""
        self.messages: deque[QueuedMessage] = deque()

    def publish(self, topic: str, message: BaseModel) -> None:
        """Add a message at the end of the queue."""
        self.messages.append(QueuedMessage(topic, message.model_dump_json()))

    def read_batch(self, maximum: int, wait_seconds: float) -> list[QueuedMessage]:
        """Return up to `maximum` messages at once. It never waits."""
        size = min(maximum, len(self.messages))
        return [self.messages.popleft() for _ in range(size)]

    def mark_batch_as_done(self) -> None:
        """Do nothing: messages are removed as soon as they are read."""

    def close(self) -> None:
        """Do nothing: there is no connection to close."""
