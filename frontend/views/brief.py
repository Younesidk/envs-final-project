"""Page "Note de synthèse": a one-page brief for the decision-maker.

Course: step 5, *diffuser l'information*, in electronic form (this page) and in
paper form (the PDF).
"""

import streamlit as st

from frontend import api_client
from frontend.api_client import JsonObject
from frontend.components.formatting import format_date_time
from frontend.components.messages import friendly_api_errors
from frontend.components.period import selected_period
from frontend.components.untrusted_text import show_untrusted_list


def show() -> None:
    """Draw the page."""
    st.title("Note de synthèse")
    st.write(
        "Une page qui résume la période pour le décideur : la forme électronique se lit ici, "
        "la forme papier se télécharge en PDF."
    )
    with friendly_api_errors():
        _offer_to_create_a_brief()

        briefs = api_client.get_briefs()
        if not briefs:
            st.info("Aucune note pour le moment. Créez la première avec le bouton ci-dessus.")
            return
        _show_brief(_choose_brief(briefs))


def _offer_to_create_a_brief() -> None:
    period = selected_period()
    if st.button("Créer une note", type="primary"):
        with st.spinner("Rédaction de la note..."):
            api_client.create_brief(period.hours)
        st.toast("La note est prête.")
    st.caption(f"Période couverte : {period.label.lower()} (réglable dans la barre latérale).")


def _choose_brief(briefs: list[JsonObject]) -> JsonObject:
    """Let the user pick a brief. The newest is chosen by default."""
    # The choice is not given a key on purpose: when a brief is added, the list
    # changes, so Streamlit starts again from the first line, the new brief.
    return st.selectbox(
        "Note affichée",
        briefs,
        format_func=lambda brief: (
            f"{brief['title']} (enregistrée le {format_date_time(brief['created_at'])})"
        ),
    )


def _show_brief(brief: JsonObject) -> None:
    with st.container(border=True):
        st.header(brief["title"])
        st.caption(
            f"Du {format_date_time(brief['period_start'])} "
            f"au {format_date_time(brief['period_end'])}"
        )
        for section in brief["sections"]:
            st.subheader(section["heading"])
            # A brief quotes publications, so its lines are not interpreted.
            show_untrusted_list(section["lines"])

    st.download_button(
        "Télécharger le PDF",
        data=api_client.get_brief_pdf(brief["id"]),
        file_name=f"note-de-synthese-{brief['id']}.pdf",
        mime="application/pdf",
    )
