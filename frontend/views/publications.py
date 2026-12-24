"""Page "Publications": the collected items, with filters and links to the originals.

Course: steps 2 and 3, *collecter* and *regrouper les informations*. The filters are
the groups made in step 3: brand, source type, tone and *type de veille*.
"""

import math

import streamlit as st

from frontend import api_client
from frontend.api_client import JsonObject
from frontend.components.formatting import format_count
from frontend.components.labels import (
    SOURCE_TYPE_LABELS,
    TONE_LABELS,
    label_of_source_type,
    label_of_tone,
    label_of_watch_type,
)
from frontend.components.language import say
from frontend.components.messages import friendly_api_errors
from frontend.components.period import selected_period
from frontend.components.publication_card import show_publication

PUBLICATIONS_PER_PAGE = 20
# The API refuses a longer search.
LONGEST_SEARCH = 200


def show() -> None:
    """Draw the page."""
    st.title("Publications")
    st.write(
        say(
            "Extraits des publications collectées, de la plus récente à la plus ancienne. "
            "Le texte complet reste chez son auteur : suivez le lien pour le lire.",
            "Extracts of the collected publications, newest first. The full text stays with "
            "its author: follow the link to read it.",
        )
    )
    with friendly_api_errors():
        filters = _ask_for_filters(api_client.get_watch_sheet())
        _show_results(filters)


def _ask_for_filters(watch_sheet: JsonObject) -> dict[str, str | None]:
    """Draw the filters and return the chosen values. `None` means "no filter"."""
    brand, source_type, tone, watch_type, search = st.columns([1, 1.3, 1, 1.2, 1.6])
    # Each filter has a key, so its choice survives a change of language.
    return {
        "brand": brand.selectbox(
            say("Marque", "Brand"),
            watch_sheet["brands"],
            index=None,
            placeholder=say("Toutes", "All"),
            key="brand_filter",
        ),
        "source_type": source_type.selectbox(
            say("Type de source", "Source type"),
            list(SOURCE_TYPE_LABELS),
            index=None,
            placeholder=say("Tous", "All"),
            format_func=label_of_source_type,
            key="source_type_filter",
        ),
        "tone": tone.selectbox(
            say("Tonalité", "Tone"),
            list(TONE_LABELS),
            index=None,
            placeholder=say("Toutes", "All"),
            format_func=label_of_tone,
            key="tone_filter",
        ),
        "watch_type": watch_type.selectbox(
            say("Type de veille", "Type of watch"),
            watch_sheet["watch_types"],
            index=None,
            placeholder=say("Tous", "All"),
            format_func=label_of_watch_type,
            key="watch_type_filter",
        ),
        "search": search.text_input(
            say("Recherche", "Search"),
            placeholder=say("Un mot du texte", "A word of the text"),
            max_chars=LONGEST_SEARCH,
            key="search_filter",
        ).strip()
        or None,
    }


def _show_results(filters: dict[str, str | None]) -> None:
    hours = selected_period().hours

    # The name of the page selector contains the filters. So a new search gets a new
    # selector, which starts at page 1 instead of a page that may not exist.
    page_key = f"page {hours} {sorted(filters.items())}"
    page_number = st.session_state.get(page_key, 1)

    result = api_client.get_items(
        hours,
        **filters,
        limit=PUBLICATIONS_PER_PAGE,
        offset=(page_number - 1) * PUBLICATIONS_PER_PAGE,
    )
    if not result["items"]:
        st.info(
            say(
                "Aucune donnée pour cette période et ces filtres. Retirez un filtre ou "
                "choisissez une période plus longue dans la barre latérale.",
                "No data for this period and these filters. Remove a filter or choose a "
                "longer period in the sidebar.",
            )
        )
        return

    st.write(
        format_count(
            result["total"],
            say("publication trouvée", "publication found"),
            say("publications trouvées", "publications found"),
        )
    )
    for item in result["items"]:
        show_publication(item)

    page_count = math.ceil(result["total"] / PUBLICATIONS_PER_PAGE)
    if page_count > 1:
        st.pagination(page_count, key=page_key)
