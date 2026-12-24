"""Tests of step 4: raising alerts without repeating them."""

from datetime import timedelta
from itertools import count

import pytest
from sqlalchemy import select

from backend.core.clock import now_utc
from backend.models import Alert, Item, ItemBrand
from backend.pipelines.step4_analyse.negative_tone_alerts import raise_negative_tone_alerts
from backend.pipelines.step4_analyse.rising_term_alerts import raise_rising_term_alerts
from backend.pipelines.step4_analyse.rising_terms import RisingTerm

NOW = now_utc()
item_numbers = count()


def create_rising_term(term, recent_count=12, usual_count=2.5, first_item_id=1):
    item_ids = list(range(first_item_id, first_item_id + recent_count))
    ratio = round(recent_count / max(usual_count, 1), 2)
    return RisingTerm(term, recent_count, usual_count, ratio, item_ids)


@pytest.fixture
def raise_rising(sessions, sheet):
    """Raise the alerts of these terms, and return the subjects of all the alerts."""

    def raise_and_list(*rising_terms, now=NOW):
        with sessions() as session:
            raise_rising_term_alerts(session, sheet, list(rising_terms), now)
            session.commit()
            return session.scalars(select(Alert.subject).order_by(Alert.id)).all()

    return raise_and_list


def judge_all_alerts(sessions):
    """Do as if an analyst had confirmed everything."""
    with sessions() as session:
        for alert in session.scalars(select(Alert)):
            alert.status = "confirmed"
        session.commit()


def test_a_strong_rise_raises_an_alert_in_french_with_its_numbers(sessions, raise_rising):
    raise_rising(create_rising_term("panne"))
    with sessions() as session:
        alert = session.scalars(select(Alert)).one()
    assert alert.kind == "rising_term"
    assert alert.status == "pending"
    assert alert.message == (
        "« panne » est employé par 12 auteurs ou articles différents au cours de la "
        "dernière heure, contre 2,5 d'habitude (× 4,8)."
    )
    # At most ten items, the newest ones.
    assert alert.evidence_item_ids == list(range(3, 13))


def test_a_weak_rise_raises_no_alert(raise_rising):
    too_few_mentions = create_rising_term("rare", recent_count=7, usual_count=0)
    too_small_ratio = create_rising_term("banal", recent_count=20, usual_count=10)
    assert raise_rising(too_few_mentions, too_small_ratio) == []


def test_no_second_alert_while_the_first_one_waits_for_a_verdict(raise_rising):
    raise_rising(create_rising_term("panne"))
    next_week = NOW + timedelta(days=7)
    assert raise_rising(create_rising_term("panne"), now=next_week) == ["panne"]


def test_a_judged_subject_stays_quiet_then_may_come_back(sessions, raise_rising):
    raise_rising(create_rising_term("panne"))
    judge_all_alerts(sessions)
    two_hours_later = NOW + timedelta(hours=2)
    assert raise_rising(create_rising_term("panne"), now=two_hours_later) == ["panne"]
    next_day = NOW + timedelta(days=1)
    assert raise_rising(create_rising_term("panne"), now=next_day) == ["panne", "panne"]


def test_a_word_and_its_expression_raise_one_alert(raise_rising):
    word = create_rising_term("panne", first_item_id=1)
    expression = create_rising_term("panne mondiale", first_item_id=500)
    assert raise_rising(word, expression) == ["panne"]


def test_two_terms_of_the_same_items_raise_one_alert(raise_rising):
    first = create_rising_term("panne", first_item_id=1)
    second = create_rising_term("connexion impossible", first_item_id=4)
    unrelated = create_rising_term("rachat", first_item_id=500)
    assert raise_rising(first, second, unrelated) == ["panne", "rachat"]


def test_the_same_phenomenon_is_recognised_at_the_next_pass(raise_rising):
    raise_rising(create_rising_term("panne"))
    later = NOW + timedelta(minutes=5)
    assert raise_rising(create_rising_term("panne mondiale"), now=later) == ["panne"]


def test_a_forgotten_alert_does_not_hide_a_similar_new_event(raise_rising):
    raise_rising(create_rising_term("panne"))
    next_week = NOW + timedelta(days=7)
    new_event = create_rising_term("panne mondiale", first_item_id=500)
    assert raise_rising(new_event, now=next_week) == ["panne", "panne mondiale"]


# ── Negative tone ────────────────────────────────────────────────────────────


def create_items(tones, brand="Claude", minutes_ago=10, author=None):
    """Create one item per tone. Without an `author`, each has a different one."""
    published_at = NOW - timedelta(minutes=minutes_ago)
    items = []
    for tone in tones:
        number = next(item_numbers)
        items.append(
            Item(
                external_id=f"item-{number}",
                source_type="informal",
                source_name="Bluesky",
                url="https://example.com",
                text="Texte",
                published_at=published_at,
                collected_at=published_at,
                watch_type="sociétale",
                text_fingerprint=str(number),
                author_code=author or f"author-{number}",
                tone=tone,
                brands=[ItemBrand(brand=brand)],
            )
        )
    return items


@pytest.fixture
def raise_negative(sessions, sheet):
    """Save the items, raise the alerts, and return all the alerts."""

    def save_and_raise(items):
        with sessions() as session:
            session.add_all(items)
            session.commit()
            raise_negative_tone_alerts(session, sheet, NOW)
            session.commit()
            return session.scalars(select(Alert)).all()

    return save_and_raise


def test_a_brand_with_mostly_negative_items_raises_one_alert(raise_negative):
    items = create_items(["negative"] * 7 + ["neutral"] * 2 + ["positive"])
    items += create_items(["positive"] * 10, brand="Gemini")
    [alert] = raise_negative(items)
    assert (alert.kind, alert.subject) == ("negative_tone", "Claude")
    assert alert.message == (
        "Claude : 7 publications négatives sur 10 analysées au cours de la dernière heure, "
        "soit 70 %."
    )
    assert alert.evidence_item_ids == [item.id for item in items[:7]]
    # A second pass repeats nothing.
    assert len(raise_negative([])) == 1


@pytest.mark.parametrize(
    "items",
    [
        create_items(["negative"] * 7),
        create_items(["negative"] * 5 + ["neutral"] * 5),
        create_items(["negative"] * 7 + [None] * 5),
        create_items(["negative"] * 20, minutes_ago=90),
        create_items(["negative"] * 20, author="spammer"),
    ],
    ids=["too few items", "share too low", "not analysed yet", "too old", "one author"],
)
def test_no_alert_when_the_negative_tone_is_not_convincing(raise_negative, items):
    assert raise_negative(items) == []
