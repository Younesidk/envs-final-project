"""Tests of the English version: every page is translated, and switching is harmless."""

import httpx
import pytest
from streamlit.testing.v1 import AppTest

from frontend.components import formatting, language, messages
from frontend.components.labels import label_of_watch_type
from frontend.components.period import PERIOD_KEY
from tests.test_frontend_views import (
    APP_FILE,
    EMPTY_ANSWERS,
    FULL_ANSWERS,
    PAGES,
    PAGES_USING_THE_API,
    _replace_http_client,
    all_messages,
    start_fake_api,  # noqa: F401  (a fixture: pytest finds it by its name)
    stopped_api,  # noqa: F401
)

ENGLISH_TITLES = {
    "overview": "Overview",
    "weak_signals": "Weak signals",
    "publications": "Publications",
    "sources": "Credibility of the sources",
    "reply_network": "Reply network",
    "alerts": "Alerts",
    "brief": "Summary brief",
    "memory": "Memory of the watch",
    "course": "The course in the app",
}

# Frequent little words: a French sentence of the app contains at least one.
FRENCH_WORDS = {"le", "la", "les", "des", "du", "une", "pour", "est", "et", "aucune", "par"}


@pytest.fixture
def english(monkeypatch):
    """Choose English for the functions that are called without a page."""
    monkeypatch.setattr(language, "is_english", lambda: True)
    monkeypatch.setattr(formatting, "is_english", lambda: True)


def open_page_in_english(page: str) -> AppTest:
    """Draw one page alone, as if the user had already chosen English."""
    script = f"from frontend.views import {page}\n{page}.show()"
    app = AppTest.from_string(script, default_timeout=20)
    app.session_state[language.LANGUAGE_KEY] = language.ENGLISH
    return app.run()


def find_app_texts(app: AppTest) -> list[str]:
    """Return the texts written by the app: titles, explanations, labels and buttons."""
    blocks = [*app.title, *app.header, *app.subheader, *app.caption, *app.markdown]
    boxes = [*app.info, *app.error, *app.warning]
    widgets = [*app.metric, *app.button, *app.selectbox, *app.slider, *app.text_area, *app.tabs]
    return [block.value for block in [*blocks, *boxes]] + [widget.label for widget in widgets]


@pytest.mark.parametrize("page", PAGES)
def test_a_page_is_drawn_in_english(start_fake_api, page):  # noqa: F811
    start_fake_api(FULL_ANSWERS)
    app = open_page_in_english(page)
    assert not app.exception
    assert not app.error
    assert app.title[0].value == ENGLISH_TITLES[page]


@pytest.mark.parametrize("page", PAGES)
@pytest.mark.parametrize("answers", [FULL_ANSWERS, EMPTY_ANSWERS], ids=["data", "no data"])
def test_no_french_sentence_is_left_in_english(start_fake_api, page, answers):  # noqa: F811
    start_fake_api(answers)
    app = open_page_in_english(page)
    # These sentences come from the API, which writes French only.
    texts_from_api = {
        FULL_ANSWERS["/watch-sheet"]["question"].replace(" ?", "\u00a0?"),
        FULL_ANSWERS["/briefs"][0]["title"],
        FULL_ANSWERS["/briefs"][0]["sections"][0]["heading"],
    }
    french_texts = [
        text
        for text in find_app_texts(app)
        if text not in texts_from_api and FRENCH_WORDS & set(text.lower().split())
    ]
    assert french_texts == []


@pytest.mark.parametrize("page", PAGES_USING_THE_API)
def test_a_stopped_api_is_explained_in_english(stopped_api, page):  # noqa: F811
    app = open_page_in_english(page)
    assert not app.exception
    assert "The API cannot be reached" in all_messages(app)


def test_an_error_of_the_api_is_explained_in_english(monkeypatch):
    answer = {"detail": "La base de données est injoignable."}
    _replace_http_client(monkeypatch, lambda request: httpx.Response(503, json=answer))
    app = open_page_in_english("overview")
    assert messages.ENGLISH_ERROR_EXPLANATIONS[503] in all_messages(app)


def test_the_app_starts_in_french_and_can_change_to_english(start_fake_api):  # noqa: F811
    start_fake_api(FULL_ANSWERS)
    app = AppTest.from_file(str(APP_FILE), default_timeout=20).run()
    assert app.title[0].value == "Vue d'ensemble"

    app.session_state[language.LANGUAGE_KEY] = language.ENGLISH
    app.run()
    assert not app.exception
    assert app.title[0].value == "Overview"


def test_changing_the_language_keeps_and_renames_the_period(start_fake_api):  # noqa: F811
    fake_api = start_fake_api(FULL_ANSWERS)
    app = AppTest.from_file(str(APP_FILE), default_timeout=20).run()
    app.sidebar.selectbox[0].select(168).run()
    fake_api.requests.clear()

    app.sidebar.segmented_control[0].set_value(language.ENGLISH).run()
    assert not app.exception
    asked_hours = {r.url.params["hours"] for r in fake_api.requests if "hours" in r.url.params}
    assert asked_hours == {"168"}
    # The browser must receive the new text. If it kept "7 jours", the page would
    # crash at the next change of language.
    message_to_browser = app.sidebar.selectbox[0].proto
    assert message_to_browser.set_value
    assert message_to_browser.raw_value == "7 days"


def test_every_translated_choice_is_known_to_the_language_selector():
    """A forgotten key would crash the page when the language changes."""
    known_keys = set(language.KEYS_OF_TRANSLATED_CHOICES)
    assert PERIOD_KEY in known_keys
    assert {"source_type_filter", "tone_filter", "watch_type_filter", "history_days"} <= known_keys


def test_numbers_and_dates_are_written_the_english_way(english):
    assert formatting.format_number(1234567) == "1,234,567"
    assert formatting.format_percent(12.5) == "12.5%"
    assert formatting.format_date_time("2026-12-24T16:05:00Z") == "24/12/2026 at 17:05"


@pytest.mark.parametrize(
    ("count", "expected"), [(0, "0 sources"), (1, "1 source"), (2, "2 sources")]
)
def test_only_one_is_singular_in_english(english, count, expected):
    assert formatting.format_count(count, "source", "sources") == expected


def test_a_watch_type_without_english_name_is_shown_as_written(english):
    assert label_of_watch_type("sociétale") == "Societal"
    assert label_of_watch_type("juridique") == "Juridique"
