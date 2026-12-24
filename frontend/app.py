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

st.set_page_config(page_title="Veille sur les assistants IA", layout="wide")

# Streamlit draws captions very pale, and a projector makes them paler still. The
# theme file has no setting for this, so this is the only custom style of the app.
st.html("<style>[data-testid='stCaptionContainer'] { opacity: 0.85; }</style>")

overview_page = st.Page(
    overview.show, title="Vue d'ensemble", url_path="vue-ensemble", default=True
)
publications_page = st.Page(publications.show, title="Publications", url_path="publications")
weak_signals_page = st.Page(weak_signals.show, title="Signaux faibles", url_path="signaux-faibles")
sources_page = st.Page(sources.show, title="Sources", url_path="sources")
reply_network_page = st.Page(reply_network.show, title="Réseau", url_path="reseau")
alerts_page = st.Page(alerts.show, title="Alertes", url_path="alertes")
brief_page = st.Page(brief.show, title="Note de synthèse", url_path="note-de-synthese")
memory_page = st.Page(memory.show, title="Mémoire", url_path="memoire")
course_page = st.Page(course.show, title="Le cours dans l'application", url_path="cours")

current_page = st.navigation(
    {
        "Étape 1 : définir les besoins": [overview_page],
        "Étapes 2 et 3 : collecter, regrouper": [publications_page],
        "Étape 4 : analyser": [weak_signals_page, sources_page, reply_network_page],
        "Étape 5 : diffuser": [alerts_page, brief_page],
        "Étape 6 : stocker": [memory_page],
        "Comprendre": [course_page],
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
    show_period_selector(is_used_by_page=current_page in PAGES_USING_THE_PERIOD)
    show_refresh_switch(is_used_by_page=current_page in PAGES_WITH_LIVE_REFRESH)

current_page.run()
