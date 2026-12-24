"""`GET /refinements`: how to improve the watch sheet (step 6 back to step 1)."""

from fastapi import APIRouter

from backend.controllers.dependencies import DatabaseSession
from backend.pipelines.step6_store import suggest_refinements
from backend.schemas.alerts import RefinementView

router = APIRouter(tags=["Étape 6 : amélioration de la veille"])


@router.get("/refinements")
def read_refinements(session: DatabaseSession) -> list[RefinementView]:
    """Return the suggestions learned from the verdicts of the analysts."""
    return suggest_refinements(session)
