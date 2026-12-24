"""Messages shown instead of the data: nothing found, or the API has a problem."""

from collections.abc import Iterator
from contextlib import contextmanager

import streamlit as st

from frontend.api_client import ApiRefusedRequestError, ApiUnavailableError

START_API_COMMAND = "uv run uvicorn backend.main:app"


@contextmanager
def friendly_api_errors() -> Iterator[None]:
    """Show a French explanation when the API fails inside the `with` block.

    Example:
        with friendly_api_errors():
            st.write(api_client.get_watch_sheet())
    """
    try:
        yield
    except ApiUnavailableError:
        _show_api_unavailable()
    except ApiRefusedRequestError as error:
        _show_refused_request(error)


def show_empty_period() -> None:
    """Say that the chosen period has no data, and what to do about it."""
    st.info(
        "Aucune donnée pour cette période. Choisissez une période plus longue dans la "
        "barre latérale, ou vérifiez que la collecte est démarrée."
    )


def _show_api_unavailable() -> None:
    st.error("Impossible de joindre l'API : les données ne peuvent pas être affichées.")
    st.write("Démarrez-la dans un terminal, depuis le dossier du projet, puis rechargez la page :")
    st.code(START_API_COMMAND, language="bash")


def _show_refused_request(error: ApiRefusedRequestError) -> None:
    explanation = error.french_message or "Lisez le terminal de l'API pour en savoir plus."
    st.error(f"L'API n'a pas pu répondre (code {error.status_code}). {explanation}")
