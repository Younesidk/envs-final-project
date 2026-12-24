"""Shows one publication: its text, where it comes from and a link to the original.

Used by the list of publications, and by the alerts to show their evidence. A
*veille* must always cite its sources, so the link is part of every card.
"""

import streamlit as st

from frontend.api_client import JsonObject
from frontend.components.formatting import format_date_time
from frontend.components.labels import (
    label_of_source_type,
    label_of_tone,
    label_of_watch_type,
)
from frontend.components.language import say
from frontend.components.untrusted_text import is_safe_link, show_untrusted_title


def show_publication(item: JsonObject) -> None:
    """Draw the card of one item (`ItemView` in backend/schemas/items.py)."""
    with st.container(border=True):
        st.caption(
            f"{item['source_name']} · {label_of_source_type(item['source_type'])} · "
            f"{format_date_time(item['published_at'])}"
        )
        if item["title"]:
            show_untrusted_title(item["title"])
        # st.text, unlike st.write, does not interpret Markdown or HTML.
        st.text(item["excerpt"])

        details, link = st.columns([4, 1], vertical_alignment="center")
        details.caption(_describe_analysis(item))
        if is_safe_link(item["url"]):
            link.link_button(
                say("Voir l'original", "See the original"), item["url"], width="stretch"
            )


def _describe_analysis(item: JsonObject) -> str:
    """Return one line such as "ChatGPT, Claude · Veille sociétale · Tonalité : neutre"."""
    watch_type = label_of_watch_type(item["watch_type"])
    parts = [", ".join(item["brands"]), say(f"Veille {watch_type.lower()}", f"{watch_type} watch")]

    if item["tone"] is None:
        parts.append(say("Tonalité : pas encore analysée", "Tone: not analysed yet"))
    else:
        tone = label_of_tone(item["tone"]).lower()
        parts.append(say(f"Tonalité : {tone}", f"Tone: {tone}"))

    if item["credibility"] is None:
        parts.append(say("Crédibilité : pas encore estimée", "Credibility: not estimated yet"))
    else:
        mark = f"{item['credibility']}/100"
        parts.append(say(f"Crédibilité estimée : {mark}", f"Estimated credibility: {mark}"))

    return " · ".join(part for part in parts if part)
