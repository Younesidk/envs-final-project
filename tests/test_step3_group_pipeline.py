"""Tests of step 3: from the queue to the database."""

import logging
from datetime import timedelta
from threading import Event

import pytest
from pydantic import BaseModel
from sqlalchemy import event, func, select
from sqlalchemy.exc import OperationalError

from backend.core.clock import now_utc
from backend.core.message_queue import InMemoryQueue, QueuedMessage
from backend.core.messages import DELETED_ITEMS_TOPIC, RAW_ITEMS_TOPIC, DeletedItem, RawItem
from backend.models import Item, ItemBrand
from backend.pipelines.step3_group import GroupPipeline, group_pipeline
from backend.pipelines.step3_group.deletions import RecentDeletions


class ObservedQueue(InMemoryQueue):
    """A queue that counts how many times a batch was confirmed."""

    def __init__(self) -> None:
        super().__init__()
        self.confirmed_batches = 0

    def mark_batch_as_done(self) -> None:
        self.confirmed_batches += 1


class UnreliableDatabase:
    """Opens sessions like a real factory, but fails the first few times."""

    def __init__(self, sessions, failures: int) -> None:
        self._sessions = sessions
        self.remaining_failures = failures

    def begin(self):
        if self.remaining_failures > 0:
            self.remaining_failures -= 1
            raise OperationalError("connect", None, Exception("the database is down"))
        return self._sessions.begin()


@pytest.fixture
def queue():
    return ObservedQueue()


@pytest.fixture
def pipeline(queue, sessions, sheet):
    return GroupPipeline(queue, sessions, sheet, "secret")


def publish_post(queue, name, **changes):
    """Put an on-topic post in the queue. `changes` replaces some of its fields."""
    fields = {
        "external_id": name,
        "source_type": "informal",
        "source_name": "Bluesky",
        "url": f"https://example.com/{name}",
        "text": f"ChatGPT gave me a surprising answer: {name}",
        "published_at": now_utc() - timedelta(minutes=5),
    }
    queue.publish(RAW_ITEMS_TOPIC, RawItem(**fields | changes))


def publish_deletion(queue, name):
    queue.publish(DELETED_ITEMS_TOPIC, DeletedItem(external_id=name))


def read_names(sessions):
    with sessions() as session:
        return list(session.scalars(select(Item.external_id).order_by(Item.id)))


def read_only_item(sessions):
    with sessions() as session:
        return session.scalars(select(Item)).one()


# ── Filing ───────────────────────────────────────────────────────────────────


def test_an_item_is_stored_with_everything_we_know(queue, pipeline, sessions):
    publish_post(
        queue,
        "a",
        text="OpenAI and Anthropic publish a new model",
        language="en",
        author_id="did:plc:alice",
        reply_to_author_id="did:plc:bob",
    )
    publish_post(queue, "b", author_id="did:plc:bob")

    assert pipeline.process_waiting_messages() == 2

    with sessions() as session:
        first, second = session.scalars(select(Item).order_by(Item.id)).all()
    assert {brand.brand for brand in first.brands} == {"ChatGPT", "Claude"}
    assert first.watch_type == "technologique"
    assert first.language == "en"
    assert first.tone is None
    # The reply graph works only if both columns use the same code for Bob.
    assert first.reply_to_author_code == second.author_code
    assert "did" not in first.author_code


def test_off_topic_and_noisy_posts_are_dropped(queue, pipeline, sessions):
    publish_post(queue, "off topic", text="What a beautiful sunset over the sea tonight")
    publish_post(queue, "too short", text="ChatGPT lol")
    publish_post(queue, "hashtags", text="ChatGPT is here #a #b #c #d #e #f #g")
    assert pipeline.process_waiting_messages() == 3
    assert read_names(sessions) == []


def test_a_date_in_the_future_is_limited_to_now(queue, pipeline, sessions):
    publish_post(queue, "a", published_at=now_utc() + timedelta(days=300))
    pipeline.process_waiting_messages()
    item = read_only_item(sessions)
    assert item.published_at == item.collected_at
    assert item.published_at <= now_utc()


