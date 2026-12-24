"""Asks the API for data: one small function per route.

This is the only file of the frontend that uses the network. The pages call these
functions and receive plain dictionaries and lists. The exact content of each
answer is described in `backend/schemas/`, under the name given in each docstring.

When something goes wrong, these functions raise an `ApiError`. They never return
invented data (rule number 3 in AGENTS.md).
"""

from functools import lru_cache
from typing import Any

import httpx

from frontend.settings import get_frontend_settings

JsonObject = dict[str, Any]

ANSWER_TIMEOUT_SECONDS = 10
# Writing a brief reads many items, so it may take longer than the other requests.
BRIEF_TIMEOUT_SECONDS = 60


class ApiError(Exception):
    """Any problem while talking to the API."""


class ApiUnavailableError(ApiError):
    """The API did not answer: it is probably not started."""


class ApiRefusedRequestError(ApiError):
    """The API answered with an error code, for example 404 or 503.

    `french_message` is the sentence sent by the API for the user. It is `None` when
    the API crashed before it could explain the problem.
    """

    def __init__(self, status_code: int, french_message: str | None) -> None:
        super().__init__(f"The API answered with the error code {status_code}")
        self.status_code = status_code
        self.french_message = french_message


# ── Step 1: the watch sheet ──────────────────────────────────────────────────


def get_watch_sheet() -> JsonObject:
    """Return the research plan: question, brands, sources (`WatchSheetView`)."""
    return _get("/watch-sheet")


# ── Steps 2 and 3: the collected items ───────────────────────────────────────


def get_items(
    hours: int,
    brand: str | None = None,
    source_type: str | None = None,
    tone: str | None = None,
    watch_type: str | None = None,
    search: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> JsonObject:
    """Return one page of items, newest first (`ItemPageView`).

    A filter left to `None` is not applied. `offset` is the number of items to skip.
    """
    return _get(
        "/items",
        hours=hours,
        brand=brand,
        source_type=source_type,
        tone=tone,
        watch_type=watch_type,
        search=search,
        limit=limit,
        offset=offset,
    )


# ── Step 4: the analysis ─────────────────────────────────────────────────────


def get_overview(hours: int) -> JsonObject:
    """Return the key figures of the first page (`OverviewView`)."""
    return _get("/mentions/overview", hours=hours)


def get_timeline(hours: int, slice_minutes: int) -> list[JsonObject]:
    """Return the mentions of each brand per slice of time (`TimelinePoint`)."""
    return _get("/mentions/timeline", hours=hours, slice_minutes=slice_minutes)


def get_share_of_voice(hours: int) -> list[JsonObject]:
    """Return the *part de voix* of each brand (`ShareOfVoiceView`)."""
    return _get("/mentions/share-of-voice", hours=hours)


def get_tone_by_brand(hours: int) -> list[JsonObject]:
    """Return the tone of the items about each brand (`BrandToneView`)."""
    return _get("/mentions/tone", hours=hours)


def get_watch_types(hours: int) -> list[JsonObject]:
    """Return the number of items per *type de veille* (`WatchTypeCountView`)."""
    return _get("/mentions/watch-types", hours=hours)


def get_source_credibility(hours: int) -> list[JsonObject]:
    """Return the marks of each source (`SourceCredibilityView`)."""
    return _get("/sources/credibility", hours=hours)


def get_trends(limit: int = 30) -> list[JsonObject]:
    """Return the rising terms, strongest rise first (`TermTrendView`)."""
    return _get("/trends", limit=limit)


def get_reply_graph(hours: int, maximum_nodes: int) -> JsonObject:
    """Return who replies to whom (`ReplyGraphView`)."""
    return _get("/graph", hours=hours, maximum_nodes=maximum_nodes)


# ── Step 5: alerts and briefs ────────────────────────────────────────────────


def get_alerts() -> list[JsonObject]:
    """Return all alerts, newest first (`AlertView`)."""
    return _get("/alerts")


def send_alert_verdict(alert_id: int, status: str, analyst_note: str | None) -> JsonObject:
    """Save the decision of the analyst: "confirmed" or "rejected" (`AlertView`)."""
    verdict = {"status": status, "analyst_note": analyst_note}
    return _send_request("PATCH", f"/alerts/{alert_id}", json=verdict).json()


def create_brief(hours: int) -> JsonObject:
    """Ask for a new *note de synthèse* about the last `hours` hours (`BriefView`)."""
    request = {"hours": hours}
    return _send_request("POST", "/briefs", json=request, timeout=BRIEF_TIMEOUT_SECONDS).json()


def get_briefs() -> list[JsonObject]:
    """Return the briefs already written, newest first (`BriefView`)."""
    return _get("/briefs")


def get_brief_pdf(brief_id: int) -> bytes:
    """Return the content of the PDF file of one brief."""
    return _send_request("GET", f"/briefs/{brief_id}/pdf").content


# ── Step 6: memory, and the way back to step 1 ───────────────────────────────


def get_history(days: int) -> list[JsonObject]:
    """Return the archived totals per day, brand and source type (`DailyIndicatorView`)."""
    return _get("/mentions/history", days=days)


def get_refinements() -> list[JsonObject]:
    """Return the suggestions to improve the watch sheet (`RefinementView`)."""
    return _get("/refinements")


# ── How a request is sent ────────────────────────────────────────────────────


@lru_cache
def get_http_client() -> httpx.Client:
    """Return the connection to the API, opened once and then reused.

    The tests replace this function to answer without a network.
    """
    # On Windows, "localhost" is first tried as an IPv6 address. The API does not
    # listen there, and Windows waits 2 seconds before trying IPv4. Giving the
    # IPv4 address directly avoids that pause on every page.
    api_url = get_frontend_settings().api_url.replace("//localhost", "//127.0.0.1")
    return httpx.Client(base_url=f"{api_url}/api", timeout=ANSWER_TIMEOUT_SECONDS)


def _get(route: str, **parameters: str | int | None) -> Any:  # noqa: ANN401
    """Send a GET request and return the decoded JSON (an object or a list)."""
    given_parameters = {name: value for name, value in parameters.items() if value is not None}
    return _send_request("GET", route, params=given_parameters).json()


def _send_request(method: str, route: str, **options: Any) -> httpx.Response:  # noqa: ANN401
    """Send one request, and turn every failure into an `ApiError`."""
    try:
        response = get_http_client().request(method, route, **options)
    except httpx.TransportError as error:
        raise ApiUnavailableError(str(error)) from error

    if response.is_error:
        raise ApiRefusedRequestError(response.status_code, _read_error_message(response))
    return response


def _read_error_message(response: httpx.Response) -> str | None:
    """Return the `detail` of an error answer, `{"detail": "one French sentence"}`."""
    try:
        return response.json()["detail"]
    except (ValueError, KeyError, TypeError):
        return None  # Not the usual shape: probably a crash of the API.
