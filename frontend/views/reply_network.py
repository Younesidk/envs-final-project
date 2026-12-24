"""Page "Réseau": who replies to whom, as a directed graph.

Course: Chapter 3, §4.4, *graphe orienté* G = (V, E), with its *ordre* n = |V| and
its *taille* m = |E|.
"""

import pandas as pd
import streamlit as st

from frontend import api_client
from frontend.api_client import JsonObject
from frontend.components.chart_block import show_chart
from frontend.components.formatting import format_number
from frontend.components.language import say
from frontend.components.messages import friendly_api_errors
from frontend.components.period import selected_period
from frontend.components.reply_graph_chart import reply_graph_chart, short_code

FEWEST_AUTHORS = 20
MOST_AUTHORS = 100
DEFAULT_AUTHORS = 40


def show() -> None:
    """Draw the page."""
    st.title(say("Réseau des réponses", "Reply network"))
    _explain_directed_graphs()
    maximum_nodes = st.slider(
        say("Nombre maximal d'auteurs dessinés", "Maximum number of authors drawn"),
        FEWEST_AUTHORS,
        MOST_AUTHORS,
        DEFAULT_AUTHORS,
        step=10,
        width=400,
        # With a key, the choice survives a change of language.
        key="maximum_authors",
    )
    with friendly_api_errors():
        graph = api_client.get_reply_graph(selected_period().hours, maximum_nodes)
        if not graph["arcs"]:
            st.info(
                say(
                    "Aucune donnée pour cette période : aucune réponse entre auteurs n'a été "
                    "collectée. Choisissez une période plus longue dans la barre latérale.",
                    "No data for this period: no reply between authors was collected. Choose a "
                    "longer period in the sidebar.",
                )
            )
            return

        _show_graph_measures(graph)
        drawn_count = format_number(len(graph["nodes"]))
        author_count = format_number(graph["order_n"])
        show_chart(
            say("Réponses entre auteurs", "Replies between authors"),
            say(
                f"{drawn_count} auteurs dessinés sur {author_count}. Plus un point est gros, "
                "plus l'auteur reçoit de réponses. Les cinq auteurs les plus sollicités portent "
                "le début de leur code.",
                f"{drawn_count} authors drawn out of {author_count}. The larger the point, the "
                "more replies the author receives. The five most answered authors show the "
                "beginning of their code.",
            ),
            reply_graph_chart(graph),
            _build_author_table(graph),
        )
        st.caption(
            say(
                "Les auteurs sont désignés par un code, jamais par leur nom : l'objectif est "
                "d'observer la conversation, pas de surveiller des personnes.",
                "Authors are shown by a code, never by their name: the aim is to observe the "
                "conversation, not to watch people.",
            )
        )


def _explain_directed_graphs() -> None:
    st.write(
        say(
            "Un **graphe orienté** G = (V, E) relie des sommets par des flèches, appelées arcs. "
            "Ici, chaque sommet est un auteur, et un arc de A vers B signifie « A a répondu à "
            "B ». Le sens compte : répondre à quelqu'un n'implique pas de recevoir sa réponse.",
            "A **directed graph** (*graphe orienté*) G = (V, E) links vertices with arrows, "
            'called arcs. Here, each vertex is an author, and an arc from A to B means "A '
            'replied to B". The direction matters: replying to someone does not mean getting '
            "a reply back.",
        )
    )


def _show_graph_measures(graph: JsonObject) -> None:
    most_answered = max(graph["nodes"], key=lambda node: node["replies_received"])

    author = short_code(most_answered["author_code"])

    order, size, most_answered_column = st.columns(3)
    order.metric(
        say("Ordre : n = |V| (auteurs)", "Order: n = |V| (authors)"),
        format_number(graph["order_n"]),
    )
    size.metric(
        say("Taille : m = |E| (arcs)", "Size: m = |E| (arcs)"), format_number(graph["size_m"])
    )
    most_answered_column.metric(
        say(f"Réponses reçues par l'auteur {author}", f"Replies received by author {author}"),
        format_number(most_answered["replies_received"]),
        help=say(
            "L'auteur le plus sollicité de la période.", "The most answered author of the period."
        ),
    )


def _build_author_table(graph: JsonObject) -> pd.DataFrame:
    most_answered_first = sorted(
        graph["nodes"], key=lambda node: node["replies_received"], reverse=True
    )
    return pd.DataFrame(
        {
            say("Auteur", "Author"): [
                short_code(node["author_code"]) for node in most_answered_first
            ],
            say("Réponses reçues", "Replies received"): [
                node["replies_received"] for node in most_answered_first
            ],
            say("Réponses envoyées", "Replies sent"): [
                node["replies_sent"] for node in most_answered_first
            ],
        }
    )
