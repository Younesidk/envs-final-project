"""Tools shared by all tests: a temporary database and the real watch sheet."""

from collections.abc import Iterator
from pathlib import Path

import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker

from backend.core.settings import PROJECT_FOLDER
from backend.models import Base
from backend.pipelines.step1_define_needs import WatchSheet, load_watch_sheet


@pytest.fixture
def sessions(tmp_path: Path) -> Iterator[sessionmaker[Session]]:
    """A brand-new, empty SQLite database, thrown away after the test."""
    engine = create_engine(f"sqlite:///{tmp_path / 'test.db'}")

    # SQLite ignores foreign keys unless we ask, unlike PostgreSQL.
    @event.listens_for(engine, "connect")
    def turn_on_foreign_keys(connection, _record) -> None:
        connection.execute("PRAGMA foreign_keys=ON")

    Base.metadata.create_all(engine)
    yield sessionmaker(engine, expire_on_commit=False)
    engine.dispose()


@pytest.fixture
def sheet() -> WatchSheet:
    """The real watch sheet, so the tests also prove that it is valid."""
    return load_watch_sheet(PROJECT_FOLDER / "config" / "watch_sheet.yaml")
