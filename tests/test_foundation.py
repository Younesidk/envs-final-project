"""Tests of the shared base: watch sheet, dates and queue."""

from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import select

from backend.core.clock import now_utc
from backend.core.message_queue import InMemoryQueue
from backend.core.messages import DELETED_ITEMS_TOPIC, DeletedItem
from backend.models import Brief


def test_the_watch_sheet_has_formal_and_informal_sources(sheet):
    assert sheet.social_source.name == "Bluesky"
    assert len(sheet.press_feeds) > 0


def test_a_default_watch_type_that_does_not_exist_is_refused(sheet):
    content = sheet.model_dump() | {"default_watch_type": "inconnue"}
    with pytest.raises(ValueError, match="inconnue"):
        type(sheet).model_validate(content)


def test_a_name_too_long_for_the_database_is_refused(sheet):
    long_type = "veille environnementale et sociétale"
    content = sheet.model_dump()
    content["watch_types"][long_type] = ["climate"]
    with pytest.raises(ValueError, match="longer than 30 characters"):
        type(sheet).model_validate(content)


def test_a_date_comes_back_from_the_database_in_utc(sessions):
    noon_in_algiers = datetime(2026, 12, 24, 12, tzinfo=timezone(timedelta(hours=1)))
    with sessions() as session:
        session.add(
            Brief(
                title="Test",
                period_start=noon_in_algiers,
                period_end=noon_in_algiers,
                created_at=now_utc(),
                sections=[],
            )
        )
        session.commit()
    with sessions() as session:
        brief = session.scalars(select(Brief)).one()
    assert brief.period_start.hour == 11
    assert brief.period_start.utcoffset() == timedelta(0)


def test_the_queue_gives_messages_back_in_order():
    queue = InMemoryQueue()
    for name in ["first", "second", "third"]:
        queue.publish(DELETED_ITEMS_TOPIC, DeletedItem(external_id=name))
    batch = queue.read_batch(maximum=2, wait_seconds=0)
    assert ["first" in batch[0].json_text, "second" in batch[1].json_text] == [True, True]
    assert len(queue.messages) == 1
