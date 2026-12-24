"""Page "Alertes": a human confirms or rejects what the app has noticed.

Course: step 5, *diffuser l'information*, and the way back to step 1. The process
is a cycle: each verdict helps to refine the watch sheet.
"""

import streamlit as st

from frontend import api_client
from frontend.api_client import JsonObject
from frontend.components.formatting import format_count, format_date_time
from frontend.components.labels import ALERT_KIND_LABELS, ALERT_STATUS_LABELS
from frontend.components.messages import friendly_api_errors
from frontend.components.publication_card import show_publication
from frontend.components.untrusted_text import show_untrusted_list, show_untrusted_title

TAB_TITLES = {
    "pending": "À vérifier",
    "confirmed": "Confirmées",
    "rejected": "Rejetées",
}

EMPTY_TAB_MESSAGES = {
    "pending": "Aucune alerte à vérifier pour le moment.",
    "confirmed": "Aucune alerte confirmée pour le moment.",
    "rejected": "Aucune alerte rejetée pour le moment.",
}

REFINEMENT_ACTIONS = {
    "add_keyword": "Mot-clé à ajouter",
    "ignore_term": "Terme ignoré",
}


def show() -> None:
    """Draw the page."""
    st.title("Alertes")
    st.write(
        "L'application signale, l'analyste décide. Lisez les publications qui justifient "
        "l'alerte, puis confirmez-la ou rejetez-la."
    )
    with friendly_api_errors():
        _show_alerts_by_status(api_client.get_alerts())
        _show_refinements(api_client.get_refinements())


def _show_alerts_by_status(alerts: list[JsonObject]) -> None:
    """Draw one tab per status. "À vérifier" is first: it is the work to do."""
    alerts_by_status = {}
    for status in TAB_TITLES:
        alerts_by_status[status] = [alert for alert in alerts if alert["status"] == status]

    tab_titles = [
        f"{title} ({len(alerts_by_status[status])})" for status, title in TAB_TITLES.items()
    ]
    for status, tab in zip(TAB_TITLES, st.tabs(tab_titles), strict=True):
        with tab:
            if not alerts_by_status[status]:
                st.info(EMPTY_TAB_MESSAGES[status])
            for alert in alerts_by_status[status]:
                _show_alert(alert)


def _show_alert(alert: JsonObject) -> None:
    with st.container(border=True):
        st.caption(
            f"{ALERT_KIND_LABELS[alert['kind']]} · créée le {format_date_time(alert['created_at'])}"
        )
        # A rising term comes from posts, so it is not interpreted either.
        show_untrusted_title(alert["subject"])
        st.text(alert["message"])

        evidence_count = len(alert["evidence"])
        evidence_label = format_count(evidence_count, "publication", "publications")
        with st.expander(f"Preuves : {evidence_label}"):
            if evidence_count == 0:
                st.write("Les publications ont expiré ou ont été supprimées par leurs auteurs.")
            for item in alert["evidence"]:
                show_publication(item)

        if alert["status"] == "pending":
            _ask_for_verdict(alert["id"])
        else:
            _show_verdict(alert)


def _ask_for_verdict(alert_id: int) -> None:
    with st.form(f"verdict {alert_id}", border=False):
        note = st.text_area(
            "Note de l'analyste (facultative)",
            placeholder="Pourquoi confirmer ou rejeter cette alerte ?",
            height=80,
        )
        with st.container(horizontal=True):
            is_confirmed = st.form_submit_button("Confirmer l'alerte", type="primary")
            is_rejected = st.form_submit_button("Rejeter l'alerte")

    if is_confirmed:
        _save_verdict(alert_id, "confirmed", note)
    if is_rejected:
        _save_verdict(alert_id, "rejected", note)


def _save_verdict(alert_id: int, status: str, note: str) -> None:
    api_client.send_alert_verdict(alert_id, status, note.strip() or None)
    st.toast(f"Décision enregistrée : alerte {ALERT_STATUS_LABELS[status].lower()}.")
    # Draw the page again: the alert moves to another tab, and suggestions may change.
    st.rerun()


def _show_verdict(alert: JsonObject) -> None:
    if alert["reviewed_at"]:
        st.write(f"Décision prise le {format_date_time(alert['reviewed_at'])}.")
    if alert["analyst_note"]:
        st.text(f"Note : {alert['analyst_note']}")


def _show_refinements(refinements: list[JsonObject]) -> None:
    st.header("Retour à l'étape 1 : affiner la fiche de veille")
    st.write(
        "Les décisions de l'analyste améliorent la veille suivante. C'est ce qui fait du "
        "processus un cycle."
    )
    if not refinements:
        st.info("Aucune suggestion pour le moment : confirmez ou rejetez d'abord des alertes.")
        return

    show_untrusted_list(
        [
            f"{REFINEMENT_ACTIONS[row['action']]} : « {row['term']} ». {row['reason']}"
            for row in refinements
        ]
    )
