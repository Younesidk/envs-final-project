"""Page "Vue d'ensemble": the question of the veille and its main indicators.

Course: step 1, *définir les besoins* (the question and the decision-maker), then
the measures of *e-réputation* (mentions, part de voix, tonalité).
"""

from datetime import datetime, timedelta

import pandas as pd
import streamlit as st

from frontend import api_client
from frontend.api_client import JsonObject
from frontend.components.chart_block import show_chart
from frontend.components.colours import load_brand_colours
from frontend.components.formatting import (
    LOCAL_TIMEZONE,
    format_count,
    format_elapsed_time,
    format_number,
    format_percent,
    keep_punctuation_attached,
    read_api_time,
    share_in_percent,
)
from frontend.components.labels import label_of_source_type, label_of_tone, label_of_watch_type
from frontend.components.language import say, show_french_content_notice
from frontend.components.live_refresh import draw_with_refresh
from frontend.components.mention_charts import (
    mentions_over_time_chart,
    share_of_voice_chart,
    tone_chart,
    watch_types_chart,
)
from frontend.components.messages import friendly_api_errors, show_empty_period
from frontend.components.period import selected_period


def show() -> None:
    """Draw the page."""
    st.title(say("Vue d'ensemble", "Overview"))
    with friendly_api_errors():
        _show_research_plan(api_client.get_watch_sheet())
        draw_with_refresh(_show_indicators)


def _show_research_plan(watch_sheet: JsonObject) -> None:
    """Remind everyone of the question: indicators only make sense next to it."""
    with st.container(border=True):
        st.subheader(keep_punctuation_attached(watch_sheet["question"]))
        st.write(say("**Décideur :** ", "**Decision-maker:** ") + watch_sheet["decision_maker"])
        budget = say("Budget : ", "Budget: ") + watch_sheet["budget"]
        scope = say("Périmètre : ", "Scope: ") + watch_sheet["scope"]
        # Two spaces before the line break: this is how Markdown starts a new line.
        st.caption(f"{budget}  \n{scope}")
        show_french_content_notice("Watch sheet")


def _show_indicators() -> None:
    """Draw all the figures. This part runs again at each automatic refresh."""
    # The refresh runs without `show`, so errors must be caught here as well.
    with friendly_api_errors():
        hours = selected_period().hours
        overview = api_client.get_overview(hours)
        if overview["item_count"] == 0:
            show_empty_period()
            return

        _show_key_figures(overview)
        _show_timeline()

        left, right = st.columns(2, gap="large")
        with left:
            _show_share_of_voice(hours)
        with right:
            _show_tone(hours)

        left, right = st.columns(2, gap="large")
        with left:
            _show_watch_types(hours)
        with right:
            _show_formal_and_informal(overview)


def _show_key_figures(overview: JsonObject) -> None:
    analysed_count = overview["item_count"] - overview["not_analysed_count"]
    negative_share = share_in_percent(overview["negative_count"], analysed_count)
    credibility = overview["average_credibility"]

    items, negative, trust, alerts, latest = st.columns(5)
    items.metric(
        say("Publications collectées", "Collected publications"),
        format_number(overview["item_count"]),
    )
    negative.metric(
        say("Tonalité négative", "Negative tone"),
        format_percent(negative_share) if analysed_count else say("Non analysée", "Not analysed"),
        help=say(
            "Part des publications analysées dont le ton est négatif.",
            "Share of the analysed publications that have a negative tone.",
        ),
    )
    trust.metric(
        say("Crédibilité moyenne", "Average credibility"),
        say("Non estimée", "Not estimated")
        if credibility is None
        else f"{format_number(credibility)}/100",
        help=say(
            "Estimation par des règles simples. Voir la page Sources.",
            "Estimate made by simple rules. See the Sources page.",
        ),
    )
    alerts.metric(
        say("Alertes à vérifier", "Alerts to check"), format_number(overview["pending_alert_count"])
    )
    latest.metric(
        say("Dernière publication", "Latest publication"),
        format_elapsed_time(overview["last_item_published_at"]),
    )

    if overview["not_analysed_count"]:
        waiting = format_count(overview["not_analysed_count"], "publication", "publications")
        st.caption(say(f"En attente d'analyse : {waiting}.", f"Waiting for analysis: {waiting}."))


