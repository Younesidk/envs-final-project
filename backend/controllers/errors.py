"""Turn errors into short French messages, instead of technical ones.

MVC: shared by all controllers. Every error answer has the same shape:
`{"detail": "one French sentence"}`, so the frontend can display it directly.
"""

import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import DataError, InterfaceError, OperationalError

logger = logging.getLogger(__name__)

DATABASE_UNREACHABLE_MESSAGE = (
    "La base de données est injoignable. Vérifiez que Docker est lancé, puis réessayez."
)

UNUSABLE_VALUE_MESSAGE = (
    "Requête invalide : une valeur est trop grande ou contient un caractère interdit."
)


def register_error_handlers(app: FastAPI) -> None:
    """Tell the application how to answer when something goes wrong."""
    app.add_exception_handler(RequestValidationError, answer_invalid_request)
    # The two errors raised when the connection to the database fails or breaks.
    app.add_exception_handler(OperationalError, answer_database_unreachable)
    app.add_exception_handler(InterfaceError, answer_database_unreachable)
    app.add_exception_handler(DataError, answer_unusable_value)


def answer_invalid_request(_request: Request, error: RequestValidationError) -> JSONResponse:
    """Answer 422 and name the parameters to correct."""
    # The location of an error is a path such as ("query", "hours"). The last
    # part is the name that the caller knows.
    names = sorted({str(problem["loc"][-1]) for problem in error.errors()})
    message = f"Requête invalide. Valeur à corriger : {', '.join(names)}."
    return JSONResponse(status_code=422, content={"detail": message})


def answer_unusable_value(_request: Request, error: DataError) -> JSONResponse:
    """Answer 422: the shape is right, but the database cannot use one of the values.

    Examples: a number with 20 digits, or a text with the invisible character U+0000.
    """
    logger.warning("The database refused a value: %s", error.orig)
    return JSONResponse(status_code=422, content={"detail": UNUSABLE_VALUE_MESSAGE})


def answer_database_unreachable(_request: Request, error: Exception) -> JSONResponse:
    """Answer 503: the API works, but not the database behind it."""
    logger.error("The database is unreachable: %s", error)
    return JSONResponse(status_code=503, content={"detail": DATABASE_UNREACHABLE_MESSAGE})
