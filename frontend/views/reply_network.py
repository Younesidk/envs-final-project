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
from frontend.components.messages import friendly_api_errors
from frontend.components.period import selected_period
from frontend.components.reply_graph_chart import reply_graph_chart, short_code

FEWEST_AUTHORS = 20
MOST_AUTHORS = 100
DEFAULT_AUTHORS = 40


def show() -> None:
    """Draw the page."""
    st.title("Réseau des réponses")
    _explain_directed_graphs()
    maximum_nodes = st.slider(
        "Nombre maximal d'auteurs dessinés",
        FEWEST_AUTHORS,
        MOST_AUTHORS,
        DEFAULT_AUTHORS,
        step=10,
        width=400,
    )
    with friendly_api_errors():
        graph = api_client.get_reply_graph(selected_period().hours, maximum_nodes)
        if not graph["arcs"]:
            st.info(
                "Aucune donnée pour cette période : aucune réponse entre auteurs n'a été "
                "collectée. Choisissez une période plus longue dans la barre latérale."
            )
            return

        _show_graph_measures(graph)
        show_chart(
            "Réponses entre auteurs",
            f"{format_number(len(graph['nodes']))} auteurs dessinés sur "
            f"{format_number(graph['order_n'])}. Plus un point est gros, plus l'auteur reçoit "
            "de réponses. Les cinq auteurs les plus sollicités portent le début de leur code.",
            reply_graph_chart(graph),
            _build_author_table(graph),
        )
        st.caption(
            "Les auteurs sont désignés par un code, jamais par leur nom : l'objectif est "
            "d'observer la conversation, pas de surveiller des personnes."
        )


def _explain_directed_graphs() -> None:
    st.write(
        "Un **graphe orienté** G = (V, E) relie des sommets par des flèches, appelées arcs. "
        "Ici, chaque sommet est un auteur, et un arc de A vers B signifie « A a répondu à B ». "
        "Le sens compte : répondre à quelqu'un n'implique pas de recevoir sa réponse."
    )


def _show_graph_measures(graph: JsonObject) -> None:
    most_answered = max(graph["nodes"], key=lambda node: node["replies_received"])

    order, size, most_answered_column = st.columns(3)
    order.metric("Ordre : n = |V| (auteurs)", format_number(graph["order_n"]))
    size.metric("Taille : m = |E| (arcs)", format_number(graph["size_m"]))
    most_answered_column.metric(
        f"Réponses reçues par l'auteur {short_code(most_answered['author_code'])}",
        format_number(most_answered["replies_received"]),
        help="L'auteur le plus sollicité de la période.",
    )


def _build_author_table(graph: JsonObject) -> pd.DataFrame:
    most_answered_first = sorted(
        graph["nodes"], key=lambda node: node["replies_received"], reverse=True
    )
    return pd.DataFrame(
        {
            "Auteur": [short_code(node["author_code"]) for node in most_answered_first],
            "Réponses reçues": [node["replies_received"] for node in most_answered_first],
            "Réponses envoyées": [node["replies_sent"] for node in most_answered_first],
        }
    )
