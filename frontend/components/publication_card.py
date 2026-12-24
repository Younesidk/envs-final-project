"""Shows one publication: its text, where it comes from and a link to the original.

Used by the list of publications, and by the alerts to show their evidence. A
*veille* must always cite its sources, so the link is part of every card.
"""

import streamlit as st

from frontend.api_client import JsonObject
from frontend.components.formatting import format_date_time
from frontend.components.labels import SOURCE_TYPE_LABELS, TONE_LABELS, label_of_watch_type
from frontend.components.untrusted_text import is_safe_link, show_untrusted_title


def show_publication(item: JsonObject) -> None:
    """Draw the card of one item (`ItemView` in backend/schemas/items.py)."""
    with st.container(border=True):
        st.caption(
            f"{item['source_name']} · {SOURCE_TYPE_LABELS[item['source_type']]} · "
            f"{format_date_time(item['published_at'])}"
        )
        if item["title"]:
            show_untrusted_title(item["title"])
        # st.text, unlike st.write, does not interpret Markdown or HTML.
        st.text(item["excerpt"])

        details, link = st.columns([4, 1], vertical_alignment="center")
        details.caption(_describe_analysis(item))
        if is_safe_link(item["url"]):
            link.link_button("Voir l'original", item["url"], width="stretch")


def _describe_analysis(item: JsonObject) -> str:
    """Return one line such as "ChatGPT, Claude · Veille sociétale · Tonalité : neutre"."""
    parts = [", ".join(item["brands"]), f"Veille {label_of_watch_type(item['watch_type']).lower()}"]

    if item["tone"] is None:
        parts.append("Tonalité : pas encore analysée")
    else:
        parts.append(f"Tonalité : {TONE_LABELS[item['tone']].lower()}")

    if item["credibility"] is None:
        parts.append("Crédibilité : pas encore estimée")
    else:
        parts.append(f"Crédibilité estimée : {item['credibility']}/100")

    return " · ".join(part for part in parts if part)
