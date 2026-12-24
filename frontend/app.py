"""Entry point of the user interface: navigation, sidebar, and the chosen page.

Start it from the project folder with:  uv run streamlit run frontend/app.py

This is the V of MVC. The pages (`frontend/views/`) show data, ask for it through
`frontend/api_client.py`, and never touch the database or import `backend`.
The menu follows the course steps (Chapter 2, §3), so the audience always sees
where we are in the *processus de veille*.
"""

import sys
from pathlib import Path

# `streamlit run frontend/app.py` only lets Python see the `frontend` folder, while
# pytest starts from the project folder. Adding the project folder here makes the
# same imports (`from frontend...`) work in both cases.
# Streamlit runs this file again at each click, hence the check before adding.
if str(Path(__file__).resolve().parents[1]) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import streamlit as st

from frontend.components.language import say, show_language_selector
from frontend.components.live_refresh import show_refresh_switch
from frontend.components.period import show_period_selector
from frontend.views import (
    alerts,
    brief,
    course,
    memory,
    overview,
    publications,
    reply_network,
    sources,
    weak_signals,
)

st.set_page_config(
    page_title=say("Veille sur les assistants IA", "Watch on AI assistants"), layout="wide"
)

# Streamlit draws captions very pale, and a projector makes them paler still. The
# theme file has no setting for this, so this is the only custom style of the app.
st.html("<style>[data-testid='stCaptionContainer'] { opacity: 0.85; }</style>")

# The addresses (`url_path`) are the same in both languages: Streamlit recognises a
# page by its address, so changing the language keeps the user on the same page.
overview_page = st.Page(
    overview.show, title=say("Vue d'ensemble", "Overview"), url_path="vue-ensemble", default=True
)
publications_page = st.Page(publications.show, title="Publications", url_path="publications")
weak_signals_page = st.Page(
    weak_signals.show, title=say("Signaux faibles", "Weak signals"), url_path="signaux-faibles"
)
sources_page = st.Page(sources.show, title="Sources", url_path="sources")
reply_network_page = st.Page(reply_network.show, title=say("Réseau", "Network"), url_path="reseau")
alerts_page = st.Page(alerts.show, title=say("Alertes", "Alerts"), url_path="alertes")
brief_page = st.Page(
    brief.show, title=say("Note de synthèse", "Summary brief"), url_path="note-de-synthese"
)
memory_page = st.Page(memory.show, title=say("Mémoire", "Memory"), url_path="memoire")
course_page = st.Page(
    course.show, title=say("Le cours dans l'application", "The course in the app"), url_path="cours"
)

current_page = st.navigation(
    {
        say("Étape 1 : définir les besoins", "Step 1: define the needs"): [overview_page],
        say("Étapes 2 et 3 : collecter, regrouper", "Steps 2 and 3: collect, group"): [
            publications_page
        ],
        say("Étape 4 : analyser", "Step 4: analyse"): [
            weak_signals_page,
            sources_page,
            reply_network_page,
        ],
        say("Étape 5 : diffuser", "Step 5: share"): [alerts_page, brief_page],
        say("Étape 6 : stocker", "Step 6: store"): [memory_page],
        say("Comprendre", "Understand"): [course_page],
    },
    expanded=True,
)

PAGES_USING_THE_PERIOD = [
    overview_page,
    publications_page,
    sources_page,
    reply_network_page,
    brief_page,
]
PAGES_WITH_LIVE_REFRESH = [overview_page, weak_signals_page]

with st.sidebar:
    show_language_selector()
    show_period_selector(is_used_by_page=current_page in PAGES_USING_THE_PERIOD)
    show_refresh_switch(is_used_by_page=current_page in PAGES_WITH_LIVE_REFRESH)

current_page.run()
