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
from frontend.components.labels import SOURCE_TYPE_LABELS, TONE_LABELS
from frontend.components.mention_charts import (
    MINUTES_PER_DAY,
    mentions_over_time_chart,
    tone_chart,
)
from frontend.components.messages import friendly_api_errors

HISTORY_LENGTHS = {30: "30 jours", 90: "3 mois", 365: "1 an"}
TONE_COUNT_NAMES = ("positive_count", "neutral_count", "negative_count")


def show() -> None:
    """Draw the page."""
    st.title("Mémoire de la veille")
    st.write(
        "Les textes des publications expirent après la durée fixée dans la fiche de veille. "
        "Seuls les totaux par jour sont gardés longtemps : ils servent de point de comparaison "
        "pour une prochaine veille."
    )
    days = st.segmented_control(
        "Historique",
        options=list(HISTORY_LENGTHS),
        default=30,
        required=True,
        format_func=HISTORY_LENGTHS.get,
    )
    with friendly_api_errors():
        indicators = api_client.get_history(days)
        if not indicators:
            st.info(
                "Aucune donnée pour cette période : aucun jour n'est encore archivé. "
                "L'archivage est fait par l'étape 6 du traitement."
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
        "Nombre de mentions archivées par jour et par marque",
        "Sources formelles et informelles réunies. Le tableau les distingue.",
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
        "Tonalité archivée par marque",
        "Sur tout l'historique choisi. Entre parenthèses : nombre de publications analysées.",
        tone_chart(brand_tones),
        pd.DataFrame(
            {
                "Marque": [tone["brand"] for tone in brand_tones],
                TONE_LABELS["negative"]: [tone["negative_count"] for tone in brand_tones],
                TONE_LABELS["neutral"]: [tone["neutral_count"] for tone in brand_tones],
                TONE_LABELS["positive"]: [tone["positive_count"] for tone in brand_tones],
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
            "Jour": [format_day(date.fromisoformat(row["day"])) for row in indicators],
            "Marque": [row["brand"] for row in indicators],
            "Type de source": [SOURCE_TYPE_LABELS[row["source_type"]] for row in indicators],
            "Mentions": [row["mention_count"] for row in indicators],
            TONE_LABELS["positive"]: [row["positive_count"] for row in indicators],
            TONE_LABELS["neutral"]: [row["neutral_count"] for row in indicators],
            TONE_LABELS["negative"]: [row["negative_count"] for row in indicators],
        }
    )
