"""Tests of the pages: each one is drawn with a fake API, without a browser.

Every page must survive three situations: the API has data, it has none, and it is
stopped. The fake answers follow the shapes of `backend/schemas/`.
"""

import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

import httpx
import pytest
from streamlit.testing.v1 import AppTest

from frontend import api_client
from frontend.views import memory

APP_FILE = Path(__file__).resolve().parents[1] / "frontend" / "app.py"

PAGES = [
    "overview",
    "weak_signals",
    "publications",
    "sources",
    "reply_network",
    "alerts",
    "brief",
    "memory",
    "course",
]
# The course page is only text and a drawing: it never calls the API.
PAGES_USING_THE_API = [page for page in PAGES if page != "course"]

NOW = datetime.now(UTC)
ONE_HOUR_AGO = (NOW - timedelta(hours=1)).isoformat()

WATCH_SHEET = {
    "title": "Veille sur les assistants IA",
    "decision_maker": "Direction produit",
    "question": "Quels assistants gagnent la confiance du public ?",
    "budget": "0 €",
    "scope": "Données publiques",
    "brands": ["ChatGPT", "Claude"],
    "watch_types": ["technologique", "sociétale"],
    "sources": [
        {"name": "Bluesky", "source_type": "informal", "reliability": 2, "reputation": 2},
    ],
}

# This post tries to insert a link and a script in the page.
HOSTILE_EXCERPT = "[cliquez ici](https://piege.example) <script>alert(1)</script>"

ANALYSED_ITEM = {
    "id": 1,
    "source_type": "formal",
    "source_name": "Numerama",
    "url": "https://example.org/article",
    "title": "Un <b>titre</b>",
    "excerpt": HOSTILE_EXCERPT,
    "language": "fr",
    "published_at": ONE_HOUR_AGO,
    "brands": ["ChatGPT", "Claude"],
    "watch_type": "technologique",
    "tone": "negative",
    "credibility": 82,
}
ITEM_WAITING_FOR_ANALYSIS = {
    **ANALYSED_ITEM,
    "id": 2,
    "source_type": "informal",
    "source_name": "Bluesky",
    "url": "javascript:alert(1)",
    "title": None,
    "language": None,
    "tone": None,
    "credibility": None,
}

PENDING_ALERT = {
    "id": 5,
    "kind": "rising_term",
    "subject": "panne",
    "message": "Le terme « panne » apparaît 4 fois plus que d'habitude.",
    "created_at": ONE_HOUR_AGO,
    "status": "pending",
    "analyst_note": None,
    "reviewed_at": None,
    "evidence": [ANALYSED_ITEM],
}
REJECTED_ALERT = {
    **PENDING_ALERT,
    "id": 6,
    "kind": "negative_tone",
    "status": "rejected",
    "analyst_note": "Une plaisanterie",
    "reviewed_at": ONE_HOUR_AGO,
    "evidence": [],
}

BRIEF = {
    "id": 3,
    "title": "Note de synthèse",
    "period_start": ONE_HOUR_AGO,
    "period_end": NOW.isoformat(),
    "created_at": NOW.isoformat(),
    "sections": [{"heading": "À retenir", "lines": ["ChatGPT est la marque la plus citée."]}],
}

TONE_COUNTS = {"positive_count": 3, "neutral_count": 5, "negative_count": 2}

