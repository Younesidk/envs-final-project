"""The current time, always in UTC.

Posts arrive from every time zone. Storing everything in UTC avoids comparing an
hour in Algiers with an hour in Tokyo. The frontend converts to local time.
"""

from datetime import UTC, datetime


def now_utc() -> datetime:
    """Return the current date and time in UTC."""
    return datetime.now(UTC)
