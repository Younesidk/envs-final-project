"""Tests of the API client, without a network: a fake transport answers."""

import json

import httpx
import pytest

from frontend import api_client


@pytest.fixture
def sent_requests(monkeypatch):
    """Answer every request with `{"id": 1}`, and remember the requests."""
    requests = []

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, json={"id": 1})

    use_fake_api(monkeypatch, answer)
    return requests


def use_fake_api(monkeypatch, answer):
    client = httpx.Client(base_url="http://test/api", transport=httpx.MockTransport(answer))
    monkeypatch.setattr(api_client, "get_http_client", lambda: client)


@pytest.mark.parametrize(
    ("call", "expected_address"),
    [
        (lambda: api_client.get_watch_sheet(), "/api/watch-sheet"),
        (lambda: api_client.get_overview(24), "/api/mentions/overview?hours=24"),
        (
            lambda: api_client.get_timeline(6, 15),
            "/api/mentions/timeline?hours=6&slice_minutes=15",
        ),
        (lambda: api_client.get_share_of_voice(24), "/api/mentions/share-of-voice?hours=24"),
        (lambda: api_client.get_tone_by_brand(24), "/api/mentions/tone?hours=24"),
        (lambda: api_client.get_watch_types(24), "/api/mentions/watch-types?hours=24"),
        (lambda: api_client.get_history(30), "/api/mentions/history?days=30"),
        (lambda: api_client.get_source_credibility(24), "/api/sources/credibility?hours=24"),
        (lambda: api_client.get_trends(), "/api/trends?limit=30"),
        (lambda: api_client.get_reply_graph(24, 60), "/api/graph?hours=24&maximum_nodes=60"),
        (lambda: api_client.get_alerts(), "/api/alerts"),
        (lambda: api_client.get_refinements(), "/api/refinements"),
        (lambda: api_client.get_briefs(), "/api/briefs"),
        (lambda: api_client.get_brief_pdf(4), "/api/briefs/4/pdf"),
    ],
)
def test_each_function_asks_for_the_route_of_the_contract(sent_requests, call, expected_address):
    call()
    assert sent_requests[0].method == "GET"
    assert sent_requests[0].url.raw_path.decode() == expected_address


def test_filters_left_empty_are_not_sent(sent_requests):
    api_client.get_items(24, brand="Claude", limit=20, offset=40)
    assert dict(sent_requests[0].url.params) == {
        "hours": "24",
        "brand": "Claude",
        "limit": "20",
        "offset": "40",
    }


def test_a_verdict_is_sent_with_its_note(sent_requests):
    api_client.send_alert_verdict(7, "rejected", "Publicité")
    assert sent_requests[0].method == "PATCH"
    assert sent_requests[0].url.path == "/api/alerts/7"
    assert json.loads(sent_requests[0].content) == {
        "status": "rejected",
        "analyst_note": "Publicité",
    }


def test_creating_a_brief_sends_the_period(sent_requests):
    api_client.create_brief(168)
    assert sent_requests[0].method == "POST"
    assert json.loads(sent_requests[0].content) == {"hours": 168}


def test_a_stopped_api_raises_api_unavailable(monkeypatch):
    def refuse_connection(request):
        raise httpx.ConnectError("connection refused")

    use_fake_api(monkeypatch, refuse_connection)
    with pytest.raises(api_client.ApiUnavailableError):
        api_client.get_watch_sheet()


def test_a_slow_api_raises_api_unavailable(monkeypatch):
    def answer_too_late(request):
        raise httpx.ReadTimeout("too slow")

    use_fake_api(monkeypatch, answer_too_late)
    with pytest.raises(api_client.ApiUnavailableError):
        api_client.get_watch_sheet()


def test_the_explanation_of_the_api_is_kept_for_the_user(monkeypatch):
    answer = {"detail": "Ce brief n'existe pas."}
    use_fake_api(monkeypatch, lambda request: httpx.Response(404, json=answer))
    with pytest.raises(api_client.ApiRefusedRequestError) as raised:
        api_client.get_brief_pdf(99)
    assert raised.value.status_code == 404
    assert raised.value.french_message == "Ce brief n'existe pas."


def test_a_crash_without_explanation_is_still_an_api_error(monkeypatch):
    use_fake_api(monkeypatch, lambda request: httpx.Response(500, text="Internal Server Error"))
    with pytest.raises(api_client.ApiRefusedRequestError) as raised:
        api_client.get_watch_sheet()
    assert raised.value.french_message is None
