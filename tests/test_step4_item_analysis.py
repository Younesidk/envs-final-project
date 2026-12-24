"""Tests of step 4: tone and credibility of the new items."""

from datetime import timedelta
from itertools import count

import pytest
from sqlalchemy import delete, select

from backend.core.clock import now_utc
from backend.models import Item, ItemBrand
from backend.pipelines.step4_analyse import AnalysePipeline, Tone
from backend.pipelines.step4_analyse.credibility import (
    CredibilityMarks,
    calculate_credibility,
    mark_freshness,
    mark_objectivity,
    mark_reliability,
    mark_reputation,
)
from backend.pipelines.step4_analyse.item_analysis import BATCH_SIZE, analyse_new_items

NEUTRAL = Tone("neutral", 0.9)
item_numbers = count()


class FakeToneModel:
    """Says "negative" when the text contains the word "nul", else "neutral"."""

    def __init__(self):
        self.received_texts = []

    def measure(self, texts):
        self.received_texts += texts
        return [Tone("negative", 0.9) if "nul" in text else NEUTRAL for text in texts]


def create_item(text, source_name="Bluesky", title=None, brand="ChatGPT", published_at=None):
    number = next(item_numbers)
    published_at = published_at or now_utc()
    return Item(
        external_id=f"item-{number}",
        source_type="informal" if source_name == "Bluesky" else "formal",
        source_name=source_name,
        url="https://example.com",
        title=title,
        text=text,
        published_at=published_at,
        collected_at=published_at,
        watch_type="sociétale",
        text_fingerprint=str(number),
        brands=[ItemBrand(brand=brand)],
    )


def analyse(sessions, sheet, *items):
    """Save the items, analyse them, and return them as the database now holds them."""
    with sessions() as session:
        session.add_all(items)
        session.commit()
    analyse_new_items(sessions, sheet, FakeToneModel(), maximum=1000)
    with sessions() as session:
        return [session.get(Item, item.id) for item in items]


def test_a_new_item_receives_a_tone_and_all_the_marks(sessions, sheet):
    [item] = analyse(sessions, sheet, create_item("ChatGPT est nul"))
    assert (item.tone, item.tone_confidence) == ("negative", 0.9)
    assert item.analysed_at is not None
    # Bluesky has 2 and 2 in the watch sheet; a strong tone costs 2 points.
    marks = [item.reliability, item.reputation, item.objectivity, item.accuracy, item.freshness]
    assert marks == [2, 2, 3, 2, 5]
    assert item.credibility == 45


def test_every_new_item_is_analysed_once_even_with_several_batches(sessions, sheet):
    with sessions() as session:
        session.add_all(create_item(f"Texte {number}") for number in range(BATCH_SIZE + 5))
        session.commit()
    model = FakeToneModel()
    assert analyse_new_items(sessions, sheet, model, maximum=1000) == BATCH_SIZE + 5
    assert analyse_new_items(sessions, sheet, model, maximum=1000) == 0
    assert len(model.received_texts) == BATCH_SIZE + 5


def test_the_title_of_an_article_is_also_read_by_the_model(sessions, sheet):
    [article] = analyse(sessions, sheet, create_item("Le texte", "Numerama", title="C'est nul"))
    assert article.tone == "negative"


def test_a_finished_batch_is_kept_when_the_model_fails_later(sessions, sheet):
    class ModelThatFailsTheSecondTime(FakeToneModel):
        def measure(self, texts):
            if self.received_texts:
                raise RuntimeError("panne du modèle")
            return super().measure(texts)

    with sessions() as session:
        session.add_all(create_item(f"Texte {number}") for number in range(BATCH_SIZE + 5))
        session.commit()
    with pytest.raises(RuntimeError):
        analyse_new_items(sessions, sheet, ModelThatFailsTheSecondTime(), maximum=1000)
    with sessions() as session:
        waiting = session.scalars(select(Item.id).where(Item.analysed_at.is_(None))).all()
    assert len(waiting) == 5


