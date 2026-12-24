"""Heat map of the marks given to each source, for the five criteria of the course.

Course: *critères de l'information* (Chapter 3, §1.2), step 4.
"""

import plotly.graph_objects as go

from frontend.api_client import JsonObject
from frontend.components.chart_block import apply_common_style, height_for_rows
from frontend.components.colours import current_colours
from frontend.components.formatting import format_number
from frontend.components.labels import CREDIBILITY_CRITERIA_LABELS, label_of_criterion
from frontend.components.language import say

LOWEST_MARK = 1
HIGHEST_MARK = 5


def credibility_chart(sources: list[JsonObject]) -> go.Figure:
    """Draw one row per source and one column per criterion (`SourceCredibilityView`).

    The mark is written in each cell, so the colour is only a help for the eye.
    """
    colours = current_colours()
    # One list of five marks per source, and the same marks as texts for the cells.
    marks = []
    mark_texts = []
    for source in sources:
        source_marks = [source[name] for name in CREDIBILITY_CRITERIA_LABELS]
        marks.append(source_marks)
        mark_texts.append([format_number(mark, decimals=1) for mark in source_marks])

    figure = go.Figure()
    figure.add_heatmap(
        x=[label_of_criterion(name) for name in CREDIBILITY_CRITERIA_LABELS],
        y=[source["source_name"] for source in sources],
        z=marks,
        text=mark_texts,
        texttemplate="%{text}",
        textfont={"color": colours.text},
        # One colour from pale to strong. The scale always covers 1 to 5: otherwise
        # a source with 3.9 would look terrible next to one with 4.1.
        colorscale=[[0, colours.scale_low], [1, colours.scale_high]],
        zmin=LOWEST_MARK,
        zmax=HIGHEST_MARK,
        xgap=3,
        ygap=3,
        showscale=False,
        hovertemplate=say("%{y}, %{x} : %{text} sur 5", "%{y}, %{x}: %{text} out of 5")
        + "<extra></extra>",
    )
    apply_common_style(figure, height_for_rows(len(sources)))
    figure.update_xaxes(side="top", showgrid=False)
    figure.update_yaxes(autorange="reversed", showgrid=False, ticksuffix="  ")
    return figure
