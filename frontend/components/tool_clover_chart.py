"""The *trèfle fonctionnel des outils de veille* (Duale, 2010).

Three overlapping circles, Collecte, Analyse and Diffusion. A tool is written in
the circle of what it does, and in an overlap when it does two of these things.
This app does all three, so it is a *progiciel de veille*, at the centre.
"""

from dataclasses import dataclass

import plotly.graph_objects as go

from frontend.components.chart_block import apply_common_style
from frontend.components.colours import current_colours
from frontend.components.language import say

CLOVER_HEIGHT = 660
CIRCLE_RADIUS = 1.5
FUNCTION_NAME_SIZE = 20
TOOL_NAME_SIZE = 15
CENTRE_SIZE = 16


@dataclass(frozen=True)
class PlacedText:
    """A text and the position of its centre, in the unit of the drawing."""

    french: str
    english: str
    x: float
    y: float


# The centres of the three circles form a triangle around the point (0, 0).
CIRCLE_CENTRES = [(-0.87, 0.5), (0.87, 0.5), (0.0, -1.0)]

FUNCTION_NAMES = [
    PlacedText("Collecte", "Collection", x=-1.3, y=1.5),
    PlacedText("Analyse", "Analysis", x=1.3, y=1.5),
    PlacedText("Diffusion", "Sharing", x=0.0, y=-2.2),
]

TOOL_NAMES = [
    # One function
    PlacedText("Moteurs de<br>recherche", "Search<br>engines", x=-1.6, y=0.95),
    PlacedText("Agents de<br>recherche", "Search<br>agents", x=-1.75, y=0.3),
    PlacedText("Extraction de<br>connaissances", "Knowledge<br>extraction", x=1.6, y=0.95),
    PlacedText("Text mining", "Text mining", x=1.75, y=0.3),
    PlacedText("Newsletters<br>Wikis<br>Blogs", "Newsletters<br>Wikis<br>Blogs", x=0.0, y=-1.65),
    # Two functions
    PlacedText("Classification<br>automatique", "Automatic<br>classification", x=0.0, y=1.15),
    PlacedText("RSS", "RSS", x=-0.92, y=-0.52),
    PlacedText("Visualisation", "Visualisation", x=0.92, y=-0.52),
]

CENTRE_TEXT = PlacedText(
    "<b>Progiciel<br>de veille :<br>cette application</b>",
    "<b>Full watch<br>software:<br>this app</b>",
    x=0.0,
    y=0.05,
)


def tool_clover_chart() -> go.Figure:
    """Draw the clover."""
    figure = go.Figure()
    for centre_x, centre_y in CIRCLE_CENTRES:
        _add_circle(figure, centre_x, centre_y)

    _write_texts(figure, FUNCTION_NAMES, FUNCTION_NAME_SIZE)
    _write_texts(figure, TOOL_NAMES, TOOL_NAME_SIZE)
    _write_texts(figure, [CENTRE_TEXT], CENTRE_SIZE)

    apply_common_style(figure, CLOVER_HEIGHT)
    figure.update_xaxes(visible=False, range=[-2.6, 2.6])
    # The same scale on both axes keeps the circles round.
    figure.update_yaxes(visible=False, range=[-2.6, 2.1], scaleanchor="x")
    return figure


def _add_circle(figure: go.Figure, centre_x: float, centre_y: float) -> None:
    """Draw one circle: a transparent disc, then a clear outline on top of it."""
    accent = current_colours().accent
    position = {
        "x0": centre_x - CIRCLE_RADIUS,
        "x1": centre_x + CIRCLE_RADIUS,
        "y0": centre_y - CIRCLE_RADIUS,
        "y1": centre_y + CIRCLE_RADIUS,
    }
    # Transparent discs add up, so the overlaps become darker by themselves.
    figure.add_shape(type="circle", **position, fillcolor=accent, opacity=0.13, line={"width": 0})
    figure.add_shape(type="circle", **position, line={"width": 1.5, "color": accent})


def _write_texts(figure: go.Figure, texts: list[PlacedText], font_size: int) -> None:
    for placed_text in texts:
        figure.add_annotation(
            text=say(placed_text.french, placed_text.english),
            x=placed_text.x,
            y=placed_text.y,
            showarrow=False,
            font={"size": font_size, "color": current_colours().text},
        )
