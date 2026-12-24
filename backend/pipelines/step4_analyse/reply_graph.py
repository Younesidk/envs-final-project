"""Draw who replies to whom, as a directed graph.

Pipeline: step 4, *analyser les informations*. Course concept: graphs of social
networks (Chapter 3, §4.4). With the vocabulary of the course, G = (V, E):

- a *sommet* (V) is an author who replied, or who received a reply;
- an *arc* (E) from A to B means "A replied to B". Its weight is the number of
  replies;
- the *ordre* n is the number of sommets, the *taille* m the number of arcs;
- the graph is *simple*: at most one arc from A to B, and no loop (*boucle*).
"""

from datetime import datetime

import networkx as nx
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.models import Item
from backend.schemas.analysis import GraphArcView, GraphNodeView, ReplyGraphView


def build_reply_graph(session: Session, since: datetime, maximum_nodes: int) -> ReplyGraphView:
    """Return the largest conversations since a date: their authors and their arcs.

    `order_n` and `size_m` describe the whole graph, even when only a part of it
    is returned: a drawing with thousands of points would be impossible to read.
    """
    graph = _load_graph(session, since)
    shown_authors = _choose_authors_to_show(graph, maximum_nodes)
    shown_graph = graph.subgraph(shown_authors)

    # The numbers of replies come from the whole graph, not from the shown part.
    nodes = [
        GraphNodeView(
            author_code=author,
            replies_received=graph.in_degree(author, weight="reply_count"),
            replies_sent=graph.out_degree(author, weight="reply_count"),
        )
        for author in shown_authors
    ]
    arcs = [
        GraphArcView(source=source, target=target, reply_count=reply_count)
        for source, target, reply_count in shown_graph.edges(data="reply_count")
    ]
    return ReplyGraphView(
        order_n=graph.number_of_nodes(), size_m=graph.number_of_edges(), nodes=nodes, arcs=arcs
    )


def _load_graph(session: Session, since: datetime) -> nx.DiGraph:
    """Build the whole graph. The database counts the replies of each pair."""
    query = (
        select(Item.author_code, Item.reply_to_author_code, func.count(Item.id))
        .where(
            Item.published_at >= since,
            Item.author_code.is_not(None),
            Item.reply_to_author_code.is_not(None),
        )
        .group_by(Item.author_code, Item.reply_to_author_code)
    )
    graph = nx.DiGraph()
    for author, replied_to, reply_count in session.execute(query):
        # People often reply to themselves to write a long message in several
        # posts. That would be a loop, which a *graphe simple* does not have.
        if author != replied_to:
            graph.add_edge(author, replied_to, reply_count=reply_count)
    return graph


def _choose_authors_to_show(graph: nx.DiGraph, maximum_nodes: int) -> list[str]:
    """Return the authors of the largest conversations, up to `maximum_nodes`.

    Showing simply the most popular authors would not work: the people who replied
    to them would be missing, and the drawing would be a cloud of lonely points.
    So we take one conversation after the other, starting with the largest.
    """
    # A conversation is a *composante connexe*: a group of authors linked by
    # replies, whatever the direction of the arrows.
    links = graph.to_undirected(as_view=True)
    conversations = sorted(
        nx.connected_components(links),
        key=lambda authors: (-len(authors), min(authors)),
    )

    shown_authors: list[str] = []
    for conversation in conversations:
        # Start from the central author and move away step by step. If there is no
        # room for everyone, the authors already chosen are still linked together.
        central_author = _find_most_connected(graph, conversation)
        from_center_to_edge = [central_author]
        for _, neighbour in nx.bfs_edges(links, central_author):
            from_center_to_edge.append(neighbour)

        free_places = maximum_nodes - len(shown_authors)
        shown_authors.extend(from_center_to_edge[:free_places])
        if len(shown_authors) == maximum_nodes:
            break
    return shown_authors


def _find_most_connected(graph: nx.DiGraph, authors: set[str]) -> str:
    """Return the author with the highest *degré* (number of arcs).

    The author code settles the ties, so that the drawing does not change at each
    refresh.
    """
    return min(authors, key=lambda author: (-graph.degree(author), author))
