"""Automatic refresh: a part of the page is redrawn every few seconds.

This is what makes the *veille* visible in real time. It can be turned off in the
sidebar, for example to comment a chart calmly during a presentation.
"""

from collections.abc import Callable

import streamlit as st

AUTO_REFRESH_KEY = "auto_refresh"
REFRESH_EVERY_SECONDS = 30


def show_refresh_switch(is_used_by_page: bool) -> None:
    """Draw the switch. Like the period, it is greyed out where it has no effect."""
    st.toggle(
        "Actualisation automatique",
        value=True,
        key=AUTO_REFRESH_KEY,
        disabled=not is_used_by_page,
        help=f"Recharge les chiffres toutes les {REFRESH_EVERY_SECONDS} secondes.",
    )


def draw_with_refresh(draw: Callable[[], None]) -> None:
    """Call `draw` now, then again every 30 seconds if the switch is on.

    A Streamlit "fragment" is a function that can run again alone, without
    reloading the rest of the page.
    """
    is_refresh_on = st.session_state.get(AUTO_REFRESH_KEY, False)
    refresh_interval = REFRESH_EVERY_SECONDS if is_refresh_on else None
    st.fragment(draw, run_every=refresh_interval)()
