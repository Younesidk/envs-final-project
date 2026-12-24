"""Tests of the French formatting of numbers and dates."""

from datetime import UTC, date, datetime, timedelta

import pytest

from frontend.components.formatting import (
    format_count,
    format_date_time,
    format_day,
    format_elapsed_time,
    format_number,
    format_percent,
    keep_punctuation_attached,
    share_in_percent,
)


def with_normal_spaces(text: str) -> str:
    """Replace the special French spaces, to keep the expected values readable."""
    return text.replace("\u202f", " ").replace("\u00a0", " ")


def test_thousands_are_separated_by_a_space():
    assert with_normal_spaces(format_number(1234567)) == "1 234 567"


def test_decimals_are_written_after_a_comma():
    assert with_normal_spaces(format_number(1234.56, decimals=1)) == "1 234,6"


def test_a_percentage_has_a_comma_and_a_space():
    assert with_normal_spaces(format_percent(12.5)) == "12,5 %"


@pytest.mark.parametrize(
    ("count", "expected"), [(0, "0 source"), (1, "1 source"), (2, "2 sources")]
)
def test_zero_and_one_are_singular_in_french(count, expected):
    assert format_count(count, "source", "sources") == expected


def test_a_question_mark_never_starts_a_line():
    assert keep_punctuation_attached("Pourquoi ?") == "Pourquoi\u00a0?"


def test_a_share_of_nothing_is_zero():
    assert share_in_percent(3, 0) == 0


def test_a_utc_time_is_shown_in_algiers_time():
    assert format_date_time("2026-12-24T16:05:00Z") == "24/12/2026 à 17:05"


def test_a_time_without_time_zone_is_read_as_utc():
    assert format_date_time("2026-12-24T16:05:00") == "24/12/2026 à 17:05"


def test_a_day_is_written_day_first():
    assert format_day(date(2026, 12, 4)) == "04/12/2026"


@pytest.mark.parametrize(
    ("elapsed", "expected"),
    [
        (timedelta(seconds=20), "à l'instant"),
        (timedelta(minutes=5, seconds=10), "il y a 5 min"),
        (timedelta(hours=3, minutes=10), "il y a 3 h"),
        (timedelta(days=1, hours=2), "il y a 1 jour"),
        (timedelta(days=2, hours=1), "il y a 2 jours"),
    ],
)
def test_elapsed_time_uses_the_largest_unit(elapsed, expected):
    moment = datetime.now(UTC) - elapsed
    assert format_elapsed_time(moment.isoformat()) == expected
