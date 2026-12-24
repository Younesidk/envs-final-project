"""Page "Note de synthèse": a one-page brief for the decision-maker.

Course: step 5, *diffuser l'information*, in electronic form (this page) and in
paper form (the PDF).
"""

import streamlit as st

from frontend import api_client
from frontend.api_client import JsonObject
from frontend.components.formatting import format_date_time
from frontend.components.language import say, show_french_content_notice
from frontend.components.messages import friendly_api_errors
from frontend.components.period import selected_period
from frontend.components.untrusted_text import show_untrusted_list


def show() -> None:
    """Draw the page."""
    st.title(say("Note de synthèse", "Summary brief"))
    st.write(
        say(
            "Une page qui résume la période pour le décideur : la forme électronique se lit "
            "ici, la forme papier se télécharge en PDF.",
            "One page that sums up the period for the decision-maker: read the electronic "
            "form here, or download the paper form as a PDF.",
        )
    )
    show_french_content_notice("Briefs")
    with friendly_api_errors():
        _offer_to_create_a_brief()

        briefs = api_client.get_briefs()
        if not briefs:
            st.info(
                say(
                    "Aucune note pour le moment. Créez la première avec le bouton ci-dessus.",
                    "No brief for now. Create the first one with the button above.",
                )
            )
            return
        _show_brief(_choose_brief(briefs))


def _offer_to_create_a_brief() -> None:
    period = selected_period()
    if st.button(say("Créer une note", "Create a brief"), type="primary"):
        with st.spinner(say("Rédaction de la note...", "Writing the brief...")):
            api_client.create_brief(period.hours)
        st.toast(say("La note est prête.", "The brief is ready."))
    period_name = period.label.lower()
    st.caption(
        say(
            f"Période couverte : {period_name} (réglable dans la barre latérale).",
            f"Period covered: {period_name} (can be changed in the sidebar).",
        )
    )


def _choose_brief(briefs: list[JsonObject]) -> JsonObject:
    """Let the user pick a brief. The newest is chosen by default."""
    # The choice is not given a key on purpose: when a brief is added, the list
    # changes, so Streamlit starts again from the first line, the new brief.
    return st.selectbox(
        say("Note affichée", "Brief shown"),
        briefs,
        format_func=_name_brief,
    )


def _name_brief(brief: JsonObject) -> str:
    created_at = format_date_time(brief["created_at"])
    return brief["title"] + say(f" (enregistrée le {created_at})", f" (saved on {created_at})")


def _show_brief(brief: JsonObject) -> None:
    with st.container(border=True):
        st.header(brief["title"])
        start = format_date_time(brief["period_start"])
        end = format_date_time(brief["period_end"])
        st.caption(say(f"Du {start} au {end}", f"From {start} to {end}"))
        for section in brief["sections"]:
            st.subheader(section["heading"])
            # A brief quotes publications, so its lines are not interpreted.
            show_untrusted_list(section["lines"])

    st.download_button(
        say("Télécharger le PDF", "Download the PDF"),
        data=api_client.get_brief_pdf(brief["id"]),
        file_name=f"note-de-synthese-{brief['id']}.pdf",
        mime="application/pdf",
    )
