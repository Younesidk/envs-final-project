"""Tests of step 4: finding the terms that rise (candidate *signaux faibles*)."""

from datetime import timedelta
from itertools import count

import pytest
from sqlalchemy import select

from backend.core.clock import now_utc
from backend.models import IgnoredTerm, Item, TermTrend
from backend.pipelines.step4_analyse.rising_terms import find_rising_terms, refresh_rising_terms

NOW = now_utc()
item_numbers = count()


def create_post(text, minutes_ago, author="", source_type="informal"):
    """Create a post. Without an `author`, each post has a different one."""
    number = next(item_numbers)
    published_at = NOW - timedelta(minutes=minutes_ago)
    return Item(
        external_id=f"item-{number}",
        source_type=source_type,
        source_name="Bluesky",
        url="https://example.com",
        text=text,
        published_at=published_at,
        collected_at=published_at,
        watch_type="sociétale",
        text_fingerprint=str(number),
        author_code=author or f"author-{number}",
    )


def create_ordinary_hours(hour_count):
    """Create the usual chatter: 5 posts per hour, one of which mentions "tarif"."""
    posts = []
    for hour in range(1, hour_count + 1):
        middle_of_the_hour = 60 * hour + 30
        posts += [create_post("bavardage", middle_of_the_hour) for _ in range(4)]
        posts.append(create_post("bavardage tarif", middle_of_the_hour))
    return posts


@pytest.fixture
def find(sessions, sheet):
    """Save the items, then return the rising terms as {term: RisingTerm}."""

    def save_and_find(*rows):
        with sessions() as session:
            session.add_all(rows)
            session.commit()
            return {rising.term: rising for rising in find_rising_terms(session, sheet, NOW)}

    return save_and_find


def test_a_new_term_is_found_with_its_items(find):
    posts = [create_post("grosse panne", 10) for _ in range(6)]
    rising = find(*create_ordinary_hours(24), *posts)["grosse panne"]
    assert (rising.recent_count, rising.usual_count, rising.rising_ratio) == (6, 0, 6)
    assert sorted(rising.item_ids) == sorted(post.id for post in posts)


def test_the_ratio_compares_with_the_usual_level(find):
    # "bavardage": 4 now, but 5 in a normal hour. "tarif": 4 now, usually 1.
    recent = [create_post("tarif. bavardage", 10) for _ in range(4)]
    rising_terms = find(*create_ordinary_hours(24), *recent)
    assert "bavardage" not in rising_terms
    assert rising_terms["tarif"].usual_count == 1
    assert rising_terms["tarif"].rising_ratio == 4


def test_a_short_history_is_scaled_by_the_hours_that_really_exist(find):
    # Only 4 hours of history. Dividing by 24 would give a false ratio of 24.
    recent = [create_post("tarif", 10) for _ in range(4)]
    rising = find(*create_ordinary_hours(4), *recent)["tarif"]
    assert (rising.usual_count, rising.rising_ratio) == (1, 4)


def test_no_trend_is_announced_when_the_history_is_too_short(find):
    recent = [create_post("panne", 10) for _ in range(20)]
    assert find(*create_ordinary_hours(2), *recent) == {}


def test_old_press_articles_do_not_count_as_history(find):
    # At the first start, press feeds deliver articles that are days old.
    articles = [
        create_post("article", 60 * hour + 30, source_type="formal")
        for hour in range(1, 20)
        for _ in range(6)
    ]
    recent = [create_post("panne", 10) for _ in range(20)]
    assert find(*articles, *recent) == {}


def test_one_author_who_repeats_a_term_is_not_a_trend(find):
    spam = [create_post("achetez formation", 10, author="spammer") for _ in range(30)]
    assert find(*create_ordinary_hours(24), *spam) == {}


def test_an_author_also_counts_once_per_hour_in_the_past(find):
    past = [create_post("tarif", 90, author="spammer") for _ in range(100)]
    recent = [create_post("tarif", 10) for _ in range(4)]
    rising = find(*create_ordinary_hours(24), *past, *recent)["tarif"]
    assert rising.usual_count == round(25 / 24, 2)


def test_each_press_article_counts_as_one_voice(find):
    articles = [create_post("rachat", 10, author="x", source_type="formal") for _ in range(4)]
    assert find(*create_ordinary_hours(24), *articles)["rachat"].recent_count == 4


def test_a_term_repeated_inside_one_post_counts_once(find):
    posts = [create_post("panne ! panne ! panne", 10) for _ in range(3)]
    assert find(*create_ordinary_hours(24), *posts)["panne"].recent_count == 3


def test_a_rejected_term_is_ignored_even_inside_an_expression(find):
    posts = [create_post("joyeux noël", 10) for _ in range(9)]
    ignored = IgnoredTerm(term="noël", created_at=NOW)
    assert set(find(ignored, *create_ordinary_hours(24), *posts)) == {"joyeux"}


def test_a_word_seen_only_in_an_expression_is_not_repeated(find):
    posts = [create_post("panne mondiale", 10) for _ in range(5)]
    posts += [create_post("panne", 10) for _ in range(2)]
    assert set(find(*create_ordinary_hours(24), *posts)) == {"panne", "panne mondiale"}


def test_a_post_from_the_future_is_not_recent(find):
    posts = [create_post("panne", -30) for _ in range(9)]
    assert find(*create_ordinary_hours(24), *posts) == {}


def test_the_table_is_replaced_and_limited_to_the_best_terms(sessions, sheet):
    with sessions() as session:
        session.add(
            TermTrend(
                term="ancien", recent_count=9, usual_count=1, rising_ratio=9, calculated_at=NOW
            )
        )
        session.add_all(create_ordinary_hours(24))
        for number in range(60):
            session.add_all(create_post(f"sujet{number:02}", 10) for _ in range(4))
        session.add_all(create_post("champion", 10) for _ in range(8))
        session.commit()
        refresh_rising_terms(session, sheet, NOW)
        session.commit()

    with sessions() as session:
        trends = session.scalars(select(TermTrend).order_by(TermTrend.id)).all()
    assert len(trends) == 50
    assert trends[0].term == "champion"
    assert "ancien" not in {trend.term for trend in trends}
