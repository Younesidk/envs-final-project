"""Chart of the rising terms: frequency now, against the usual frequency.

Course: *signaux faibles*, step 4 (*analyser les informations*).
"""

from html import escape

import plotly.graph_objects as go

from frontend.api_client import JsonObject
from frontend.components.chart_block import apply_common_style
from frontend.components.colours import current_colours
from frontend.components.formatting import format_number
from frontend.components.language import say

PIXELS_PER_TERM = 52
PIXELS_FOR_AXIS_AND_LEGEND = 100


def trend_chart(trends: list[JsonObject]) -> go.Figure:
    """Draw two bars per term (`TermTrendView`): its recent and its usual count."""
    colours = current_colours()
    # Terms come from posts. Plotly reads some HTML tags, so they are neutralised.
    terms = [escape(trend["term"]) for trend in trends]

    figure = go.Figure()
    recent_counts = [trend["recent_count"] for trend in trends]
    usual_counts = [trend["usual_count"] for trend in trends]
    now, usually = say("Maintenant", "Now"), say("D'habitude", "Usually")
    _add_bars(figure, now, terms, recent_counts, colours.accent, decimals=0)
    # The usual level is an average, so it is not a whole number.
    _add_bars(figure, usually, terms, usual_counts, colours.muted, decimals=1)

    figure.update_layout(barmode="group", bargap=0.3, bargroupgap=0.1)
    apply_common_style(figure, len(terms) * PIXELS_PER_TERM + PIXELS_FOR_AXIS_AND_LEGEND)
    figure.update_xaxes(
        title_text=say(
            "Nombre d'auteurs et d'articles qui emploient le terme",
            "Number of authors and articles that use the term",
        )
    )
    # First row at the top. "category" keeps a term such as "2027" as a word.
    figure.update_yaxes(autorange="reversed", showgrid=False, type="category", ticksuffix="  ")
    return figure


def _add_bars(
    figure: go.Figure,
    name: str,
    terms: list[str],
    counts: list[float],
    colour: str,
    decimals: int,
) -> None:
    figure.add_bar(
        name=name,
        orientation="h",
        x=counts,
        y=terms,
        marker={"color": colour},
        text=[format_number(count, decimals) for count in counts],
        textposition="outside",
        cliponaxis=False,
        hovertemplate=say("%{y} : %{text}", "%{y}: %{text}"),
    )
