"""Page "Alertes": a human confirms or rejects what the app has noticed.

Course: step 5, *diffuser l'information*, and the way back to step 1. The process
is a cycle: each verdict helps to refine the watch sheet.
"""

import streamlit as st

from frontend import api_client
from frontend.api_client import JsonObject
from frontend.components.formatting import format_count, format_date_time
from frontend.components.labels import label_of_alert_kind, label_of_alert_status
from frontend.components.language import say, show_french_content_notice
from frontend.components.messages import friendly_api_errors
from frontend.components.publication_card import show_publication
from frontend.components.untrusted_text import show_untrusted_list, show_untrusted_title

# In each pair below: French, then English.
TAB_TITLES = {
    "pending": ("À vérifier", "To check"),
    "confirmed": ("Confirmées", "Confirmed"),
    "rejected": ("Rejetées", "Rejected"),
}

EMPTY_TAB_MESSAGES = {
    "pending": ("Aucune alerte à vérifier pour le moment.", "No alert to check for now."),
    "confirmed": ("Aucune alerte confirmée pour le moment.", "No confirmed alert for now."),
    "rejected": ("Aucune alerte rejetée pour le moment.", "No rejected alert for now."),
}

REFINEMENT_ACTIONS = {
    "add_keyword": ("Mot-clé à ajouter", "Keyword to add"),
    "ignore_term": ("Terme ignoré", "Ignored term"),
}


def show() -> None:
    """Draw the page."""
    st.title(say("Alertes", "Alerts"))
    st.write(
        say(
            "L'application signale, l'analyste décide. Lisez les publications qui justifient "
            "l'alerte, puis confirmez-la ou rejetez-la.",
            "The app raises alerts, the analyst decides. Read the publications that justify "
            "the alert, then confirm it or reject it.",
        )
    )
    show_french_content_notice("Alert messages and suggestions")
    with friendly_api_errors():
        _show_alerts_by_status(api_client.get_alerts())
        _show_refinements(api_client.get_refinements())


def _show_alerts_by_status(alerts: list[JsonObject]) -> None:
    """Draw one tab per status. "À vérifier" is first: it is the work to do."""
    alerts_by_status = {}
    for status in TAB_TITLES:
        alerts_by_status[status] = [alert for alert in alerts if alert["status"] == status]

    tab_titles = [
        f"{say(*TAB_TITLES[status])} ({len(alerts_by_status[status])})" for status in TAB_TITLES
    ]
    for status, tab in zip(TAB_TITLES, st.tabs(tab_titles), strict=True):
        with tab:
            if not alerts_by_status[status]:
                st.info(say(*EMPTY_TAB_MESSAGES[status]))
            for alert in alerts_by_status[status]:
                _show_alert(alert)


def _show_alert(alert: JsonObject) -> None:
    with st.container(border=True):
        created_at = format_date_time(alert["created_at"])
        creation = say(f"créée le {created_at}", f"created on {created_at}")
        st.caption(f"{label_of_alert_kind(alert['kind'])} · {creation}")
        # A rising term comes from posts, so it is not interpreted either.
        show_untrusted_title(alert["subject"])
        st.text(alert["message"])

        evidence_count = len(alert["evidence"])
        evidence_label = format_count(evidence_count, "publication", "publications")
        with st.expander(say(f"Preuves : {evidence_label}", f"Evidence: {evidence_label}")):
            if evidence_count == 0:
                st.write(
                    say(
                        "Les publications ont expiré ou ont été supprimées par leurs auteurs.",
                        "The publications have expired or were deleted by their authors.",
                    )
                )
            for item in alert["evidence"]:
                show_publication(item)

        if alert["status"] == "pending":
            _ask_for_verdict(alert["id"])
        else:
            _show_verdict(alert)


def _ask_for_verdict(alert_id: int) -> None:
    with st.form(f"verdict {alert_id}", border=False):
        note = st.text_area(
            say("Note de l'analyste (facultative)", "Analyst's note (optional)"),
            placeholder=say(
                "Pourquoi confirmer ou rejeter cette alerte ?", "Why confirm or reject this alert?"
            ),
            height=80,
        )
        with st.container(horizontal=True):
            is_confirmed = st.form_submit_button(
                say("Confirmer l'alerte", "Confirm the alert"), type="primary"
            )
            is_rejected = st.form_submit_button(say("Rejeter l'alerte", "Reject the alert"))

    if is_confirmed:
        _save_verdict(alert_id, "confirmed", note)
    if is_rejected:
        _save_verdict(alert_id, "rejected", note)


def _save_verdict(alert_id: int, status: str, note: str) -> None:
    api_client.send_alert_verdict(alert_id, status, note.strip() or None)
    verdict = label_of_alert_status(status).lower()
    st.toast(say(f"Décision enregistrée : alerte {verdict}.", f"Decision saved: alert {verdict}."))
    # Draw the page again: the alert moves to another tab, and suggestions may change.
    st.rerun()


def _show_verdict(alert: JsonObject) -> None:
    if alert["reviewed_at"]:
        reviewed_at = format_date_time(alert["reviewed_at"])
        st.write(say(f"Décision prise le {reviewed_at}.", f"Decision made on {reviewed_at}."))
    if alert["analyst_note"]:
        st.text(say("Note : ", "Note: ") + alert["analyst_note"])


def _show_refinements(refinements: list[JsonObject]) -> None:
    st.header(
        say(
            "Retour à l'étape 1 : affiner la fiche de veille",
            "Back to step 1: refine the watch sheet",
        )
    )
    st.write(
        say(
            "Les décisions de l'analyste améliorent la veille suivante. C'est ce qui fait du "
            "processus un cycle.",
            "The analyst's decisions improve the next watch. This is what makes the process "
            "a cycle.",
        )
    )
    if not refinements:
        st.info(
            say(
                "Aucune suggestion pour le moment : confirmez ou rejetez d'abord des alertes.",
                "No suggestion for now: confirm or reject some alerts first.",
            )
        )
        return

    show_untrusted_list([_describe_refinement(row) for row in refinements])


def _describe_refinement(refinement: JsonObject) -> str:
    """Return one line: what to do, with which term, and why."""
    action = say(*REFINEMENT_ACTIONS[refinement["action"]])
    term = refinement["term"]
    beginning = say(f"{action} : « {term} ».", f'{action}: "{term}".')
    return f"{beginning} {refinement['reason']}"
