"""The period selector of the sidebar, shared by all pages."""

from dataclasses import dataclass

import streamlit as st

from frontend.components.language import say

PERIOD_KEY = "period_hours"
DEFAULT_PERIOD_HOURS = 24


@dataclass(frozen=True)
class Period:
    """A period that ends now, and how finely its timeline is cut."""

    french_label: str
    english_label: str
    hours: int
    slice_minutes: int

    @property
    def label(self) -> str:
        """The name of the period, in the language of the user."""
        return say(self.french_label, self.english_label)


# Each timeline gets between 12 and 30 slices: enough to see a movement, and few
# enough for the bars to stay readable on a projector.
PERIODS = {
    1: Period("Dernière heure", "Last hour", hours=1, slice_minutes=5),
    6: Period("6 heures", "6 hours", hours=6, slice_minutes=15),
    24: Period("24 heures", "24 hours", hours=24, slice_minutes=60),
    168: Period("7 jours", "7 days", hours=168, slice_minutes=360),
    720: Period("30 jours", "30 days", hours=720, slice_minutes=1440),
}


def show_period_selector(is_used_by_page: bool) -> None:
    """Draw the selector. It is greyed out on pages that do not depend on it.

    It is always drawn, because Streamlit forgets the value of a hidden widget.
    """
    explanation = say(
        "Cette page ne dépend pas de la période.", "This page does not depend on the period."
    )
    st.selectbox(
        say("Période observée", "Observed period"),
        options=list(PERIODS),
        index=list(PERIODS).index(DEFAULT_PERIOD_HOURS),
        format_func=lambda hours: PERIODS[hours].label,
        key=PERIOD_KEY,
        disabled=not is_used_by_page,
        help=None if is_used_by_page else explanation,
    )


def selected_period() -> Period:
    """Return the period chosen in the sidebar."""
    return PERIODS[st.session_state.get(PERIOD_KEY, DEFAULT_PERIOD_HOURS)]
