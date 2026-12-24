"""Show the alerts together with the items that prove them.

Pipeline: step 5, *diffuser l'information* (Chapter 2, §3.1.5). An analyst can
judge an alert only by reading its evidence, so the two always travel together.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.models import Alert, Item
from backend.pipelines.step5_diffuse.item_views import show_item
from backend.schemas.alerts import AlertView


def list_alerts(session: Session, status: str | None = None) -> list[AlertView]:
    """Return the alerts, newest first. Give a `status` to keep only that one."""
    query = select(Alert).order_by(Alert.created_at.desc(), Alert.id.desc())
    if status is not None:
        query = query.where(Alert.status == status)
    return _add_evidence(session, list(session.scalars(query)))


def show_alert(session: Session, alert: Alert) -> AlertView:
    """Return one alert with its evidence."""
    return _add_evidence(session, [alert])[0]


def _add_evidence(session: Session, alerts: list[Alert]) -> list[AlertView]:
    # Read the evidence of all the alerts at once: one query per alert would
    # become slow with a long list.
    evidence_ids = {item_id for alert in alerts for item_id in alert.evidence_item_ids}
    items = session.scalars(select(Item).where(Item.id.in_(evidence_ids)))
    items_by_id = {item.id: item for item in items}
    return [_build_view(alert, items_by_id) for alert in alerts]


def _build_view(alert: Alert, items_by_id: dict[int, Item]) -> AlertView:
    """Combine an alert and its items. Items that have expired are simply absent."""
    evidence = [
        show_item(items_by_id[item_id])
        for item_id in alert.evidence_item_ids
        if item_id in items_by_id
    ]
    return AlertView(
        id=alert.id,
        kind=alert.kind,
        subject=alert.subject,
        message=alert.message,
        created_at=alert.created_at,
        status=alert.status,
        analyst_note=alert.analyst_note,
        reviewed_at=alert.reviewed_at,
        evidence=evidence,
    )
