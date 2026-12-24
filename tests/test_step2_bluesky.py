"""Tests of step 2 for Bluesky: reading events, and surviving a disconnection.

No internet is used. The connection test runs its own small server on this computer.
"""

import json
from datetime import UTC, datetime
from threading import Event, Thread

from websockets.sync.server import ServerConnection, serve

from backend.core.messages import DeletedItem, RawItem
from backend.pipelines.step2_collect.bluesky_events import read_event, translate_event
from backend.pipelines.step2_collect.bluesky_stream import REWIND_MICROSECONDS, BlueskyStream

NOON = datetime(2026, 12, 24, 12, tzinfo=UTC)
NOON_IN_MICROSECONDS = int(NOON.timestamp()) * 1_000_000


def write_event(operation="create", rkey="3k2", record=None, time_us=NOON_IN_MICROSECONDS) -> str:
    """Write an event the way Bluesky does."""
    commit = {"operation": operation, "collection": "app.bsky.feed.post", "rkey": rkey}
    if record is not None:
        commit["record"] = record
    return json.dumps(
        {"kind": "commit", "did": "did:plc:alice", "time_us": time_us, "commit": commit}
    )


def translate(json_text: str) -> RawItem | DeletedItem | None:
    return translate_event(read_event(json_text), "Bluesky")


def test_a_new_post_becomes_a_raw_item():
    item = translate(write_event(record={"text": "Bonjour Claude", "langs": ["fr-FR", "en"]}))
    assert item == RawItem(
        external_id="at://did:plc:alice/app.bsky.feed.post/3k2",
        source_type="informal",
        source_name="Bluesky",
        url="https://bsky.app/profile/did:plc:alice/post/3k2",
        text="Bonjour Claude",
        language="fr",
        published_at=NOON,
        author_id="did:plc:alice",
    )


def test_the_date_written_by_the_author_is_ignored():
    item = translate(write_event(record={"text": "Hello", "createdAt": "not a date"}))
    assert item.published_at == NOON


def test_an_edited_post_keeps_its_identifier():
    original = translate(write_event(record={"text": "Helo"}))
    edited = translate(write_event("update", record={"text": "Hello"}))
    assert edited.external_id == original.external_id
    assert edited.text == "Hello"


def test_a_reply_says_who_is_answered():
    parent = {"uri": "at://did:plc:bob/app.bsky.feed.post/9z9"}
    item = translate(write_event(record={"text": "Yes", "reply": {"parent": parent}}))
    assert item.reply_to_author_id == "did:plc:bob"


def test_a_deleted_post_becomes_a_deleted_item():
    message = translate(write_event("delete"))
    assert message == DeletedItem(external_id="at://did:plc:alice/app.bsky.feed.post/3k2")


def test_a_post_without_language_is_accepted():
    assert translate(write_event(record={"text": "Hello"})).language is None


def test_a_three_letter_language_is_not_mistaken_for_another_one():
    item = translate(write_event(record={"text": "Kumusta", "langs": ["fil"]}))
    assert item.language is None


def test_a_malformed_event_is_ignored():
    assert read_event("{ this is not JSON") is None
    assert read_event('{"kind": "commit"}') is None
    assert read_event(write_event(record={"text": 42})) is None


def test_an_event_about_an_account_gives_no_message():
    account_event = {"kind": "account", "did": "did:plc:alice", "time_us": 1}
    assert translate(json.dumps(account_event)) is None


def test_after_a_disconnection_the_stream_resumes_where_it_stopped(sheet):
    visited_addresses = []

    def send_one_post_then_disconnect(connection: ServerConnection) -> None:
        visited_addresses.append(connection.request.path)
        post_number = len(visited_addresses)
        connection.send(write_event(rkey=str(post_number), record={"text": "Hello"}))

    with serve(send_one_post_then_disconnect, "127.0.0.1", 0) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        port = server.socket.getsockname()[1]
        source = sheet.social_source.model_copy(update={"url": f"ws://127.0.0.1:{port}/subscribe"})

        stop = Event()
        received_posts = []
        for post in BlueskyStream(source).read_messages(stop):
            received_posts.append(post)
            if len(received_posts) == 2:
                stop.set()
        server.shutdown()

    assert [post.external_id[-1] for post in received_posts] == ["1", "2"]
    assert "cursor" not in visited_addresses[0]
    assert f"cursor={NOON_IN_MICROSECONDS - REWIND_MICROSECONDS}" in visited_addresses[1]
