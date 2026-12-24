"""`GET /health`: does the application work, database included?"""

from fastapi import APIRouter
from sqlalchemy import text

from backend.controllers.dependencies import DatabaseSession

router = APIRouter(tags=["État de l'application"])


@router.get("/health")
def check_health(session: DatabaseSession) -> dict[str, str]:
    """Ask the database the simplest question possible.

    If it does not answer, `errors.py` turns the failure into a 503 answer.
    """
    session.execute(text("SELECT 1"))
    return {"status": "ok"}
