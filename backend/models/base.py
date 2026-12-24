"""The common parent of all tables, and our date column type."""

from datetime import UTC, datetime

from sqlalchemy import DateTime, Dialect
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.types import TypeDecorator


class Base(DeclarativeBase):
    """Every table class inherits from this one."""


class UtcDateTime(TypeDecorator):
    """A date column that always gives back a UTC date.

    PostgreSQL remembers the time zone, but SQLite (used in the tests) forgets
    it. This small adapter makes both behave the same way.
    """

    impl = DateTime(timezone=True)
    cache_ok = True

    def process_bind_param(self, value: datetime | None, dialect: Dialect) -> datetime | None:
        """Convert to UTC before saving. Refuse a date without a time zone."""
        if value is None:
            return None
        if value.tzinfo is None:
            raise ValueError("This date has no time zone. Use now_utc() or add one.")
        return value.astimezone(UTC)

    def process_result_value(self, value: datetime | None, dialect: Dialect) -> datetime | None:
        """Give the date back in UTC after reading."""
        if value is None:
            return None
        if value.tzinfo is None:
            return value.replace(tzinfo=UTC)
        return value.astimezone(UTC)