FULL_ANSWERS = {
    "/watch-sheet": WATCH_SHEET,
    "/mentions/overview": {
        "item_count": 12,
        "formal_count": 2,
        "informal_count": 10,
        **TONE_COUNTS,
        "not_analysed_count": 2,
        "average_credibility": 61.4,
        "pending_alert_count": 1,
        "last_item_published_at": ONE_HOUR_AGO,
    },
    "/mentions/timeline": [
        {"slice_start": ONE_HOUR_AGO, "brand": "ChatGPT", "mention_count": 7},
        {"slice_start": ONE_HOUR_AGO, "brand": "Claude", "mention_count": 5},
    ],
    "/mentions/share-of-voice": [
        {"brand": "ChatGPT", "mention_count": 7, "share_percent": 58.3},
        {"brand": "Claude", "mention_count": 5, "share_percent": 41.7},
    ],
    "/mentions/tone": [
        {"brand": "ChatGPT", **TONE_COUNTS},
        {"brand": "Claude", "positive_count": 0, "neutral_count": 0, "negative_count": 0},
    ],
    "/mentions/watch-types": [{"watch_type": "technologique", "item_count": 12}],
    "/mentions/history": [
        {
            "day": NOW.date().isoformat(),
            "brand": "ChatGPT",
            "source_type": source_type,
            "mention_count": 10,
            **TONE_COUNTS,
        }
        for source_type in ("formal", "informal")
    ],
    "/items": {"total": 45, "items": [ANALYSED_ITEM, ITEM_WAITING_FOR_ANALYSIS]},
    "/sources/credibility": [
        {
            "source_name": "Numerama",
            "source_type": "formal",
            "item_count": 2,
            "reliability": 4.0,
            "reputation": 4.0,
            "objectivity": 3.5,
            "accuracy": 3.0,
            "freshness": 4.8,
            "credibility": 77.2,
        }
    ],
    "/trends": [
        {
            "term": "panne",
            "recent_count": 20,
            "usual_count": 4.5,
            "rising_ratio": 4.4,
            "calculated_at": ONE_HOUR_AGO,
        }
    ],
    "/graph": {
        "order_n": 3,
        "size_m": 2,
        "nodes": [
            {"author_code": "aaaaaaaa1", "replies_received": 2, "replies_sent": 0},
            {"author_code": "bbbbbbbb2", "replies_received": 0, "replies_sent": 2},
            {"author_code": "cccccccc3", "replies_received": 0, "replies_sent": 1},
        ],
        "arcs": [
            {"source": "bbbbbbbb2", "target": "aaaaaaaa1", "reply_count": 2},
            {"source": "cccccccc3", "target": "aaaaaaaa1", "reply_count": 1},
        ],
    },
    "/alerts": [REJECTED_ALERT, PENDING_ALERT],
    "/refinements": [
        {"action": "ignore_term", "term": "poisson", "reason": "Alerte rejetée par l'analyste."}
    ],
    "/briefs": [BRIEF],
}

EMPTY_OVERVIEW = {
    **dict.fromkeys(FULL_ANSWERS["/mentions/overview"], 0),
    "average_credibility": None,
    "last_item_published_at": None,
}
EMPTY_ANSWERS = {
    **{route: [] for route in FULL_ANSWERS},
    "/watch-sheet": WATCH_SHEET,
    "/mentions/overview": EMPTY_OVERVIEW,
    "/items": {"total": 0, "items": []},
    "/graph": {"order_n": 0, "size_m": 0, "nodes": [], "arcs": []},
}


