"""Page "Signaux faibles": terms used more often than usual, strongest rise first.

Course: step 4, *analyser les informations*, detection of *signaux faibles*. The
app only proposes candidates: deciding what they mean is the job of a human.
"""

import pandas as pd
import streamlit as st

from frontend import api_client
from frontend.api_client import JsonObject
from frontend.components.chart_block import show_chart
from frontend.components.formatting import format_date_time, format_number
from frontend.components.live_refresh import draw_with_refresh
from frontend.components.messages import friendly_api_errors
from frontend.components.trend_chart import trend_chart

# More terms would not fit on a projected screen. The table gives them all.
TERMS_IN_CHART = 10


def show() -> None:
    """Draw the page."""
    st.title("Signaux faibles")
    st.write(
        "Un signal faible est un indice encore discret, qui peut annoncer un changement. "
        "L'application repère les termes plus fréquents que d'habitude, de la plus forte hausse "
        "à la plus faible. Ce sont des **candidats à vérifier par un humain** : une hausse peut "
        "aussi venir d'une plaisanterie, d'une publicité ou du hasard."
    )
    draw_with_refresh(_show_trends)


def _show_trends() -> None:
    with friendly_api_errors():
        trends = api_client.get_trends()
        if not trends:
            st.info(
                "Aucun terme en hausse pour le moment. L'analyse a besoin de quelques heures "
                "de collecte pour connaître le niveau habituel de chaque terme."
            )
            return

        show_chart(
            "Termes en hausse : fréquence récente et fréquence habituelle",
            f"Calcul du {format_date_time(trends[0]['calculated_at'])}. Un auteur compte une seule "
            "fois par terme, même s'il le répète. Les durées comparées sont réglées dans la "
            "fiche de veille.",
            trend_chart(trends[:TERMS_IN_CHART]),
            _build_trend_table(trends),
        )
        st.caption(
            "Une hausse importante crée une alerte, à confirmer ou à rejeter dans la page Alertes."
        )


def _build_trend_table(trends: list[JsonObject]) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "Terme": [trend["term"] for trend in trends],
            "Maintenant": [trend["recent_count"] for trend in trends],
            "D'habitude": [format_number(trend["usual_count"], 1) for trend in trends],
            "Hausse": [f"× {format_number(trend['rising_ratio'], 1)}" for trend in trends],
        }
    )
