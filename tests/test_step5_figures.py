"""Tests of the figures shown on the dashboard (step 5)."""

from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import event

from backend.core.clock import now_utc
from backend.models import DailyIndicator
from backend.pipelines.step5_diffuse import (
    ItemFilters,
    build_timeline,
    count_watch_types,
    list_alerts,
    measure_brand_tone,
    measure_overview,
    measure_share_of_voice,
    measure_source_credibility,
    read_daily_history,
    search_items,
)
from backend.pipelines.step5_diffuse.item_views import MAXIMUM_EXCERPT_CHARACTERS, make_excerpt
from backend.pipelines.step5_diffuse.timelines import find_slice_start
from tests.test_step5_examples import make_alert, make_article, make_item, save


@pytest.fixture
def yesterday():
    return now_utc() - timedelta(hours=24)


def test_an_item_with_two_brands_counts_once_in_the_overview(sessions, yesterday):
    save(sessions, make_item(["ChatGPT", "Claude"]))
    with sessions() as session:
        assert measure_overview(session, yesterday).item_count == 1


def test_an_item_with_two_brands_counts_once_for_each_brand(sessions, sheet, yesterday):
    save(sessions, make_item(["ChatGPT", "Claude"]), make_item(["Claude"]))
    with sessions() as session:
        shares = measure_share_of_voice(session, yesterday, sheet)
        tones = measure_brand_tone(session, yesterday, sheet)
    assert [(share.brand, share.mention_count) for share in shares[:2]] == [
        ("Claude", 2),
        ("ChatGPT", 1),
    ]
    assert shares[0].share_percent == 66.7
    assert {tone.brand: tone.positive_count for tone in tones}["ChatGPT"] == 1


def test_the_overview_separates_sources_tones_and_waiting_items(sessions, yesterday):
    save(
        sessions,
        make_article(tone="neutral", credibility=90),
        make_item(tone="negative", credibility=60),
        make_item(tone=None, credibility=None),
        make_item(minutes_ago=60 * 48),  # too old for this period
        make_alert(),
        make_alert(status="rejected"),
    )
    with sessions() as session:
        overview = measure_overview(session, yesterday)
    assert (overview.formal_count, overview.informal_count) == (1, 2)
    assert (overview.positive_count, overview.neutral_count, overview.negative_count) == (0, 1, 1)
    assert overview.not_analysed_count == 1
    assert overview.average_credibility == 75.0
    assert overview.pending_alert_count == 1
    assert overview.last_item_published_at.tzinfo is not None


def test_every_brand_appears_even_when_nobody_mentions_it(sessions, sheet, yesterday):
    with sessions() as session:
        overview = measure_overview(session, yesterday)
        shares = measure_share_of_voice(session, yesterday, sheet)
        tones = measure_brand_tone(session, yesterday, sheet)
        watch_types = count_watch_types(session, yesterday, sheet)
    assert overview.item_count == 0
    assert overview.average_credibility is None
    assert overview.last_item_published_at is None
    assert [share.brand for share in shares] == [brand.name for brand in sheet.brands]
    assert all(share.share_percent == 0 for share in shares)
    assert len(tones) == len(sheet.brands)
    assert {count.watch_type for count in watch_types} == set(sheet.watch_types)


def test_watch_types_are_sorted_from_the_largest(sessions, sheet, yesterday):
    save(sessions, make_item(watch_type="commerciale"), make_item(watch_type="commerciale"))
    with sessions() as session:
        largest = count_watch_types(session, yesterday, sheet)[0]
    assert (largest.watch_type, largest.item_count) == ("commerciale", 2)


@pytest.mark.parametrize(
    ("slice_minutes", "expected_hour", "expected_minute"), [(60, 14, 0), (15, 14, 45), (1440, 0, 0)]
)
def test_slices_of_time_are_aligned_on_utc(slice_minutes, expected_hour, expected_minute):
    moment = datetime(2026, 12, 24, 14, 47, 12, 5, tzinfo=UTC)
    expected = datetime(2026, 12, 24, expected_hour, expected_minute, tzinfo=UTC)
    assert find_slice_start(moment, slice_minutes) == expected


def test_the_timeline_groups_mentions_by_slice_and_by_brand(sessions):
    noon = datetime(2026, 12, 24, 12, tzinfo=UTC)
    save(
        sessions,
        make_item(["Claude"], published_at=noon + timedelta(minutes=5)),
        make_item(["Claude", "Grok"], published_at=noon + timedelta(minutes=50)),
        make_item(["Claude"], published_at=noon + timedelta(hours=3)),
    )
    with sessions() as session:
        points = build_timeline(session, noon, slice_minutes=60)
    assert [(point.slice_start.hour, point.brand, point.mention_count) for point in points] == [
        (12, "Claude", 2),
        (12, "Grok", 1),
        (15, "Claude", 1),
    ]