class FakeApi:
    """Answers from a dictionary, and remembers the requests it received."""

    def __init__(self, answers):
        self.answers = answers
        self.requests = []

    def answer(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        route = request.url.path.removeprefix("/api")
        if route.endswith("/pdf"):
            return httpx.Response(200, content=b"%PDF-1.4")
        if request.method == "POST":
            return httpx.Response(201, json=BRIEF)
        if request.method == "PATCH":
            return httpx.Response(200, json=PENDING_ALERT)
        return httpx.Response(200, json=self.answers[route])


@pytest.fixture
def start_fake_api(monkeypatch):
    """Return a function that installs a fake API with the given answers."""

    def start(answers) -> FakeApi:
        fake_api = FakeApi(answers)
        _replace_http_client(monkeypatch, fake_api.answer)
        return fake_api

    return start


@pytest.fixture
def stopped_api(monkeypatch):
    """Behave as if nobody had started the API."""

    def refuse_connection(request):
        raise httpx.ConnectError("connection refused")

    _replace_http_client(monkeypatch, refuse_connection)


def _replace_http_client(monkeypatch, answer):
    client = httpx.Client(base_url="http://test/api", transport=httpx.MockTransport(answer))
    monkeypatch.setattr(api_client, "get_http_client", lambda: client)


def open_page(page: str) -> AppTest:
    """Draw one page alone, outside the menu of the app."""
    script = f"from frontend.views import {page}\n{page}.show()"
    return AppTest.from_string(script, default_timeout=20).run()


def all_messages(app: AppTest) -> str:
    """Return the text of all the blue and red message boxes."""
    return " ".join(box.value for box in [*app.info, *app.error])


def click(app: AppTest, label: str) -> AppTest:
    button = next(button for button in app.button if button.label == label)
    return button.click().run()


@pytest.mark.parametrize("page", PAGES)
def test_a_page_with_data_is_drawn_without_error(start_fake_api, page):
    start_fake_api(FULL_ANSWERS)
    app = open_page(page)
    assert not app.exception
    assert not app.error
    assert app.title


@pytest.mark.parametrize("page", PAGES_USING_THE_API)
def test_a_page_without_data_explains_it(start_fake_api, page):
    start_fake_api(EMPTY_ANSWERS)
    app = open_page(page)
    assert not app.exception
    assert not app.error
    assert "Aucun" in all_messages(app)


@pytest.mark.parametrize("page", PAGES_USING_THE_API)
def test_a_page_explains_how_to_start_the_api(stopped_api, page):
    app = open_page(page)
    assert not app.exception
    assert "Impossible de joindre l'API" in all_messages(app)
    assert app.code[0].value == "uv run uvicorn backend.main:app"


def test_an_api_error_code_is_explained(monkeypatch):
    answer = {"detail": "La base de données est injoignable."}
    _replace_http_client(monkeypatch, lambda request: httpx.Response(503, json=answer))
    app = open_page("overview")
    assert not app.exception
    assert "(code 503). La base de données est injoignable." in all_messages(app)


def test_the_whole_app_starts_with_the_period_of_24_hours(start_fake_api):
    fake_api = start_fake_api(FULL_ANSWERS)
    app = AppTest.from_file(str(APP_FILE), default_timeout=20).run()
    assert not app.exception
    assert app.title[0].value == "Vue d'ensemble"
    overview_request = next(r for r in fake_api.requests if r.url.path.endswith("overview"))
    assert overview_request.url.params["hours"] == "24"


def test_changing_the_period_changes_the_requests(start_fake_api):
    fake_api = start_fake_api(FULL_ANSWERS)
    app = AppTest.from_file(str(APP_FILE), default_timeout=20).run()
    fake_api.requests.clear()
    app.sidebar.selectbox[0].select(168).run()
    asked_hours = {r.url.params["hours"] for r in fake_api.requests if "hours" in r.url.params}
    assert asked_hours == {"168"}


def test_the_text_of_a_post_is_never_interpreted(start_fake_api):
    start_fake_api(FULL_ANSWERS)
    app = open_page("publications")
    # Shown as plain text, exactly as it was written...
    assert HOSTILE_EXCERPT in [text.value for text in app.text]
    # ...and never as Markdown, which would create a real link.
    assert not any("piege.example" in block.value for block in app.markdown)


def test_a_filter_is_sent_to_the_api(start_fake_api):
    fake_api = start_fake_api(FULL_ANSWERS)
    app = open_page("publications")
    app.selectbox[0].select("Claude").run()
    assert fake_api.requests[-1].url.params["brand"] == "Claude"


@pytest.mark.parametrize(
    ("button_label", "expected_status"),
    [("Confirmer l'alerte", "confirmed"), ("Rejeter l'alerte", "rejected")],
)
def test_the_verdict_and_its_note_are_sent(start_fake_api, button_label, expected_status):
    fake_api = start_fake_api(FULL_ANSWERS)
    app = open_page("alerts")
    app.text_area[0].input("Vu dans la presse")
    app = click(app, button_label)

    assert not app.exception
    sent_verdict = next(r for r in fake_api.requests if r.method == "PATCH")
    assert sent_verdict.url.path == "/api/alerts/5"
    assert json.loads(sent_verdict.content) == {
        "status": expected_status,
        "analyst_note": "Vu dans la presse",
    }


def test_alerts_to_check_are_in_the_first_tab(start_fake_api):
    start_fake_api(FULL_ANSWERS)
    app = open_page("alerts")
    assert [tab.label for tab in app.tabs] == ["À vérifier (1)", "Confirmées (0)", "Rejetées (1)"]


def test_a_new_brief_is_requested_with_the_button(start_fake_api):
    fake_api = start_fake_api(FULL_ANSWERS)
    app = click(open_page("brief"), "Créer une note")
    assert not app.exception
    assert any(request.method == "POST" for request in fake_api.requests)


def test_the_history_shows_the_whole_bar_of_today(monkeypatch):
    figures = []
    monkeypatch.setattr(
        memory, "show_chart", lambda _title, _text, figure, _table: figures.append(figure)
    )
    monkeypatch.setattr(memory, "load_brand_colours", lambda: {"ChatGPT": "#000000"})
    memory._show_daily_mentions(FULL_ANSWERS["/mentions/history"], days=30)

    start, end = (datetime.fromisoformat(str(moment)) for moment in figures[0].layout.xaxis.range)
    assert end - start == timedelta(days=30)
    # Even just after midnight, the axis goes on until the end of the day.
    assert end > datetime.now() and (end.hour, end.minute) == (0, 0)
