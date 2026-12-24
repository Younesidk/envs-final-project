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
from frontend.components.language import say
from frontend.components.live_refresh import draw_with_refresh
from frontend.components.messages import friendly_api_errors
from frontend.components.trend_chart import trend_chart

# More terms would not fit on a projected screen. The table gives them all.
TERMS_IN_CHART = 10


def show() -> None:
    """Draw the page."""
    st.title(say("Signaux faibles", "Weak signals"))
    st.write(
        say(
            "Un signal faible est un indice encore discret, qui peut annoncer un changement. "
            "L'application repère les termes plus fréquents que d'habitude, de la plus forte "
            "hausse à la plus faible. Ce sont des **candidats à vérifier par un humain** : une "
            "hausse peut aussi venir d'une plaisanterie, d'une publicité ou du hasard.",
            "A weak signal (*signal faible*) is a clue that is still discreet and may announce "
            "a change. The app finds the terms used more often than usual, strongest rise "
            "first. They are **candidates to be checked by a human**: a rise can also come "
            "from a joke, an advertisement or chance.",
        )
    )
    draw_with_refresh(_show_trends)


def _show_trends() -> None:
    with friendly_api_errors():
        trends = api_client.get_trends()
        if not trends:
            st.info(
                say(
                    "Aucun terme en hausse pour le moment. L'analyse a besoin de quelques "
                    "heures de collecte pour connaître le niveau habituel de chaque terme.",
                    "No rising term for now. The analysis needs a few hours of collection to "
                    "know the usual level of each term.",
                )
            )
            return

        calculated_at = format_date_time(trends[0]["calculated_at"])
        show_chart(
            say(
                "Termes en hausse : fréquence récente et fréquence habituelle",
                "Rising terms: recent frequency and usual frequency",
            ),
            say(
                f"Calcul du {calculated_at}. Un auteur compte une seule fois par terme, même "
                "s'il le répète. Les durées comparées sont réglées dans la fiche de veille.",
                f"Calculated on {calculated_at}. An author counts only once per term, even when "
                "repeating it. The compared durations are set in the watch sheet.",
            ),
            trend_chart(trends[:TERMS_IN_CHART]),
            _build_trend_table(trends),
        )
        st.caption(
            say(
                "Une hausse importante crée une alerte, à confirmer ou à rejeter dans la page "
                "Alertes.",
                "A large rise creates an alert, to confirm or reject on the Alerts page.",
            )
        )


def _build_trend_table(trends: list[JsonObject]) -> pd.DataFrame:
    return pd.DataFrame(
        {
            say("Terme", "Term"): [trend["term"] for trend in trends],
            say("Maintenant", "Now"): [trend["recent_count"] for trend in trends],
            say("D'habitude", "Usually"): [
                format_number(trend["usual_count"], 1) for trend in trends
            ],
            say("Hausse", "Rise"): [
                f"× {format_number(trend['rising_ratio'], 1)}" for trend in trends
            ],
        }
    )
