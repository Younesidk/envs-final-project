"""Tests of step 6: the daily archive and the expiration of the items."""

from datetime import date, datetime, timedelta

import pytest
from sqlalchemy import delete, func, select

from backend.core.clock import now_utc
from backend.models import DailyIndicator, Item, ItemBrand
from backend.pipelines.step6_store import StorePipeline, store_pipeline
from backend.pipelines.step6_store.store_pipeline import find_first_kept_day
from backend.pipelines.step6_store.utc_days import start_of_day

KEEP_ITEMS_DAYS = 30
NOON = timedelta(hours=12)


@pytest.fixture
def pipeline(sessions, sheet):
    sheet.storage.keep_items_days = KEEP_ITEMS_DAYS
    return StorePipeline(sessions, sheet)


def day_before(days: int) -> date:
    """Return the day (UTC) that was `days` days ago."""
    return now_utc().date() - timedelta(days=days)


def noon_before(days: int) -> datetime:
    return start_of_day(day_before(days)) + NOON


def add_item(sessions, name, published_at, tone=None, source_type="informal", brands=("Claude",)):
    with sessions.begin() as session:
        session.add(
            Item(
                external_id=name,
                source_type=source_type,
                source_name="Test",
                url="https://example.com",
                text=name,
                published_at=published_at,
                collected_at=now_utc(),
                watch_type="sociétale",
                text_fingerprint=name,
                tone=tone,
                brands=[ItemBrand(brand=brand) for brand in brands],
            )
        )


def add_archive(sessions, day, mention_count):
    with sessions.begin() as session:
        session.add(
            DailyIndicator(
                day=day,
                brand="Claude",
                source_type="informal",
                mention_count=mention_count,
                positive_count=0,
                neutral_count=0,
                negative_count=0,
            )
        )


def delete_item(sessions, name):
    with sessions.begin() as session:
        session.execute(delete(Item).where(Item.external_id == name))


def count_mentions(sessions, day):
    """Return the archived mentions of a day, or None if it has no archive."""
    with sessions() as session:
        return session.scalar(
            select(func.sum(DailyIndicator.mention_count)).where(DailyIndicator.day == day)
        )


def read_names(sessions):
    with sessions() as session:
        return set(session.scalars(select(Item.external_id)))


# ── Archive ──────────────────────────────────────────────────────────────────


def test_totals_are_separated_by_day_brand_and_source_type(sessions, pipeline):
    add_item(sessions, "a", noon_before(1), "positive", brands=("Claude", "Grok"))
    add_item(sessions, "b", noon_before(1), "negative")
    add_item(sessions, "c", noon_before(1), "neutral", source_type="formal")
    add_item(sessions, "d", noon_before(2), "neutral")
    pipeline.run()

    with sessions() as session:
        rows = session.scalars(select(DailyIndicator)).all()
    totals = {
        (row.day, row.brand, row.source_type): (
            row.mention_count,
            row.positive_count,
            row.neutral_count,
            row.negative_count,
        )
        for row in rows
    }
    assert totals == {
        (day_before(1), "Claude", "informal"): (2, 1, 0, 1),
        (day_before(1), "Grok", "informal"): (1, 1, 0, 0),
        (day_before(1), "Claude", "formal"): (1, 0, 1, 0),
        (day_before(2), "Claude", "informal"): (1, 0, 1, 0),
    }


def test_an_item_not_analysed_yet_is_a_mention_without_tone(sessions, pipeline):
    add_item(sessions, "a", noon_before(1), tone=None)
    pipeline.run()
    with sessions() as session:
        row = session.scalars(select(DailyIndicator)).one()
    assert row.mention_count == 1
    assert row.positive_count + row.neutral_count + row.negative_count == 0


def test_a_day_begins_at_midnight_utc(sessions, pipeline):
    midnight = start_of_day(day_before(1))
    add_item(sessions, "last moment", midnight - timedelta(microseconds=1))
    add_item(sessions, "first moment", midnight)
    pipeline.run()
    assert count_mentions(sessions, day_before(2)) == 1
    assert count_mentions(sessions, day_before(1)) == 1