def test_the_history_keeps_only_the_last_days(sessions):
    today = now_utc().date()
    counts = {"mention_count": 3, "positive_count": 1, "neutral_count": 1, "negative_count": 1}
    for days_ago in [0, 6, 7]:
        day = today - timedelta(days=days_ago)
        save(sessions, DailyIndicator(day=day, brand="Grok", source_type="formal", **counts))
    with sessions() as session:
        history = read_daily_history(session, days=7)
    assert [indicator.day for indicator in history] == [today - timedelta(days=6), today]


def test_filters_can_be_combined(sessions, yesterday):
    save(
        sessions,
        make_item(["Claude"], tone="negative"),
        make_item(["Claude"], tone="positive"),
        make_item(["Grok"], tone="negative"),
        make_article(["Claude"], tone="negative"),
    )
    filters = ItemFilters(
        since=yesterday,
        brand="Claude",
        tone="negative",
        source_type="informal",
        watch_type="technologique",
    )
    with sessions() as session:
        page = search_items(session, filters, limit=50, offset=0)
    assert page.total == 1
    assert page.items[0].brands == ["Claude"]


@pytest.mark.parametrize(
    ("search", "expected_total"), [("PROMO", 2), ("100%", 1), ("mode_agent", 1), ("  ", 3)]
)
def test_search_ignores_case_and_reads_symbols_literally(
    sessions, yesterday, search, expected_total
):
    save(
        sessions,
        make_item(text="Une promo de 100% aujourd'hui"),
        make_article(title="Promo de 1000 euros", text="Rien d'autre"),
        make_item(text="Le mode_agent, pas le mode agent"),
    )
    with sessions() as session:
        page = search_items(session, ItemFilters(yesterday, search=search), limit=50, offset=0)
    assert page.total == expected_total


def test_pages_follow_each_other_from_the_newest(sessions, yesterday):
    save(sessions, *[make_item(minutes_ago=minutes) for minutes in [30, 10, 20]])
    with sessions() as session:
        first_page = search_items(session, ItemFilters(yesterday), limit=2, offset=0)
        second_page = search_items(session, ItemFilters(yesterday), limit=2, offset=2)
    dates = [item.published_at for item in first_page.items + second_page.items]
    assert first_page.total == second_page.total == 3
    assert dates == sorted(dates, reverse=True)


def test_a_long_page_does_not_need_one_query_per_item(sessions, yesterday):
    save(sessions, *[make_item(["Claude", "Grok"]) for _ in range(20)])
    queries = []
    with sessions() as session:
        event.listen(session.bind, "before_cursor_execute", lambda *details: queries.append(1))
        search_items(session, ItemFilters(yesterday), limit=50, offset=0)
    # One to count, one for the items, one for all their brands.
    assert len(queries) == 3


def test_an_excerpt_is_cut_between_two_words():
    excerpt = make_excerpt("bonjour\n" * 100)
    assert len(excerpt) <= MAXIMUM_EXCERPT_CHARACTERS
    assert excerpt.endswith("bonjour bonjour…")


def test_an_excerpt_without_spaces_is_not_emptied():
    assert len(make_excerpt("人工知能 " + "語" * 300)) == MAXIMUM_EXCERPT_CHARACTERS


def test_a_source_receives_the_average_of_its_marked_items(sessions, yesterday):
    save(
        sessions,
        make_article(reliability=4, credibility=80),
        make_article(reliability=5, credibility=85),
        make_item(credibility=40),
        make_item(source_name="Pas encore notée", credibility=None),
    )
    with sessions() as session:
        sources = measure_source_credibility(session, yesterday)
    assert [source.source_name for source in sources] == ["Numerama", "Bluesky"]
    assert (sources[0].item_count, sources[0].reliability, sources[0].credibility) == (2, 4.5, 82.5)


def test_expired_evidence_is_simply_absent(sessions):
    item = make_item()
    save(sessions, item)
    save(sessions, make_alert(evidence_item_ids=[999, item.id]), make_alert())
    with sessions() as session:
        newest, oldest = list_alerts(session)
    assert newest.evidence == []
    assert [evidence.id for evidence in oldest.evidence] == [item.id]
