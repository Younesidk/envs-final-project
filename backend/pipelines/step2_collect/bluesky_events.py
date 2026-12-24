"""Translate Bluesky events into the messages of our queue.

Pipeline: step 2, *collecter*. Bluesky sends one JSON text each time someone
writes, edits or deletes a post. This file only translates: the connection is in
`bluesky_stream.py`.

An event looks like this (shortened):

    {"kind": "commit", "did": "did:plc:abc", "time_us": 1766570400000000,
     "commit": {"operation": "create", "collection": "app.bsky.feed.post",
                "rkey": "3k2", "record": {"text": "Hello", "langs": ["en"]}}}

Vocabulary: the `did` is the public identifier of the author, and the `rkey` is
the identifier of the post among all the posts of this author.
"""

from datetime import UTC, datetime, timedelta

from pydantic import BaseModel, ValidationError

from backend.core.messages import DeletedItem, RawItem
from backend.pipelines.step2_collect.language_code import shorten_language_code

# The name Bluesky gives to posts. Likes and follows have other names.
POST_COLLECTION = "app.bsky.feed.post"

UNIX_EPOCH = datetime(1970, 1, 1, tzinfo=UTC)


class PostAddress(BaseModel):
    """The address of a post, for example `at://did:plc:abc/app.bsky.feed.post/3k2`."""

    uri: str


class Reply(BaseModel):
    """Says which post is being answered."""

    parent: PostAddress


class PostRecord(BaseModel):
    """What the author wrote.

    It also contains `createdAt`, which we ignore on purpose: the author's own
    device fills it in, so it can be wrong or malformed.
    """

    text: str
    langs: list[str] | None = None
    reply: Reply | None = None


class Commit(BaseModel):
    """What happened to one post."""

    operation: str
    collection: str
    rkey: str
    # Absent when the post is deleted.
    record: PostRecord | None = None


class BlueskyEvent(BaseModel):
    """One event, as sent by Bluesky. The fields we do not need are left out."""

    kind: str
    did: str
    # When Bluesky's server saw the event, in microseconds since 1970.
    time_us: int
    # Absent when the event is about an account and not about a post.
    commit: Commit | None = None


def read_event(json_text: str | bytes) -> BlueskyEvent | None:
    """Read the JSON text of an event. Return None if it is malformed."""
    try:
        return BlueskyEvent.model_validate_json(json_text)
    except ValidationError:
        return None


def translate_event(event: BlueskyEvent, source_name: str) -> RawItem | DeletedItem | None:
    """Return the message to put in the queue, or None if there is nothing to say.

    An edited post gives a `RawItem` with the same `external_id` as the original.
    """
    commit = event.commit
    if commit is None or commit.collection != POST_COLLECTION:
        return None

    external_id = f"at://{event.did}/{POST_COLLECTION}/{commit.rkey}"
    if commit.operation == "delete":
        return DeletedItem(external_id=external_id)
    if commit.record is None:
        return None

    return RawItem(
        external_id=external_id,
        source_type="informal",
        source_name=source_name,
        url=f"https://bsky.app/profile/{event.did}/post/{commit.rkey}",
        text=commit.record.text,
        language=_find_language(commit.record),
        published_at=UNIX_EPOCH + timedelta(microseconds=event.time_us),
        author_id=event.did,
        reply_to_author_id=_find_answered_author(commit.record),
    )


def _find_language(record: PostRecord) -> str | None:
    """Return the first language declared by the author, if any."""
    if not record.langs:
        return None
    return shorten_language_code(record.langs[0])


def _find_answered_author(record: PostRecord) -> str | None:
    """Return the identifier of the author being answered, if this is a reply."""
    if record.reply is None:
        return None
    # "at://did:plc:abc/app.bsky.feed.post/3k2" gives "did:plc:abc".
    return record.reply.parent.uri.removeprefix("at://").split("/")[0]
