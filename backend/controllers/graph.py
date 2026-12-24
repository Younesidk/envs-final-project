"""`GET /graph`: who replies to whom, the directed graph of Chapter 3, §4.4."""

from typing import Annotated

from fastapi import APIRouter, Query

from backend.controllers.dependencies import DatabaseSession, StartOfPeriod
from backend.pipelines.step4_analyse import build_reply_graph
from backend.schemas.analysis import ReplyGraphView

router = APIRouter(tags=["Étape 4 : graphe des réponses"])


@router.get("/graph")
def read_reply_graph(
    session: DatabaseSession,
    since: StartOfPeriod,
    # Above a few hundred points, a drawing of the graph cannot be read any more.
    maximum_nodes: Annotated[int, Query(ge=1, le=300)] = 60,
) -> ReplyGraphView:
    """Return the most active authors and the replies between them."""
    return build_reply_graph(session, since, maximum_nodes)
