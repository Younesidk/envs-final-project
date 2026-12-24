"""Tests of the HTTP API: every route, and the readable errors."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.exc import DataError
from sqlalchemy.orm import sessionmaker

from backend import main
from backend.controllers import dependencies
from backend.core.clock import now_utc
from backend.main import create_app
from backend.models import Alert, DailyIndicator, IgnoredTerm
from tests.test_step5_examples import make_alert, make_article, make_item, make_trend, save


def create_client(sessions, sheet) -> TestClient:
    """Return a client of the API that uses the given database.

    Without `with`, the client does not run the start-up code, which would look
    for the real database.
    """
    app = create_app()
    app.dependency_overrides[dependencies.get_sessions] = lambda: sessions
    app.dependency_overrides[dependencies.get_watch_sheet] = lambda: sheet
    return TestClient(app)


@pytest.fixture
def client(sessions, sheet):
    return create_client(sessions, sheet)


@pytest.fixture
def client_without_database(tmp_path, sheet):
    """An API whose database file is in a folder that does not exist."""
    engine = create_engine(f"sqlite:///{tmp_path / 'missing_folder' / 'test.db'}")
    return create_client(sessionmaker(engine), sheet)


# ── Reading ──────────────────────────────────────────────────────────────────


def test_health_is_ok_when_the_database_answers(client):
    answer = client.get("/api/health")
    assert (answer.status_code, answer.json()) == (200, {"status": "ok"})


def test_the_watch_sheet_lists_its_brands_and_sources(client, sheet):
    answer = client.get("/api/watch-sheet").json()
    assert answer["question"] == sheet.question
    assert answer["budget"] == sheet.constraints.budget
    assert "Claude" in answer["brands"]
    assert answer["sources"][0]["source_type"] == "informal"
    assert len(answer["sources"]) == 1 + len(sheet.press_feeds)


def test_the_watch_sheet_also_has_its_texts_in_english(client, sheet):
    answer = client.get("/api/watch-sheet").json()
    assert answer["english"]["question"] == sheet.english.question


def test_a_watch_sheet_without_english_texts_is_still_valid(client, sheet, monkeypatch):
    monkeypatch.setattr(sheet, "english", None)
    assert client.get("/api/watch-sheet").json()["english"] is None


def test_the_overview_counts_only_the_requested_hours(client, sessions):
    save(sessions, make_item(minutes_ago=30), make_item(minutes_ago=90))
    assert client.get("/api/mentions/overview?hours=1").json()["item_count"] == 1
    assert client.get("/api/mentions/overview").json()["item_count"] == 2


def test_the_timeline_uses_the_requested_slices(client, sessions):
    save(sessions, make_item(["Claude"]))
    points = client.get("/api/mentions/timeline?slice_minutes=15").json()
    assert (points[0]["brand"], points[0]["mention_count"]) == ("Claude", 1)
    # A UTC date ends with Z, so the frontend can convert it to local time.
    assert points[0]["slice_start"].endswith("Z")


def test_the_figures_by_brand_and_by_type_are_available(client, sessions):
    save(sessions, make_item(["Claude"], tone="negative", watch_type="commerciale"))
    share = client.get("/api/mentions/share-of-voice").json()[0]
    tones = client.get("/api/mentions/tone").json()
    watch_type = client.get("/api/mentions/watch-types").json()[0]
    assert share == {"brand": "Claude", "mention_count": 1, "share_percent": 100.0}
    assert [tone["brand"] for tone in tones if tone["negative_count"] == 1] == ["Claude"]
    assert watch_type == {"watch_type": "commerciale", "item_count": 1}


def test_the_history_gives_the_archived_days(client, sessions):
    archived_day = DailyIndicator(
        day=now_utc().date(),
        brand="Grok",
        source_type="formal",
        mention_count=4,
        positive_count=1,
        neutral_count=2,
        negative_count=1,
    )
    save(sessions, archived_day)
    assert client.get("/api/mentions/history?days=7").json()[0]["mention_count"] == 4


def test_items_can_be_filtered_and_paged(client, sessions):
    save(sessions, make_article(["Claude"]), make_item(["Claude"]), make_item(["Grok"]))
    page = client.get("/api/items?brand=Claude&limit=1").json()
    assert (page["total"], len(page["items"])) == (2, 1)
    assert client.get("/api/items?source_type=formal").json()["total"] == 1


def test_the_credibility_of_sources_is_available(client, sessions):
    save(sessions, make_article(credibility=80))
    source = client.get("/api/sources/credibility").json()[0]
    assert (source["source_name"], source["credibility"]) == ("Numerama", 80.0)


def test_trends_start_with_the_strongest_rise(client, sessions):
    save(sessions, make_trend("petit", rising_ratio=2.0), make_trend("grand", rising_ratio=9.0))
    trends = client.get("/api/trends?limit=1").json()
    assert [trend["term"] for trend in trends] == ["grand"]


def test_the_graph_shows_who_replies_to_whom(client, sessions):
    save(sessions, make_item(author_code="alice", reply_to_author_code="bob"))
    graph = client.get("/api/graph").json()
    assert (graph["order_n"], graph["size_m"]) == (2, 1)
    assert graph["arcs"] == [{"source": "alice", "target": "bob", "reply_count": 1}]


# ── Alerts and the feedback loop ─────────────────────────────────────────────


def test_alerts_can_be_filtered_by_status(client, sessions):
    save(sessions, make_alert(subject="a"), make_alert(subject="b", status="confirmed"))
    alerts = client.get("/api/alerts?status=confirmed").json()
    assert [alert["subject"] for alert in alerts] == ["b"]
    assert len(client.get("/api/alerts").json()) == 2


def test_a_verdict_is_saved_and_teaches_the_next_veille(client, sessions):
    item = make_item()
    save(sessions, item)
    alert = make_alert(evidence_item_ids=[item.id])
    save(sessions, alert)

    verdict = {"status": "rejected", "analyst_note": "Simple publicité"}
    answer = client.patch(f"/api/alerts/{alert.id}", json=verdict)

    assert answer.status_code == 200
    assert answer.json()["evidence"][0]["id"] == item.id
    with sessions() as session:
        saved_alert = session.get(Alert, alert.id)
        assert (saved_alert.status, saved_alert.analyst_note) == ("rejected", "Simple publicité")
        assert saved_alert.reviewed_at is not None
        assert session.get(IgnoredTerm, alert.subject) is not None
    assert client.get("/api/refinements").json()[0]["action"] == "ignore_term"


def test_judging_an_unknown_alert_gives_404(client):
    answer = client.patch("/api/alerts/999", json={"status": "confirmed"})
    assert (answer.status_code, answer.json()) == (404, {"detail": "Cette alerte n'existe pas."})


# ── Briefs ───────────────────────────────────────────────────────────────────


def test_a_brief_can_be_created_listed_and_downloaded(client):
    created = client.post("/api/briefs", json={"hours": 48})
    assert created.status_code == 201
    client.post("/api/briefs", json={})

    briefs = client.get("/api/briefs").json()
    assert briefs[1] == created.json()

    pdf = client.get(f"/api/briefs/{briefs[1]['id']}/pdf")
    assert pdf.headers["content-type"] == "application/pdf"
    assert pdf.content.startswith(b"%PDF")


def test_downloading_an_unknown_brief_gives_404(client):
    answer = client.get("/api/briefs/999/pdf")
    assert answer.status_code == 404
    assert answer.json() == {"detail": "Cette note de synthèse n'existe pas."}


# ── Errors ───────────────────────────────────────────────────────────────────


@pytest.mark.parametrize(
    ("route", "wrong_parameter"),
    [
        ("/api/mentions/overview?hours=0", "hours"),
        ("/api/mentions/overview?hours=721", "hours"),
        ("/api/mentions/timeline?slice_minutes=0", "slice_minutes"),
        ("/api/mentions/history?days=0", "days"),
        ("/api/items?tone=furious", "tone"),
        ("/api/items?source_type=rumour", "source_type"),
        ("/api/items?limit=1000", "limit"),
        ("/api/items?offset=-1", "offset"),
        ("/api/trends?limit=0", "limit"),
        ("/api/graph?maximum_nodes=0", "maximum_nodes"),
        ("/api/alerts?status=maybe", "status"),
    ],
)
def test_a_wrong_parameter_is_named_in_the_answer(client, route, wrong_parameter):
    answer = client.get(route)
    assert answer.status_code == 422
    assert answer.json()["detail"] == f"Requête invalide. Valeur à corriger : {wrong_parameter}."


def test_a_wrong_verdict_or_brief_request_is_refused(client):
    assert client.patch("/api/alerts/1", json={"status": "pending"}).status_code == 422
    assert client.post("/api/briefs", json={"hours": 721}).status_code == 422


@pytest.mark.parametrize("route", ["/api/health", "/api/items", "/api/alerts", "/api/briefs"])
def test_an_unreachable_database_gives_a_clear_503(client_without_database, route):
    answer = client_without_database.get(route)
    assert answer.status_code == 503
    assert "base de données est injoignable" in answer.json()["detail"]


def test_a_value_refused_by_the_database_gives_a_clear_422(client):
    class DemandingSession:
        """Refuses everything, as PostgreSQL does with the character U+0000."""

        def execute(self, _query):
            raise DataError("SELECT", None, Exception("cannot contain NUL"))

    client.app.dependency_overrides[dependencies.get_session] = DemandingSession
    answer = client.get("/api/health")
    assert answer.status_code == 422
    assert answer.json()["detail"].startswith("Requête invalide")


def test_the_api_starts_without_its_database_then_recovers(monkeypatch, sessions):
    database_is_down = True

    def create_tables() -> None:
        if database_is_down:
            # Any query on a missing folder raises the same error as a dead server.
            create_engine("sqlite:///missing_folder/test.db").connect()

    monkeypatch.setattr(dependencies, "create_tables", create_tables)
    monkeypatch.setattr(dependencies, "get_session_factory", lambda: sessions)
    dependencies.create_tables_once.cache_clear()

    # `with` runs the start-up code, exactly like the real server.
    with TestClient(main.create_app()) as client:
        assert client.get("/api/health").status_code == 503
        database_is_down = False
        assert client.get("/api/health").status_code == 200
    dependencies.create_tables_once.cache_clear()
