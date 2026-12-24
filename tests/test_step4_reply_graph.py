"""Tests of step 4: the graph of replies (Chapter 3, §4.4)."""

from datetime import timedelta
from itertools import count

import pytest

from backend.core.clock import now_utc
from backend.models import Item
from backend.pipelines.step4_analyse import build_reply_graph

NOW = now_utc()
YESTERDAY = NOW - timedelta(days=1)
item_numbers = count()


def create_reply(author, replied_to, published_at=NOW):
    number = next(item_numbers)
    return Item(
        external_id=f"item-{number}",
        source_type="informal",
        source_name="Bluesky",
        url="https://example.com",
        text="Texte",
        published_at=published_at,
        collected_at=published_at,
        watch_type="sociétale",
        text_fingerprint=str(number),
        author_code=author,
        reply_to_author_code=replied_to,
    )


@pytest.fixture
def build(sessions):
    def save_and_build(*items, maximum_nodes=10):
        with sessions() as session:
            session.add_all(items)
            session.commit()
            return build_reply_graph(session, YESTERDAY, maximum_nodes)

    return save_and_build


def test_repeated_replies_make_one_arc_with_a_weight(build):
    graph = build(create_reply("a", "b"), create_reply("a", "b"), create_reply("b", "a"))
    assert (graph.order_n, graph.size_m) == (2, 2)
    weights = {(arc.source, arc.target): arc.reply_count for arc in graph.arcs}
    assert weights == {("a", "b"): 2, ("b", "a"): 1}
    node_a = next(node for node in graph.nodes if node.author_code == "a")
    assert (node_a.replies_sent, node_a.replies_received) == (2, 1)


def test_an_author_who_replies_to_themselves_makes_no_loop(build):
    graph = build(create_reply("a", "a"), create_reply("b", "c"))
    assert (graph.order_n, graph.size_m) == (2, 1)
    assert {node.author_code for node in graph.nodes} == {"b", "c"}


def test_ordinary_posts_and_old_replies_are_not_in_the_graph(build):
    last_week = NOW - timedelta(days=7)
    graph = build(create_reply("a", None), create_reply("b", "c", published_at=last_week))
    assert (graph.order_n, graph.size_m, graph.nodes, graph.arcs) == (0, 0, [], [])


def test_the_largest_conversation_is_shown_first(build):
    star = [create_reply(f"fan-{number}", "star") for number in range(5)]
    small_talk = create_reply("a", "b")
    graph = build(*star, small_talk, maximum_nodes=3)
    assert graph.nodes[0].author_code == "star"
    # Every author shown is linked to another one: no lonely point.
    assert len(graph.arcs) == 2
    assert {arc.target for arc in graph.arcs} == {"star"}
    # The order, the size and the numbers of replies still describe everything.
    assert (graph.order_n, graph.size_m) == (8, 6)
    assert graph.nodes[0].replies_received == 5
