"""Tests of step 2 for the pipelines: collecting, recording and replaying."""

import time
from datetime import UTC, datetime, timedelta
from threading import Event, Timer

import pytest

from backend.core.message_queue import InMemoryQueue
from backend.core.messages import DeletedItem, RawItem
from backend.pipelines.step2_collect import CollectPipeline, RecordPipeline, ReplayPipeline
from backend.pipelines.step2_collect.growing_pause import GrowingPause
from backend.pipelines.step2_collect.record_pipeline import write_recording
from backend.pipelines.step2_collect.replay_pipeline import read_recording

MORNING = datetime(2026, 12, 1, 9, tzinfo=UTC)


def make_post(text="I like Claude", identifier="1", published_at=MORNING, **others) -> RawItem:
    return RawItem(
        external_id=identifier,
        source_type="informal",
        source_name="Bluesky",
        url=f"https://bsky.app/{identifier}",
        text=text,
        published_at=published_at,
        **others,
    )


# ── Collecting ───────────────────────────────────────────────────────────────


def test_a_source_that_crashes_does_not_stop_the_other_one(sheet, monkeypatch):
    pipeline = CollectPipeline(InMemoryQueue(), sheet)
    press_turns = []

    def crash(stop):
        raise RuntimeError("unexpected problem")

    def collect_press(stop):
        while not stop.wait(0.05):
            press_turns.append("still working")

    monkeypatch.setattr(pipeline._bluesky_collector, "run", crash)
    monkeypatch.setattr(pipeline._press_collector, "run", collect_press)

    stop = Event()
    Timer(0.5, stop.set).start()
    started_at = time.monotonic()
    pipeline.run(stop)

    assert len(press_turns) > 1
    assert time.monotonic() - started_at < 3


def test_pauses_grow_up_to_a_limit_and_start_again_after_a_success():
    pause = GrowingPause(first_seconds=1, maximum_seconds=5)
    assert [pause.next_seconds() for _ in range(5)] == [1, 2, 4, 5, 5]
    pause.reset()
    assert pause.next_seconds() == 1


# ── Recording ────────────────────────────────────────────────────────────────


@pytest.fixture
def recorder(sheet, tmp_path) -> RecordPipeline:
    return RecordPipeline(sheet, tmp_path / "recording.jsonl")


@pytest.mark.parametrize(
    "text",
    ["I like CLAUDE", "ChatGPT is slow", "le mistral souffle", "GPT 4 est lent", "#GPT5", "Gémini"],
)
def test_a_post_with_any_brand_word_is_recorded(recorder, text):
    kept_posts = {}
    recorder.update_kept_posts(kept_posts, make_post(text))
    assert list(kept_posts) == ["1"]


def test_an_off_topic_post_is_not_recorded(recorder):
    kept_posts = {}
    recorder.update_kept_posts(kept_posts, make_post("What a nice sunset"))
    assert kept_posts == {}


def test_a_post_deleted_by_its_author_is_removed_from_the_recording(recorder):
    kept_posts = {}
    recorder.update_kept_posts(kept_posts, make_post())
    recorder.update_kept_posts(kept_posts, DeletedItem(external_id="1"))
    assert kept_posts == {}


def test_a_post_edited_to_be_off_topic_is_removed_from_the_recording(recorder):
    kept_posts = {}
    recorder.update_kept_posts(kept_posts, make_post())
    recorder.update_kept_posts(kept_posts, make_post("I changed my mind"))
    assert kept_posts == {}


def test_authors_are_replaced_by_codes_in_the_file(tmp_path):
    path = tmp_path / "recording.jsonl"
    question = make_post(identifier="1", author_id="did:plc:alice")
    answer = make_post(identifier="2", author_id="did:plc:bob", reply_to_author_id="did:plc:alice")
    write_recording([question, answer], path)

    assert "did:plc" not in path.read_text(encoding="utf-8")
    recorded_question, recorded_answer = read_recording(path)
    # The same person has the same code everywhere: the conversation is still visible.
    assert recorded_answer.reply_to_author_id == recorded_question.author_id
    assert recorded_answer.author_id != recorded_question.author_id


def test_two_recordings_give_different_codes_to_the_same_author(tmp_path):
    codes = set()
    for name in ["first.jsonl", "second.jsonl"]:
        write_recording([make_post(author_id="did:plc:alice")], tmp_path / name)
        codes.add(read_recording(tmp_path / name)[0].author_id)
    assert len(codes) == 2


# ── Replaying ────────────────────────────────────────────────────────────────


def test_a_replay_moves_all_dates_by_the_same_duration(tmp_path):
    path = tmp_path / "recording.jsonl"
    newest = make_post(identifier="newest", published_at=MORNING + timedelta(hours=2))
    oldest = make_post(identifier="oldest", published_at=MORNING)
    write_recording([newest, oldest], path)

    queue = InMemoryQueue()
    ReplayPipeline(queue, path).run()

    messages = queue.read_batch(maximum=10, wait_seconds=0)
    items = [RawItem.model_validate_json(message.json_text) for message in messages]
    assert [item.external_id for item in items] == ["oldest", "newest"]
    assert items[1].published_at - items[0].published_at == timedelta(hours=2)
    assert datetime.now(UTC) - items[1].published_at < timedelta(seconds=10)


def test_a_missing_recording_says_which_command_creates_it(tmp_path):
    with pytest.raises(FileNotFoundError, match="backend.run_pipeline record"):
        ReplayPipeline(InMemoryQueue(), tmp_path / "nothing.jsonl").run()


def test_an_empty_recording_is_refused(tmp_path):
    path = tmp_path / "empty.jsonl"
    path.touch()
    with pytest.raises(ValueError, match="est vide"):
        ReplayPipeline(InMemoryQueue(), path).run()