def test_a_day_is_recomputed_when_items_arrive_or_leave(sessions, pipeline):
    add_item(sessions, "a", noon_before(3))
    add_item(sessions, "b", noon_before(3))
    pipeline.run()
    pipeline.run()
    assert count_mentions(sessions, day_before(3)) == 2

    add_item(sessions, "c", noon_before(3))
    pipeline.run()
    assert count_mentions(sessions, day_before(3)) == 3

    # Two authors delete their post.
    delete_item(sessions, "a")
    delete_item(sessions, "b")
    pipeline.run()
    assert count_mentions(sessions, day_before(3)) == 1


def test_a_brand_without_items_any_more_leaves_the_archive_of_the_day(sessions, pipeline):
    add_item(sessions, "a", noon_before(3))
    add_item(sessions, "b", noon_before(3), brands=("Grok",))
    pipeline.run()
    delete_item(sessions, "b")
    pipeline.run()
    with sessions() as session:
        assert session.scalars(select(DailyIndicator.brand)).all() == ["Claude"]


def test_an_empty_database_is_not_a_problem(sessions, pipeline):
    pipeline.run()
    assert read_names(sessions) == set()


# ── Expiration ───────────────────────────────────────────────────────────────


def test_old_items_leave_but_their_totals_stay(sessions, pipeline):
    add_item(sessions, "old", noon_before(31), "positive")
    add_item(sessions, "very old", noon_before(400), "positive")
    add_item(sessions, "recent", noon_before(29))
    pipeline.run()
    pipeline.run()

    assert read_names(sessions) == {"recent"}
    assert count_mentions(sessions, day_before(31)) == 1
    assert count_mentions(sessions, day_before(400)) == 1
    with sessions() as session:
        assert session.scalar(select(func.count()).select_from(ItemBrand)) == 1


def test_a_day_expires_entirely_or_not_at_all(sessions, pipeline):
    first_kept_midnight = start_of_day(day_before(KEEP_ITEMS_DAYS))
    add_item(sessions, "just too old", first_kept_midnight - timedelta(microseconds=1))
    add_item(sessions, "first kept", first_kept_midnight)
    add_item(sessions, "same day", first_kept_midnight + timedelta(hours=23))
    pipeline.run()
    assert read_names(sessions) == {"first kept", "same day"}


def test_the_archive_of_a_day_survives_every_hour_of_its_expiration(
    sessions, pipeline, monkeypatch
):
    midnight = start_of_day(day_before(KEEP_ITEMS_DAYS))
    for hour in range(24):
        add_item(sessions, f"hour {hour}", midnight + timedelta(hours=hour))

    # Run the pipeline every hour of the two following days.
    start = now_utc()
    for hours_later in range(48):
        present = start + timedelta(hours=hours_later)
        monkeypatch.setattr(store_pipeline, "now_utc", lambda present=present: present)
        pipeline.run()
        assert count_mentions(sessions, midnight.date()) == 24
    assert read_names(sessions) == set()


def test_a_late_item_does_not_replace_the_total_of_an_expired_day(sessions, pipeline):
    add_archive(sessions, day_before(40), mention_count=100)
    add_item(sessions, "late", noon_before(40))
    pipeline.run()
    assert count_mentions(sessions, day_before(40)) == 100
    assert read_names(sessions) == set()


def test_a_day_is_completed_before_it_expires_when_the_app_was_off(sessions, pipeline):
    # The application stopped in the middle of that day: only 1 of 3 was archived.
    add_archive(sessions, day_before(35), mention_count=1)
    for name in ["a", "b", "c"]:
        add_item(sessions, name, noon_before(35), "negative")
    pipeline.run()
    assert count_mentions(sessions, day_before(35)) == 3


def test_raising_the_limit_does_not_erase_the_days_already_expired(sessions, sheet):
    add_archive(sessions, day_before(40), mention_count=100)
    add_item(sessions, "recent", noon_before(2))
    sheet.storage.keep_items_days = 60
    StorePipeline(sessions, sheet).run()
    assert count_mentions(sessions, day_before(40)) == 100


def test_nothing_is_deleted_when_the_archive_fails(sessions, pipeline, monkeypatch):
    def fail(*_arguments):
        raise RuntimeError("the archive failed")

    add_item(sessions, "old", noon_before(31))
    monkeypatch.setattr(store_pipeline, "archive_kept_days", fail)
    with pytest.raises(RuntimeError):
        pipeline.run()
    assert read_names(sessions) == {"old"}
    assert count_mentions(sessions, day_before(31)) is None


def test_the_first_kept_day_is_the_one_given_in_the_example():
    assert find_first_kept_day(date(2027, 1, 31), 30) == date(2027, 1, 1)
