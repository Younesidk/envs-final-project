"""Drawing of the directed reply graph G = (V, E).

Course: Chapter 3, §4.4, *graphe orienté*. A point is an author (*sommet*). An
arrow from A to B means "A replied to B" (*arc*). The API sends a *graphe simple*:
no author replies to themselves, and there is at most one arc from A to B.
"""

import math

import networkx as nx
import plotly.graph_objects as go

from frontend.api_client import JsonObject
from frontend.components.chart_block import CHART_FONT_SIZE, apply_common_style
from frontend.components.colours import current_colours
from frontend.components.formatting import format_number
from frontend.components.language import say

GRAPH_HEIGHT = 640
SMALLEST_POINT = 12
LARGEST_POINT = 44
# Author codes are long and mean nothing to a reader, so only the most answered
# authors are named, with the first characters of their code.
NAMED_AUTHOR_COUNT = 5
SHORT_CODE_LENGTH = 6
# The same seed gives the same drawing for the same graph.
LAYOUT_SEED = 7
LAYOUT_ITERATIONS = 300

Position = tuple[float, float]


def reply_graph_chart(graph: JsonObject) -> go.Figure:
    """Draw the nodes and arcs of a `ReplyGraphView`."""
    positions = _place_nodes(graph)
    size_of_author = _measure_points(graph["nodes"])

    figure = go.Figure()
    for arc in graph["arcs"]:
        _add_arrow(figure, arc, positions, size_of_author)
    _add_points(figure, graph["nodes"], positions, size_of_author)
    _add_names(figure, graph["nodes"], positions, size_of_author)

    apply_common_style(figure, GRAPH_HEIGHT)
    figure.update_layout(showlegend=False)
    # The position of a point has no meaning by itself, so the axes are hidden.
    figure.update_xaxes(visible=False)
    figure.update_yaxes(visible=False)
    return figure


def short_code(author_code: str) -> str:
    """Return the first characters of an author code, enough to recognise it."""
    return author_code[:SHORT_CODE_LENGTH]


def _place_nodes(graph: JsonObject) -> dict[str, Position]:
    """Let NetworkX choose the positions: connected authors attract each other."""
    # The direction is ignored here, and only here: otherwise NetworkX pulls one end
    # of each arc only, and the points pile up. The arrows still show the direction.
    links = nx.Graph()
    links.add_nodes_from(node["author_code"] for node in graph["nodes"])
    links.add_edges_from((arc["source"], arc["target"]) for arc in graph["arcs"])

    # The ideal distance between points gets smaller when there are many of them.
    # 10 was chosen by looking at drawings: with less, short arrows have no room.
    ideal_distance = 10 / math.sqrt(max(len(graph["nodes"]), 1))
    return nx.spring_layout(links, k=ideal_distance, iterations=LAYOUT_ITERATIONS, seed=LAYOUT_SEED)


def _measure_points(nodes: list[JsonObject]) -> dict[str, float]:
    """Return the diameter of each point: the more replies received, the larger."""
    most_replies = max((node["replies_received"] for node in nodes), default=0)
    size_of_author = {}
    for node in nodes:
        # The square root makes the *area* of the point follow the number of replies.
        ratio = math.sqrt(node["replies_received"] / most_replies) if most_replies else 0
        size_of_author[node["author_code"]] = SMALLEST_POINT + ratio * (
            LARGEST_POINT - SMALLEST_POINT
        )
    return size_of_author


def _add_arrow(
    figure: go.Figure,
    arc: JsonObject,
    positions: dict[str, Position],
    size_of_author: dict[str, float],
) -> None:
    """Draw one arc as an arrow that stops at the edge of the target point."""
    start_x, start_y = positions[arc["source"]]
    end_x, end_y = positions[arc["target"]]
    figure.add_annotation(
        x=end_x, y=end_y, xref="x", yref="y",
        ax=start_x, ay=start_y, axref="x", ayref="y",
        text="",
        showarrow=True,
        arrowhead=2,
        arrowsize=1.3,
        arrowwidth=1.5,
        arrowcolor=current_colours().muted,
        standoff=size_of_author[arc["target"]] / 2 + 2,
        startstandoff=size_of_author[arc["source"]] / 2,
    )  # fmt: skip


def _add_points(
    figure: go.Figure,
    nodes: list[JsonObject],
    positions: dict[str, Position],
    size_of_author: dict[str, float],
) -> None:
    colours = current_colours()
    codes = [node["author_code"] for node in nodes]

    figure.add_scatter(
        mode="markers",
        x=[positions[code][0] for code in codes],
        y=[positions[code][1] for code in codes],
        marker={
            "size": [size_of_author[code] for code in codes],
            "color": colours.accent,
            "opacity": 1,
            "line": {"color": colours.background, "width": 2},
        },
        customdata=[
            [
                short_code(node["author_code"]),
                format_number(node["replies_received"]),
                format_number(node["replies_sent"]),
            ]
            for node in nodes
        ],
        hovertemplate=say(
            "Auteur %{customdata[0]}<br>Réponses reçues : %{customdata[1]}"
            "<br>Réponses envoyées : %{customdata[2]}<extra></extra>",
            "Author %{customdata[0]}<br>Replies received: %{customdata[1]}"
            "<br>Replies sent: %{customdata[2]}<extra></extra>",
        ),
    )


def _add_names(
    figure: go.Figure,
    nodes: list[JsonObject],
    positions: dict[str, Position],
    size_of_author: dict[str, float],
) -> None:
    """Write the code of the most answered authors, above their point."""
    most_answered = sorted(nodes, key=lambda node: node["replies_received"], reverse=True)
    for node in most_answered[:NAMED_AUTHOR_COUNT]:
        author_code = node["author_code"]
        x, y = positions[author_code]
        figure.add_annotation(
            x=x,
            y=y,
            yshift=size_of_author[author_code] / 2 + 12,
            text=short_code(author_code),
            showarrow=False,
            font={"size": CHART_FONT_SIZE, "color": current_colours().text},
        )
