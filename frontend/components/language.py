"""The language of the app: French (by default) or English, chosen in the sidebar.

Every sentence shown on screen is written in both languages, side by side:

    st.title(say("Alertes", "Alerts"))

So a reader sees the two versions together, and none can be forgotten.

Only the texts of the app itself are translated. Posts keep the language of their
author. Alerts, briefs and the watch sheet come from the API, which writes French:
`show_french_content_notice` tells it to an English reader.
"""

import streamlit as st

LANGUAGE_KEY = "language"
FRENCH = "fr"
ENGLISH = "en"
LANGUAGE_NAMES = {FRENCH: "Français", ENGLISH: "English"}

# The keys of the widgets whose *choices* are translated ("7 jours", "7 days").
# Add the key of any new one here: see `_keep_translated_choices`.
KEYS_OF_TRANSLATED_CHOICES = [
    "period_hours",
    "source_type_filter",
    "tone_filter",
    "watch_type_filter",
    "history_days",
]


def show_language_selector() -> None:
    """Draw the choice of language. Its label is bilingual: anyone must find it."""
    st.segmented_control(
        "Langue / Language",
        options=list(LANGUAGE_NAMES),
        default=FRENCH,
        required=True,
        format_func=LANGUAGE_NAMES.get,
        key=LANGUAGE_KEY,
        on_change=_keep_translated_choices,
    )


def _keep_translated_choices() -> None:
    """Give each choice its new name when the language changes.

    The browser only remembers the text of a choice, such as "7 jours". Once the
    list says "7 days", that text means nothing and the page would crash. Saving the
    value again (here 168 hours) makes Streamlit send the new text to the browser.
    """
    for key in KEYS_OF_TRANSLATED_CHOICES:
        if key in st.session_state:
            st.session_state[key] = st.session_state[key]


def is_english() -> bool:
    """Tell whether the user chose English."""
    return st.session_state.get(LANGUAGE_KEY, FRENCH) == ENGLISH


def say(french: str, english: str) -> str:
    """Return the text in the language of the user.

    Call it while a page is drawn, never in a constant at the top of a file: a
    constant is calculated once, before the user has chosen a language.
    """
    return english if is_english() else french


def show_french_content_notice(content: str) -> None:
    """Tell an English reader which part of the page is only available in French.

    `content` is its English name, for example "Alert messages".
    """
    if is_english():
        st.caption(f"{content}: written in French only.")
