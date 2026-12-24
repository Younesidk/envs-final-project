"""Controllers (the C of MVC): receive an HTTP request, call a function, answer."""

from fastapi import APIRouter

from backend.controllers import (
    alerts,
    briefs,
    graph,
    health,
    items,
    mentions,
    refinements,
    trends,
    watch_sheet,
)

# All the routes of the API, gathered behind the common prefix /api.
api_router = APIRouter(prefix="/api")
api_router.include_router(health.router)
api_router.include_router(watch_sheet.router)
api_router.include_router(mentions.router)
api_router.include_router(items.router)
api_router.include_router(trends.router)
api_router.include_router(graph.router)
api_router.include_router(alerts.router)
api_router.include_router(refinements.router)
api_router.include_router(briefs.router)

__all__ = ["api_router"]
