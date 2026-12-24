"""Tests of the real Kafka queue: a problem with Kafka is announced, never hidden.

Kafka itself is replaced by small fakes, so these tests need no Docker.
"""

import pytest
from confluent_kafka import KafkaError, KafkaException

from backend.core import message_queue
from backend.core.message_queue import KafkaQueue
from backend.core.messages import RAW_ITEMS_TOPIC, DeletedItem

KAFKA_IS_DOWN = KafkaError(KafkaError._MSG_TIMED_OUT)


class UnreachableProducer:
    """Accepts the messages, then reports that none of them arrived."""

    def __init__(self, _settings):
        self.unsent_count = 0

    def produce(self, _topic, _content, on_delivery):
        self.unsent_count += 1
        on_delivery(KAFKA_IS_DOWN, None)

    def poll(self, _seconds):
        return 0

    def flush(self, _seconds):
        return self.unsent_count


class ForgetfulConsumer:
    """Refuses to record how far we have read."""

    def __init__(self, _settings):
        pass

    def subscribe(self, _topics):
        pass

    def commit(self, asynchronous):
        raise KafkaException(KafkaError(KafkaError.UNKNOWN_MEMBER_ID))


@pytest.fixture
def queue(monkeypatch):
    monkeypatch.setattr(message_queue, "Producer", UnreachableProducer)
    monkeypatch.setattr(message_queue, "Consumer", ForgetfulConsumer)
    return KafkaQueue("nowhere:9092", [RAW_ITEMS_TOPIC])


def test_lost_messages_are_logged_without_filling_the_log(queue, caplog):
    for number in range(50):
        queue.publish(RAW_ITEMS_TOPIC, DeletedItem(external_id=str(number)))
    assert len(caplog.records) == 1
    assert "could not be sent to Kafka" in caplog.text


def test_messages_that_cannot_leave_before_closing_are_logged(queue, caplog):
    queue.publish(RAW_ITEMS_TOPIC, DeletedItem(external_id="1"))
    queue._consumer = None
    queue.close()
    assert "the last 1 messages are lost" in caplog.text


def test_a_refused_confirmation_does_not_stop_the_program(queue, caplog):
    queue.mark_batch_as_done()
    assert "did not record our progress" in caplog.text
