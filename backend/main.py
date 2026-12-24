"""Start of the API: create the FastAPI application and plug in the controllers.

MVC: this file connects the controllers (`backend/controllers/`) to the web. The
interactive documentation is on http://localhost:8000/docs.
"""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy.exc import SQLAlchemyError

from backend.controllers import api_router
from backend.controllers.dependencies import create_tables_once
from backend.controllers.errors import register_error_handlers
from backend.core.logging_setup import set_up_logging

logger = logging.getLogger(__name__)


@asynccontextmanager
async def prepare_application(_app: FastAPI) -> AsyncIterator[None]:
    """Run once when the API starts: get the logs and the tables ready."""
    set_up_logging()
    try:
        create_tables_once()
    except SQLAlchemyError as error:
        # Start anyway. The API then answers 503 with a clear message, which
        # helps more than a program that refuses to start.
        logger.error("The database is unreachable, the API starts without it: %s", error)
    yield


def create_app() -> FastAPI:
    """Build the application."""
    app = FastAPI(
        title="Veille numérique sur les assistants IA",
        description="API du projet d'Économie Numérique et Veille Stratégique.",
        lifespan=prepare_application,
    )
    app.include_router(api_router)
    register_error_handlers(app)
    return app


# The object that the web server looks for: `uvicorn backend.main:app`.
app = create_app()