def _show_timeline() -> None:
    period = selected_period()
    points = api_client.get_timeline(period.hours, period.slice_minutes)

    moments_by_brand: dict[str, list[tuple[datetime, int]]] = {}
    for point in points:
        moment = read_api_time(point["slice_start"])
        moments_by_brand.setdefault(point["brand"], []).append((moment, point["mention_count"]))

    now = datetime.now(LOCAL_TIMEZONE)
    show_chart(
        say(
            "Nombre de mentions par marque au fil du temps",
            "Number of mentions per brand over time",
        ),
        say(
            "Une publication qui cite deux marques compte pour chacune des deux.",
            "A publication that names two brands counts for both of them.",
        ),
        mentions_over_time_chart(
            moments_by_brand,
            load_brand_colours(),
            period.slice_minutes,
            # One slice more on the left: the oldest one may start before the period.
            time_range=(now - timedelta(hours=period.hours, minutes=period.slice_minutes), now),
        ),
        pd.DataFrame(
            {
                say("Début", "Start"): [
                    read_api_time(point["slice_start"]).strftime("%d/%m/%Y %H:%M")
                    for point in points
                ],
                say("Marque", "Brand"): [point["brand"] for point in points],
                "Mentions": [point["mention_count"] for point in points],
            }
        ),
    )


def _show_share_of_voice(hours: int) -> None:
    shares = api_client.get_share_of_voice(hours)
    show_chart(
        say("Part de voix de chaque marque", "Share of voice of each brand"),
        say(
            "Part de la conversation : mentions de la marque sur le total des mentions.",
            "Share of the conversation: mentions of the brand out of all mentions.",
        ),
        share_of_voice_chart(shares, load_brand_colours()),
        pd.DataFrame(
            {
                say("Marque", "Brand"): [share["brand"] for share in shares],
                "Mentions": [share["mention_count"] for share in shares],
                say("Part de voix", "Share of voice"): [
                    format_percent(share["share_percent"]) for share in shares
                ],
            }
        ),
    )


def _show_tone(hours: int) -> None:
    brand_tones = api_client.get_tone_by_brand(hours)
    show_chart(
        say("Tonalité des publications par marque", "Tone of the publications per brand"),
        say(
            "E-réputation, estimée par un modèle de langue. Entre parenthèses : "
            "nombre de publications analysées.",
            "E-reputation, estimated by a language model. In brackets: number of analysed "
            "publications.",
        ),
        tone_chart(brand_tones),
        pd.DataFrame(
            {
                say("Marque", "Brand"): [tone["brand"] for tone in brand_tones],
                label_of_tone("negative"): [tone["negative_count"] for tone in brand_tones],
                label_of_tone("neutral"): [tone["neutral_count"] for tone in brand_tones],
                label_of_tone("positive"): [tone["positive_count"] for tone in brand_tones],
            }
        ),
    )


def _show_watch_types(hours: int) -> None:
    watch_types = api_client.get_watch_types(hours)
    show_chart(
        say(
            "Nombre de publications par type de veille", "Number of publications per type of watch"
        ),
        say(
            "Classement automatique d'après les mots de la fiche de veille. Sans aucun mot "
            "reconnu, une publication va dans le type par défaut de la fiche.",
            "Sorted automatically with the words of the watch sheet. A publication without any "
            "known word goes to the default type of the sheet.",
        ),
        watch_types_chart(watch_types),
        pd.DataFrame(
            {
                say("Type de veille", "Type of watch"): [
                    label_of_watch_type(row["watch_type"]) for row in watch_types
                ],
                "Publications": [row["item_count"] for row in watch_types],
            }
        ),
    )


def _show_formal_and_informal(overview: JsonObject) -> None:
    """Show two numbers: a chart would add nothing to a comparison of two values."""
    st.subheader(say("Sources formelles et informelles", "Formal and informal sources"))
    st.caption(
        say(
            "La presse sert à confirmer ou à contredire ce que disent les réseaux sociaux.",
            "The press helps to confirm or contradict what social networks say.",
        )
    )

    formal, informal = st.columns(2)
    _show_source_type_share(formal, "formal", overview)
    _show_source_type_share(informal, "informal", overview)


def _show_source_type_share(
    column: st.delta_generator.DeltaGenerator, source_type: str, overview: JsonObject
) -> None:
    count = overview[f"{source_type}_count"]
    share = share_in_percent(count, overview["item_count"])
    with column.container(border=True):
        st.metric(label_of_source_type(source_type), format_percent(share))
        st.caption(format_count(count, "publication", "publications"))
