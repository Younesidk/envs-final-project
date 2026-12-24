"""Writes numbers and dates in the language of the user.

French: 1 234,5 then 12,5 % then 24/12/2026 à 17:05.
English: 1,234.5 then 12.5% then 24/12/2026 at 17:05.
"""

from datetime import UTC, date, datetime
from zoneinfo import ZoneInfo

from frontend.components.language import is_english, say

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
    """Return a number with its separators: "1 234,5" in French, "1,234.5" in English."""
    english_text = f"{number:,.{decimals}f}"  # for example "1,234.5"
    if is_english():
        return english_text

    whole_part, _, decimal_part = english_text.partition(".")
    french_text = whole_part.replace(",", THIN_SPACE)
    if decimal_part:
        french_text += f",{decimal_part}"
    return french_text


def format_percent(percent: float) -> str:
    """Return a percentage with one decimal: "12,5 %" in French, "12.5%" in English."""
    number = format_number(percent, decimals=1)
    return say(f"{number}{NORMAL_SPACE}%", f"{number}%")


def format_count(count: int, singular: str, plural: str) -> str:
    """Return a number and its word: (3, "source", "sources") gives "3 sources".

    Zero is singular in French ("0 source") and plural in English ("0 sources").
    """
    is_singular = count == 1 or (count == 0 and not is_english())
    word = singular if is_singular else plural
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
    """Turn a time sent by the API into "24/12/2026 à 17:05" (or "at 17:05")."""
    return read_api_time(text).strftime(say("%d/%m/%Y à %H:%M", "%d/%m/%Y at %H:%M"))


def format_day(day: date) -> str:
    """Return a day as "24/12/2026"."""
    return day.strftime("%d/%m/%Y")


def format_elapsed_time(text: str) -> str:
    """Turn a time sent by the API into "il y a 5 min", or "5 min ago" in English."""
    elapsed = datetime.now(UTC) - read_api_time(text)
    minutes = int(elapsed.total_seconds() // SECONDS_PER_MINUTE)
    hours = minutes // MINUTES_PER_HOUR
    days = hours // HOURS_PER_DAY

    if minutes < 1:
        return say("à l'instant", "just now")
    if hours < 1:
        return say(f"il y a {minutes} min", f"{minutes} min ago")
    if days < 1:
        return say(f"il y a {hours} h", f"{hours} h ago")
    return say(
        f"il y a {format_count(days, 'jour', 'jours')}",
        f"{format_count(days, 'day', 'days')} ago",
    )
