"""`/alerts`: read the alerts, and let a human judge them.

Course concept: a machine can only suspect something. A person confirms or
rejects it, to "respecter le sens de l'information" (Chapter 2, §3.1.4).
"""

from typing import Literal

from fastapi import APIRouter, HTTPException

from backend.controllers.dependencies import DatabaseSession
from backend.core.clock import now_utc
from backend.models import Alert
from backend.pipelines.step5_diffuse import list_alerts, show_alert
from backend.pipelines.step6_store import learn_from_verdict
from backend.schemas.alerts import AlertVerdict, AlertView

router = APIRouter(prefix="/alerts", tags=["Étape 5 : alertes"])


@router.get("")
def read_alerts(
    session: DatabaseSession,
    status: Literal["pending", "confirmed", "rejected"] | None = None,
) -> list[AlertView]:
    """Return the alerts and their evidence, newest first."""
    return list_alerts(session, status)


@router.patch("/{alert_id}")
def judge_alert(alert_id: int, verdict: AlertVerdict, session: DatabaseSession) -> AlertView:
    """Save the verdict of an analyst. A verdict can be changed later."""
    alert = session.get(Alert, alert_id)
    if alert is None:
        raise HTTPException(status_code=404, detail="Cette alerte n'existe pas.")

    alert.status = verdict.status
    alert.analyst_note = verdict.analyst_note
    alert.reviewed_at = now_utc()
    # The verdict also improves the next veille (step 6). Both are saved
    # together, so that one never exists without the other.
    learn_from_verdict(session, alert)
    session.commit()
    return show_alert(session, alert)