def test_an_item_that_step_6_would_delete_at_once_is_not_stored(queue, pipeline, sessions, sheet):
    limit = timedelta(days=sheet.storage.keep_items_days)
    publish_post(queue, "too old", published_at=now_utc() - limit - timedelta(hours=1))
    publish_post(queue, "old", published_at=now_utc() - limit + timedelta(hours=1))
    pipeline.process_waiting_messages()
    assert read_names(sessions) == ["old"]


# ── Copies ───────────────────────────────────────────────────────────────────


def test_an_item_received_twice_is_stored_once(queue, pipeline, sessions):
    publish_post(queue, "a")
    publish_post(queue, "a", text="ChatGPT: a second version of the same post")
    pipeline.process_waiting_messages()
    publish_post(queue, "a", text="ChatGPT: a third version of the same post")
    pipeline.process_waiting_messages()
    assert read_names(sessions) == ["a"]


def test_a_copied_text_is_stored_once(queue, pipeline, sessions):
    publish_post(queue, "a", text="ChatGPT is the best tool ever")
    publish_post(queue, "same batch", text="CHATGPT is the  best tool ever")
    pipeline.process_waiting_messages()
    publish_post(queue, "next batch", text="chatgpt is the best tool ever")
    pipeline.process_waiting_messages()
    assert read_names(sessions) == ["a"]


# ── Deletions ────────────────────────────────────────────────────────────────


def test_a_deleted_post_is_removed(queue, pipeline, sessions):
    publish_post(queue, "a")
    publish_post(queue, "b")
    pipeline.process_waiting_messages()
    publish_deletion(queue, "a")
    publish_deletion(queue, "never seen")
    pipeline.process_waiting_messages()

    assert read_names(sessions) == ["b"]
    with sessions() as session:
        assert session.scalar(select(func.count()).select_from(ItemBrand)) == 1


def test_a_post_created_and_deleted_in_the_same_batch_is_not_stored(queue, pipeline, sessions):
    publish_post(queue, "a")
    publish_deletion(queue, "a")
    pipeline.process_waiting_messages()
    assert read_names(sessions) == []


def test_a_deletion_read_before_its_post_still_counts(queue, pipeline, sessions):
    publish_deletion(queue, "same batch")
    publish_post(queue, "same batch")
    publish_deletion(queue, "next batch")
    pipeline.process_waiting_messages()
    publish_post(queue, "next batch")
    pipeline.process_waiting_messages()
    assert read_names(sessions) == []


def test_a_post_published_again_after_a_deletion_is_not_a_copy(queue, pipeline, sessions):
    publish_post(queue, "first", text="ChatGPT is the best tool ever")
    pipeline.process_waiting_messages()
    publish_deletion(queue, "first")
    publish_post(queue, "second", text="ChatGPT is the best tool ever")
    pipeline.process_waiting_messages()
    assert read_names(sessions) == ["second"]


def test_the_memory_of_deletions_forgets_the_oldest_ones():
    deletions = RecentDeletions(maximum=2)
    deletions.remember(["a", "b", "c"])
    assert "a" not in deletions
    assert "b" in deletions
    assert "c" in deletions


# ── Malformed messages ───────────────────────────────────────────────────────


def test_a_malformed_message_does_not_block_the_others(queue, pipeline, sessions):
    queue.messages.append(QueuedMessage(RAW_ITEMS_TOPIC, "this is not JSON"))
    queue.messages.append(QueuedMessage(RAW_ITEMS_TOPIC, '{"external_id": "incomplete"}'))
    queue.messages.append(QueuedMessage(DELETED_ITEMS_TOPIC, "{}"))
    queue.messages.append(QueuedMessage("unknown topic", "{}"))
    publish_post(queue, "good")
    assert pipeline.process_waiting_messages() == 5
    assert read_names(sessions) == ["good"]
    assert queue.confirmed_batches == 1


@pytest.mark.parametrize(
    "changes",
    [
        {"text": "ChatGPT sent a null character \x00 to me"},
        {"url": "https://example.com/" + "x" * 1000},
        {"external_id": "x" * 1001},
        {"source_name": "x" * 101},
        {"language": "a-very-long-language"},
        {"published_at": now_utc().replace(tzinfo=None)},
    ],
)
def test_a_message_that_the_database_would_refuse_is_skipped(queue, pipeline, sessions, changes):
    publish_post(queue, "bad", **changes)
    publish_post(queue, "good")
    pipeline.process_waiting_messages()
    assert read_names(sessions) == ["good"]


