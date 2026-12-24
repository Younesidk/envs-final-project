"""Connection to the database.

A *session* is one conversation with the database: we open it, read or write,
then close it. Always use it in a `with` block so that it closes itself:

    with session_factory() as session:
        items = session.scalars(select(Item)).all()
"""

from functools import lru_cache

from sqlalchemy import Engine, create_engine, func, select
from sqlalchemy.orm import Session, sessionmaker

from backend.core.settings import get_settings
from backend.models import Base

# "Something that creates a session when called."
SessionFactory = sessionmaker[Session]

# Any number works, as long as all our programs use the same one.
TABLE_CREATION_LOCK = 20261224


@lru_cache
def get_engine() -> Engine:
    """Return the single connection pool shared by the whole program."""
    # pool_pre_ping checks that a connection still works before using it, for
    # example after the database container was restarted.
    # hide_parameters keeps the values out of the error messages. Without it, a
    # failed INSERT would write the full text of the posts in the log.
    return create_engine(get_settings().database_url, pool_pre_ping=True, hide_parameters=True)


def get_session_factory() -> SessionFactory:
    """Return the function that opens database sessions."""
    # expire_on_commit=False lets us keep reading an object after saving it.
    return sessionmaker(get_engine(), expire_on_commit=False)


def create_tables() -> None:
    """Create the tables that do not exist yet. Existing data is not touched.

    `start.py` starts four programs that call this at the same moment. Two programs
    cannot create the same table: the second one would crash. So each one waits for
    its turn, thanks to a lock that PostgreSQL releases at the end of the block.
    """
    with get_engine().begin() as connection:
        connection.execute(select(func.pg_advisory_xact_lock(TABLE_CREATION_LOCK)))
        Base.metadata.create_all(connection)
