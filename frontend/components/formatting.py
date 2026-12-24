"""Writes numbers and dates the French way: 1 234, 12,5 %, 24/12/2026 à 17:05."""

from datetime import UTC, date, datetime
from zoneinfo import ZoneInfo

# The API gives times in UTC. The app shows them in the time of the user.
LOCAL_TIMEZONE = ZoneInfo("Africa/Algiers")

# French typography puts a space between thousands and before "%". These two
# spaces are "non-breaking": a number is never cut at the end of a line.
THIN_SPACE = "\u202f"
NORMAL_SPACE = "\u00a0"

SECONDS_PER_MINUTE = 60
MINUTES_PER_HOUR = 60
HOURS_PER_DAY = 24


def format_number(number: float, decimals: int = 0) -> str:
    """Return a number with French separators: 1234.5 with 1 decimal gives "1 234,5"."""
    english_text = f"{number:,.{decimals}f}"  # for example "1,234.5"
    whole_part, _, decimal_part = english_text.partition(".")
    french_text = whole_part.replace(",", THIN_SPACE)
    if decimal_part:
        french_text += f",{decimal_part}"
    return french_text


def format_percent(percent: float) -> str:
    """Return a percentage with one decimal: 12.5 gives "12,5 %"."""
    return f"{format_number(percent, decimals=1)}{NORMAL_SPACE}%"


def format_count(count: int, singular: str, plural: str) -> str:
    """Return a number and its word: (3, "source", "sources") gives "3 sources".

    In French, zero is singular ("0 source").
    """
    word = singular if count < 2 else plural
    return f"{format_number(count)} {word}"


def keep_punctuation_attached(text: str) -> str:
    """Prevent a line break before "?", "!", ":" or ";", which French puts after a space."""
    for mark in "?!:;":
        text = text.replace(f" {mark}", f"{NORMAL_SPACE}{mark}")
    return text


def share_in_percent(part: float, total: float) -> float:
    """Return `part` as a percentage of `total`, and 0 when the total is 0."""
    if total == 0:
        return 0.0
    return 100 * part / total


def read_api_time(text: str) -> datetime:
    """Turn a time sent by the API into a local time.

    A time without a time zone is read as UTC, because the backend only stores UTC.
    """
    moment = datetime.fromisoformat(text)
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=UTC)
    return moment.astimezone(LOCAL_TIMEZONE)


def format_date_time(text: str) -> str:
    """Turn a time sent by the API into "24/12/2026 à 17:05"."""
    return read_api_time(text).strftime("%d/%m/%Y à %H:%M")


def format_day(day: date) -> str:
    """Return a day as "24/12/2026"."""
    return day.strftime("%d/%m/%Y")


def format_elapsed_time(text: str) -> str:
    """Turn a time sent by the API into "il y a 5 min", "il y a 3 h" or "il y a 2 jours"."""
    elapsed = datetime.now(UTC) - read_api_time(text)
    minutes = int(elapsed.total_seconds() // SECONDS_PER_MINUTE)
    hours = minutes // MINUTES_PER_HOUR
    days = hours // HOURS_PER_DAY

    if minutes < 1:
        return "à l'instant"
    if hours < 1:
        return f"il y a {minutes} min"
    if days < 1:
        return f"il y a {hours} h"
    return f"il y a {format_count(days, 'jour', 'jours')}"
