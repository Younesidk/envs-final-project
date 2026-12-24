"""Tests of step 4: cutting a text into meaningful words and expressions."""

import pytest

from backend.pipelines.step4_analyse.words import find_terms, find_words, list_words_to_skip


@pytest.fixture
def words_to_skip(sheet):
    return list_words_to_skip(sheet)


def test_an_expression_is_made_of_two_words_side_by_side(words_to_skip):
    terms = find_terms("Panne mondiale chez ChatGPT", words_to_skip)
    assert terms == {"panne", "mondiale", "panne mondiale"}


def test_punctuation_and_stop_words_break_an_expression(words_to_skip):
    terms = find_terms("Quelle panne. Mondiale et historique", words_to_skip)
    assert terms == {"panne", "mondiale", "historique"}


def test_links_handles_and_numbers_are_not_words(words_to_skip):
    text = "@paul.bsky.social regardez https://t.co/abc lemonde.fr/pixels/2026 2026 12-24 100"
    assert find_words(text, words_to_skip) == {"regardez"}


def test_brands_and_context_words_are_not_discoveries(words_to_skip):
    text = "OpenAI's models and Claude Code agents: GitHub Copilot, GPT-5, l'IA"
    assert find_words(text, words_to_skip) == set()


def test_the_name_of_a_new_model_can_become_a_trend(words_to_skip):
    assert find_words("GPT-6.5 is out", words_to_skip) == {"gpt-6.5"}


def test_stop_words_of_the_main_languages_are_skipped(words_to_skip):
    text = "avec toujours with these también muchas você muito nicht werden niet worden questo"
    assert find_words(text, words_to_skip) == set()


def test_an_accent_is_the_same_word_however_the_phone_writes_it(words_to_skip):
    one_character, two_characters = "s\u00e9curit\u00e9", "se\u0301curite\u0301"
    assert find_words(one_character, words_to_skip) == find_words(two_characters, words_to_skip)


def test_a_term_always_fits_in_the_database(words_to_skip):
    text = "a" * 40 + " " + "b" * 40 + " " + "日本語" * 50
    assert max(len(term) for term in find_terms(text, words_to_skip)) <= 100
