"""Page "Sources": how much each source can be trusted.

Course: step 4, *critères de l'information* (Chapter 3, §1.2): fiabilité,
réputation, objectivité, exactitude, actualité. The rules behind the marks are in
the backend, step 4. If they change, update the texts of this page.
"""

import pandas as pd
import streamlit as st

from frontend import api_client
from frontend.api_client import JsonObject
from frontend.components.chart_block import show_chart
from frontend.components.credibility_chart import credibility_chart
from frontend.components.formatting import format_number
from frontend.components.labels import (
    CREDIBILITY_CRITERIA_LABELS,
    label_of_criterion,
    label_of_source_type,
)
from frontend.components.language import say
from frontend.components.messages import friendly_api_errors, show_empty_period
from frontend.components.period import selected_period


def show() -> None:
    """Draw the page."""
    st.title(say("Crédibilité des sources", "Credibility of the sources"))
    st.warning(
        say(
            "Ces notes sont des **estimations**, pas des faits. La fiabilité et la réputation "
            "sont un jugement de l'équipe, écrit dans la fiche de veille. L'objectivité, "
            "l'exactitude et l'actualité sont calculées par des règles simples sur chaque "
            "publication.",
            "These marks are **estimates**, not facts. Reliability and reputation are a "
            "judgement of the team, written in the watch sheet. Objectivity, accuracy and "
            "freshness are calculated by simple rules on each publication.",
        )
    )
    with friendly_api_errors():
        sources = api_client.get_source_credibility(selected_period().hours)
        if not sources:
            show_empty_period()
            return

        most_credible_first = sorted(sources, key=lambda s: s["credibility"], reverse=True)
        show_chart(
            say(
                "Note moyenne de chaque source, de 1 à 5, pour les cinq critères du cours",
                "Average mark of each source, from 1 to 5, for the five criteria of the course",
            ),
            say(
                "De la source la plus crédible à la moins crédible. Plus le bleu est "
                "intense, plus la note est haute.",
                "From the most credible source to the least credible. The stronger the blue, "
                "the higher the mark.",
            ),
            credibility_chart(most_credible_first),
            _build_marks_table(most_credible_first),
        )
        _show_global_marks(most_credible_first)
        _show_criteria_definitions()


def _show_global_marks(sources: list[JsonObject]) -> None:
    credibility_column = say("Crédibilité", "Credibility")
    st.subheader(
        say(
            "Crédibilité globale estimée, de 0 à 100",
            "Estimated overall credibility, from 0 to 100",
        )
    )
    st.dataframe(
        pd.DataFrame(
            {
                "Source": [source["source_name"] for source in sources],
                "Type": [label_of_source_type(source["source_type"]) for source in sources],
                "Publications": [source["item_count"] for source in sources],
                credibility_column: [source["credibility"] for source in sources],
            }
        ),
        hide_index=True,
        height="content",
        column_config={
            credibility_column: st.column_config.ProgressColumn(
                min_value=0, max_value=100, format="%d", width="large"
            )
        },
    )


def _show_criteria_definitions() -> None:
    with st.expander(
        say("Que veulent dire les cinq critères ?", "What do the five criteria mean?")
    ):
        st.markdown(
            say(
                "- **Fiabilité** : peut-on faire confiance à la source ? Note fixée par "
                "l'équipe.\n"
                "- **Réputation** : est-elle reconnue ? Note fixée par l'équipe.\n"
                "- **Objectivité** : le style est-il calme ? Un ton très marqué, des points "
                "d'exclamation ou des mots en capitales font baisser la note.\n"
                "- **Exactitude** : combien de sources de presse confirment l'information ?\n"
                "- **Actualité** : la publication était-elle récente au moment de la collecte ?",
                "- **Reliability**: can the source be trusted? Mark set by the team.\n"
                "- **Reputation**: is it well known and respected? Mark set by the team.\n"
                "- **Objectivity**: is the style calm? A very strong tone, exclamation marks "
                "or words in capitals lower the mark.\n"
                "- **Accuracy**: how many press sources confirm the information?\n"
                "- **Freshness**: was the publication recent when it was collected?",
            )
        )


def _build_marks_table(sources: list[JsonObject]) -> pd.DataFrame:
    table = pd.DataFrame({"Source": [source["source_name"] for source in sources]})
    for name in CREDIBILITY_CRITERIA_LABELS:
        table[label_of_criterion(name)] = [
            format_number(source[name], decimals=1) for source in sources
        ]
    return table
