"""The common frame of every chart: title, explanation, figure, and its numbers.

Each chart comes with a table of the same values. It helps people who cannot see
the colours, and anyone who wants an exact number.
"""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from frontend.components.colours import current_colours
from frontend.components.formatting import THIN_SPACE
from frontend.components.language import say

CHART_FONT_SIZE = 15
# Hides the tool bar that Plotly shows above a chart: nobody needs it here.
PLOTLY_OPTIONS = {"displayModeBar": False}


def show_chart(title: str, explanation: str, figure: go.Figure, table: pd.DataFrame) -> None:
    """Draw a chart under its title, with a button that opens the table of values.

    `title` says what is measured, and must be different for each chart of a page.
    """
    st.subheader(title)
    st.caption(explanation)
    st.plotly_chart(figure, config=PLOTLY_OPTIONS, key=f"chart {title}", alt=title)
    with st.popover(say("Voir les chiffres", "See the numbers"), key=f"table {title}"):
        st.dataframe(table, hide_index=True)


def apply_common_style(figure: go.Figure, height: int) -> None:
    """Give a figure the look shared by all charts of the app."""
    colours = current_colours()
    figure.update_layout(
        height=height,
        margin={"l": 0, "r": 20, "t": 10, "b": 0},
        font={"size": CHART_FONT_SIZE, "color": colours.text},
        # Decimal separator, then thousands separator: 1 234,5 or 1,234.5.
        separators=say(f",{THIN_SPACE}", ".,"),
        legend={
            "orientation": "h",
            "x": 0,
            "y": 1.02,
            "yanchor": "bottom",
            "title": None,
            "traceorder": "normal",
            "font": {"size": CHART_FONT_SIZE, "color": colours.text},
        },
        hoverlabel={"font": {"size": CHART_FONT_SIZE}},
    )
    axis_style = {
        "gridcolor": colours.grid,
        "zeroline": False,
        "tickfont": {"size": CHART_FONT_SIZE, "color": colours.text},
        "title": {"font": {"size": CHART_FONT_SIZE, "color": colours.text}},
        "automargin": True,
        "fixedrange": True,  # no accidental zoom while scrolling the page
    }
    figure.update_xaxes(**axis_style)
    figure.update_yaxes(**axis_style)


def height_for_rows(row_count: int) -> int:
    """Return the height of a horizontal bar chart, so that bars keep the same thickness."""
    pixels_per_row = 42
    pixels_for_axis_and_legend = 90
    return row_count * pixels_per_row + pixels_for_axis_and_legend
