"""Page "Mémoire": the daily indicators kept for the long term.

Course: step 6, *stockage de l'information*. The texts expire, the indicators stay,
so that a future veille can compare itself with the past.
"""

from collections import Counter
from datetime import date, datetime, time, timedelta

import pandas as pd
import streamlit as st

from frontend import api_client
from frontend.api_client import JsonObject
from frontend.components.chart_block import show_chart
from frontend.components.colours import load_brand_colours
from frontend.components.formatting import LOCAL_TIMEZONE, format_day
from frontend.components.labels import label_of_source_type, label_of_tone
from frontend.components.language import say
from frontend.components.mention_charts import (
    MINUTES_PER_DAY,
    mentions_over_time_chart,
    tone_chart,
)
from frontend.components.messages import friendly_api_errors

# Number of days, then its name in French and in English.
HISTORY_LENGTHS = {
    30: ("30 jours", "30 days"),
    90: ("3 mois", "3 months"),
    365: ("1 an", "1 year"),
}
TONE_COUNT_NAMES = ("positive_count", "neutral_count", "negative_count")


def show() -> None:
    """Draw the page."""
    st.title(say("Mémoire de la veille", "Memory of the watch"))
    st.write(
        say(
            "Les textes des publications expirent après la durée fixée dans la fiche de "
            "veille. Seuls les totaux par jour sont gardés longtemps : ils servent de point "
            "de comparaison pour une prochaine veille.",
            "The texts of the publications expire after the time set in the watch sheet. Only "
            "the daily totals are kept for long: a future watch can compare itself with them.",
        )
    )
    days = st.segmented_control(
        say("Historique", "History"),
        options=list(HISTORY_LENGTHS),
        default=30,
        required=True,
        format_func=lambda days: say(*HISTORY_LENGTHS[days]),
        # With a key, the choice survives a change of language.
        key="history_days",
    )
    with friendly_api_errors():
        indicators = api_client.get_history(days)
        if not indicators:
            st.info(
                say(
                    "Aucune donnée pour cette période : aucun jour n'est encore archivé. "
                    "L'archivage est fait par l'étape 6 du traitement.",
                    "No data for this period: no day has been archived yet. Step 6 of the "
                    "pipeline does the archiving.",
                )
            )
            return
        _show_daily_mentions(indicators, days)
        _show_archived_tone(indicators)


def _show_daily_mentions(indicators: list[JsonObject], days: int) -> None:
    # Whole days, until tonight at midnight. Stopping the axis "now" would cut the
    # bar of today, or hide it completely in the morning.
    today = datetime.now(LOCAL_TIMEZONE).date()
    end_of_today = datetime.combine(today + timedelta(days=1), time.min)
    show_chart(
        say(
            "Nombre de mentions archivées par jour et par marque",
            "Number of archived mentions per day and per brand",
        ),
        say(
            "Sources formelles et informelles réunies. Le tableau les distingue.",
            "Formal and informal sources together. The table separates them.",
        ),
        mentions_over_time_chart(
            _add_up_mentions(indicators),
            load_brand_colours(),
            slice_minutes=MINUTES_PER_DAY,
            time_range=(end_of_today - timedelta(days=days), end_of_today),
        ),
        _build_history_table(indicators),
    )


def _show_archived_tone(indicators: list[JsonObject]) -> None:
    brand_tones = _add_up_tones(indicators)
    show_chart(
        say("Tonalité archivée par marque", "Archived tone per brand"),
        say(
            "Sur tout l'historique choisi. Entre parenthèses : nombre de publications analysées.",
            "Over the whole chosen history. In brackets: number of analysed publications.",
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


def _add_up_mentions(indicators: list[JsonObject]) -> dict[str, list[tuple[datetime, int]]]:
    """Return the mentions of each brand per day, all source types together."""
    mentions = Counter()
    for row in indicators:
        mentions[row["brand"], row["day"]] += row["mention_count"]

    moments_by_brand: dict[str, list[tuple[datetime, int]]] = {}
    for (brand, day), mention_count in mentions.items():
        # Noon centres the bar on its day.
        noon = datetime.combine(date.fromisoformat(day), time(hour=12))
        moments_by_brand.setdefault(brand, []).append((noon, mention_count))
    return moments_by_brand


def _add_up_tones(indicators: list[JsonObject]) -> list[JsonObject]:
    """Return one total per brand, in the shape of `BrandToneView`."""
    total_of_brand: dict[str, JsonObject] = {}
    for row in indicators:
        empty_total = {"brand": row["brand"], **dict.fromkeys(TONE_COUNT_NAMES, 0)}
        total = total_of_brand.setdefault(row["brand"], empty_total)
        for name in TONE_COUNT_NAMES:
            total[name] += row[name]
    return list(total_of_brand.values())


def _build_history_table(indicators: list[JsonObject]) -> pd.DataFrame:
    return pd.DataFrame(
        {
            say("Jour", "Day"): [format_day(date.fromisoformat(row["day"])) for row in indicators],
            say("Marque", "Brand"): [row["brand"] for row in indicators],
            say("Type de source", "Source type"): [
                label_of_source_type(row["source_type"]) for row in indicators
            ],
            "Mentions": [row["mention_count"] for row in indicators],
            label_of_tone("positive"): [row["positive_count"] for row in indicators],
            label_of_tone("neutral"): [row["neutral_count"] for row in indicators],
            label_of_tone("negative"): [row["negative_count"] for row in indicators],
        }
    )
