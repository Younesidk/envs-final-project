"""Write numbers, dates and plurals the French way.

Pipeline: step 5, *diffuser l'information* (Chapter 2, §3.1.5). A brief full of
"1 alertes" or "3.5" would look careless, and nobody trusts a careless brief.
"""

from datetime import datetime
from zoneinfo import ZoneInfo

# The database works in UTC, but people read the time on the clock of their city.
# Same choice as in the frontend.
LOCAL_TIMEZONE = ZoneInfo("Africa/Algiers")

# French writes 12 345 with a thin space that never breaks at the end of a line.
THIN_SPACE = "\u202f"
# The same idea, with a normal width: it goes before : ; ? ! % and inside « ».
UNBREAKABLE_SPACE = "\u00a0"


def format_number(number: int) -> str:
    """Write a whole number: 12345 gives "12 345"."""
    return f"{number:,}".replace(",", THIN_SPACE)


def format_decimal(number: float) -> str:
    """Write a number with one decimal and a comma: 3.52 gives "3,5"."""
    return f"{number:.1f}".replace(".", ",")


def format_percent(part: int, total: int) -> str:
    """Write a part of a total as a whole percentage: (1, 4) gives "25 %"."""
    return f"{round(100 * part / total)} %"


def count_with_noun(count: int, singular: str, plural: str) -> str:
    """Write a count and its noun: (1, "alerte", "alertes") gives "1 alerte".

    In French the plural starts at 2, so zero is singular: "0 alerte".
    """
    noun = plural if count >= 2 else singular
    return f"{format_number(count)} {noun}"


def format_moment(moment: datetime) -> str:
    """Write a date and time in local time: "24/12/2026 à 14 h 05"."""
    local_moment = moment.astimezone(LOCAL_TIMEZONE)
    return f"{local_moment:%d/%m/%Y} à {local_moment:%H} h {local_moment:%M}"


def format_day(moment: datetime) -> str:
    """Write a date, on the local calendar: "24/12/2026"."""
    return f"{moment.astimezone(LOCAL_TIMEZONE):%d/%m/%Y}"


def join_with_and(names: list[str]) -> str:
    """Write a list of names: "ChatGPT, Claude et Grok"."""
    if len(names) <= 1:
        return "".join(names)
    return f"{', '.join(names[:-1])} et {names[-1]}"


def keep_punctuation_with_its_word(text: str) -> str:
    """Stop a line from starting with a lonely ":" or "%" when the text is printed."""
    for mark in [":", ";", "?", "!", "%", "»"]:
        text = text.replace(f" {mark}", f"{UNBREAKABLE_SPACE}{mark}")
    return text.replace("« ", f"«{UNBREAKABLE_SPACE}")
