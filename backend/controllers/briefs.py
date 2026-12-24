"""`/briefs`: create a brief, list the briefs, and download one to print it."""

from fastapi import APIRouter, HTTPException, Response
from sqlalchemy import select

from backend.controllers.dependencies import CurrentWatchSheet, DatabaseSession, DatabaseSessions
from backend.models import Brief
from backend.pipelines.step5_diffuse import DiffusePipeline, render_brief_as_pdf
from backend.schemas.briefs import BriefRequest, BriefView

router = APIRouter(prefix="/briefs", tags=["Étape 5 : briefs"])


@router.post("", status_code=201)
def create_brief(
    request: BriefRequest, sessions: DatabaseSessions, sheet: CurrentWatchSheet
) -> BriefView:
    """Write and save a brief about the last hours."""
    brief = DiffusePipeline(sessions, sheet).run(request.hours)
    return BriefView.model_validate(brief, from_attributes=True)


@router.get("")
def read_briefs(session: DatabaseSession) -> list[BriefView]:
    """Return all the saved briefs, newest first."""
    briefs = session.scalars(select(Brief).order_by(Brief.created_at.desc(), Brief.id.desc()))
    return [BriefView.model_validate(brief, from_attributes=True) for brief in briefs]


@router.get("/{brief_id}/pdf", response_class=Response)
def download_brief(brief_id: int, session: DatabaseSession) -> Response:
    """Return the printable version of a brief."""
    brief = session.get(Brief, brief_id)
    if brief is None:
        raise HTTPException(status_code=404, detail="Cette note de synthèse n'existe pas.")

    return Response(
        content=render_brief_as_pdf(brief),
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="brief-{brief.id}.pdf"'},
    )