def test_a_post_deleted_during_the_analysis_does_not_stop_the_step(sessions, sheet):
    class ModelDuringWhichAPostIsDeleted(FakeToneModel):
        def measure(self, texts):
            with sessions() as session:
                session.execute(delete(Item).where(Item.text == "supprimé"))
                session.commit()
            return super().measure(texts)

    with sessions() as session:
        session.add_all([create_item("supprimé"), create_item("conservé")])
        session.commit()
    analyse_new_items(sessions, sheet, ModelDuringWhichAPostIsDeleted(), maximum=1000)
    with sessions() as session:
        [item] = session.scalars(select(Item)).all()
    assert (item.text, item.tone) == ("conservé", "neutral")


def test_an_empty_database_is_not_an_error(sessions, sheet):
    AnalysePipeline(sessions, sheet, FakeToneModel()).run()


# ── The five criteria ────────────────────────────────────────────────────────

NEWS = "Une fuite massive expose des conversations privées"


def test_the_marks_of_the_source_come_from_the_watch_sheet(sheet):
    siecle_digital = "Siècle Digital"
    assert mark_reliability(siecle_digital, sheet) == 4
    assert mark_reputation(siecle_digital, sheet) == 3


def test_a_source_that_left_the_sheet_gets_the_middle_mark(sheet):
    assert mark_reliability("Ancien journal", sheet) == 3
    assert mark_reputation("Ancien journal", sheet) == 3


@pytest.mark.parametrize(
    ("content", "tone", "expected_mark"),
    [
        ("Une nouvelle version est disponible.", NEUTRAL, 5),
        ("The CEO of OPENAI talks about AI, LLM and GPT", NEUTRAL, 5),
        ("Incroyable !! À voir", NEUTRAL, 4),
        ("Je suis déçu", Tone("negative", 0.95), 3),
        ("Je suis peut-être déçu", Tone("negative", 0.5), 5),
        ("CETTE CHOSE EST UNE HONTE !!!", Tone("negative", 0.95), 1),
    ],
)
def test_an_emotional_style_lowers_the_objectivity(content, tone, expected_mark):
    assert mark_objectivity(content, tone) == expected_mark


def test_the_older_an_item_is_the_lower_its_freshness(sheet):
    now = now_utc()
    ages = [timedelta(minutes=-5), timedelta(hours=2), timedelta(hours=20), timedelta(days=3)]
    marks = [mark_freshness(now - age, now) for age in [*ages, timedelta(days=30)]]
    assert marks == [5, 4, 3, 2, 1]


def test_the_credibility_goes_from_0_to_100():
    assert calculate_credibility(CredibilityMarks(1, 1, 1, 1, 1)) == 0
    assert calculate_credibility(CredibilityMarks(3, 3, 3, 3, 3)) == 50
    assert calculate_credibility(CredibilityMarks(5, 5, 5, 5, 5)) == 100


def test_a_post_confirmed_by_the_press_is_more_accurate(sessions, sheet):
    post, *_ = analyse(
        sessions,
        sheet,
        create_item("fuite massive de conversations privées chez ChatGPT"),
        create_item("Résumé", "Numerama", title=NEWS),
    )
    assert post.accuracy == 4


def test_two_press_sources_are_better_than_one(sessions, sheet):
    post, *_ = analyse(
        sessions,
        sheet,
        create_item(NEWS),
        create_item(NEWS, "Numerama"),
        create_item(NEWS, "01net"),
    )
    assert post.accuracy == 5


def test_an_article_is_not_confirmed_by_its_own_newspaper(sessions, sheet):
    first, second = analyse(
        sessions, sheet, create_item(NEWS, "Numerama"), create_item(NEWS, "Numerama")
    )
    assert (first.accuracy, second.accuracy) == (2, 2)


def test_social_posts_do_not_confirm_each_other(sessions, sheet):
    first, second = analyse(sessions, sheet, create_item(NEWS), create_item(NEWS))
    assert (first.accuracy, second.accuracy) == (2, 2)


def test_another_brand_another_day_or_other_words_confirm_nothing(sessions, sheet):
    last_week = now_utc() - timedelta(days=7)
    post, *_ = analyse(
        sessions,
        sheet,
        create_item(NEWS),
        create_item(NEWS, "Numerama", brand="Grok"),
        create_item(NEWS, "01net", published_at=last_week),
        create_item("Une fuite de talents inquiète les investisseurs", "ActuIA"),
    )
    assert post.accuracy == 2
