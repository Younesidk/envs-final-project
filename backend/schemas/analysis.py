"""JSON shapes for the results of step 4: rising terms and the reply graph."""

from datetime import datetime

from pydantic import BaseModel


class TermTrendView(BaseModel):
    """One rising term, a candidate *signal faible*."""

    term: str
    recent_count: int
    usual_count: float
    rising_ratio: float
    calculated_at: datetime


class GraphNodeView(BaseModel):
    """One author, known only by a code (a *sommet* of the graph)."""

    author_code: str
    replies_received: int  # total replies on the incoming arcs
    replies_sent: int  # total replies on the outgoing arcs


class GraphArcView(BaseModel):
    """`source` replied to `target` (an *arc* of the graph)."""

    source: str
    target: str
    reply_count: int


class ReplyGraphView(BaseModel):
    """The directed graph G = (V, E) of the course (Chapter 3, §4.4)."""

    # Measured on the whole graph, even when only a part of it is returned.
    order_n: int  # n = |V|
    size_m: int  # m = |E|
    nodes: list[GraphNodeView]
    arcs: list[GraphArcView]
