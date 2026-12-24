"""Small helper for step 6: where a day begins, in UTC.

We compare dates with the limits of a day, instead of asking the database to
extract the day from a date. PostgreSQL would use its own time zone, and SQLite has
other functions. Comparing works the same everywhere, and uses the index.
"""

from datetime import UTC, date, datetime, time


def start_of_day(day: date) -> datetime:
    """Return midnight UTC, the first moment of the day."""
    return datetime.combine(day, time.min, tzinfo=UTC)
