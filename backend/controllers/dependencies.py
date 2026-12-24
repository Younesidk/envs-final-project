"""What the controllers need: the database, the watch sheet and the period.

MVC: shared by all controllers. FastAPI reads the type of a parameter, such as
`session: DatabaseSession`, calls the function named in `Depends` and passes the
result. The tests replace these functions with a temporary database.
"""

from collections.abc import Iterator
from datetime import datetime, timedelta
from functools import lru_cache
from typing import Annotated

from fastapi import Depends, Query
from sqlalchemy.orm import Session

from backend.core.clock import now_utc
from backend.core.database import SessionFactory, create_tables, get_session_factory
from backend.core.settings import get_settings
from backend.pipelines.step1_define_needs import WatchSheet, load_watch_sheet

# The same limit as in `BriefRequest`: 30 days, the time we keep the raw items.
MAXIMUM_HOURS = 720


@lru_cache
def create_tables_once() -> None:
    """Create the missing tables the first time the database answers.

    `lru_cache` remembers a success but not a failure. So if the database was
    down when the API started, the next request simply tries again.
    """
    create_tables()


def get_sessions() -> SessionFactory:
    """Return the function that opens database sessions."""
    create_tables_once()
    return get_session_factory()


def get_session(sessions: Annotated[SessionFactory, Depends(get_sessions)]) -> Iterator[Session]:
    """Open a session for one request, and close it after the answer."""
    with sessions() as session:
        yield session


@lru_cache
def get_watch_sheet() -> WatchSheet:
    """Return the watch sheet. It is read once: restart the API after changing it."""
    return load_watch_sheet(get_settings().watch_sheet_path)


def get_start_of_period(
    hours: Annotated[
        int, Query(ge=1, le=MAXIMUM_HOURS, description="Nombre d'heures à observer, jusqu'à 720.")
    ] = 24,
) -> datetime:
    """Turn the `hours` of the request into the date where the period starts."""
    return now_utc() - timedelta(hours=hours)


# Short names for the controllers.
DatabaseSessions = Annotated[SessionFactory, Depends(get_sessions)]
DatabaseSession = Annotated[Session, Depends(get_session)]
CurrentWatchSheet = Annotated[WatchSheet, Depends(get_watch_sheet)]
StartOfPeriod = Annotated[datetime, Depends(get_start_of_period)]