def test_the_log_never_contains_the_post_or_its_author(queue, pipeline, caplog):
    class IncompletePost(BaseModel):
        text: str = "my private text"
        author_id: str = "did:plc:alice"
        source_type: str = "my private type"

    caplog.set_level(logging.DEBUG)
    queue.publish(RAW_ITEMS_TOPIC, IncompletePost())
    publish_post(queue, "at://did:plc:alice/1", text="ChatGPT my private text")
    pipeline.process_waiting_messages()
    assert "Malformed message skipped" in caplog.text
    assert "private" not in caplog.text
    assert "alice" not in caplog.text


# ── Failures and stop ────────────────────────────────────────────────────────


def test_an_empty_queue_confirms_nothing(queue, pipeline):
    assert pipeline.process_waiting_messages() == 0
    assert queue.confirmed_batches == 0


def test_a_batch_is_kept_and_not_confirmed_when_the_database_fails(queue, sessions, sheet):
    pipeline = GroupPipeline(queue, UnreliableDatabase(sessions, failures=1), sheet, "secret")
    publish_post(queue, "a")
    with pytest.raises(OperationalError):
        pipeline.process_waiting_messages()
    assert queue.confirmed_batches == 0

    # Arrived in the meantime: it must wait for the first batch to be stored.
    publish_post(queue, "b")
    assert pipeline.process_waiting_messages() == 1
    assert read_names(sessions) == ["a"]
    assert queue.confirmed_batches == 1

    pipeline.process_waiting_messages()
    assert read_names(sessions) == ["a", "b"]


def test_a_failure_in_the_middle_of_a_batch_cancels_all_of_it(queue, pipeline, sessions):
    publish_post(queue, "old")
    pipeline.process_waiting_messages()

    def fail_on_insert(_connection, _cursor, statement, *_others):
        if statement.startswith("INSERT INTO item_brands"):
            raise OperationalError("insert", None, Exception("the database is down"))

    engine = sessions.kw["bind"]
    event.listen(engine, "before_cursor_execute", fail_on_insert)
    publish_deletion(queue, "old")
    publish_post(queue, "new")
    with pytest.raises(OperationalError):
        pipeline.process_waiting_messages()
    # Neither the deletion nor the new item was applied.
    assert read_names(sessions) == ["old"]

    event.remove(engine, "before_cursor_execute", fail_on_insert)
    pipeline.process_waiting_messages()
    assert read_names(sessions) == ["new"]


def test_messages_given_again_by_the_queue_are_harmless(queue, pipeline, sessions):
    publish_post(queue, "a")
    same_message = queue.messages[0]
    pipeline.process_waiting_messages()
    queue.messages.append(same_message)
    pipeline.process_waiting_messages()
    assert read_names(sessions) == ["a"]


def test_run_retries_until_the_batch_is_stored(queue, sessions, sheet, monkeypatch):
    monkeypatch.setattr(group_pipeline, "SECONDS_BEFORE_RETRY", 0)
    stop = Event()

    # Ask to stop as soon as the batch is confirmed, otherwise `run` never ends.
    monkeypatch.setattr(queue, "mark_batch_as_done", stop.set)
    publish_post(queue, "a")
    database = UnreliableDatabase(sessions, failures=3)
    GroupPipeline(queue, database, sheet, "secret").run(stop)

    assert database.remaining_failures == 0
    assert read_names(sessions) == ["a"]


def test_run_stops_even_if_the_database_never_comes_back(queue, sessions, sheet, monkeypatch):
    stop = Event()
    database = UnreliableDatabase(sessions, failures=1000)
    pipeline = GroupPipeline(queue, database, sheet, "secret")
    # Somebody asks to stop during the pause between two tries.
    monkeypatch.setattr(stop, "wait", lambda _seconds: stop.set())
    publish_post(queue, "a")
    pipeline.run(stop)
    assert queue.confirmed_batches == 0


def test_run_does_nothing_when_it_is_already_stopped(queue, pipeline):
    stop = Event()
    stop.set()
    publish_post(queue, "a")
    pipeline.run(stop)
    assert len(queue.messages) == 1
