"""Messages shown instead of the data: nothing found, or the API has a problem."""

from collections.abc import Iterator
from contextlib import contextmanager

import streamlit as st

from frontend.api_client import ApiRefusedRequestError, ApiUnavailableError
from frontend.components.language import is_english, say

START_API_COMMAND = "uv run uvicorn backend.main:app"

# The API explains its errors in French. These are the same explanations for an
# English reader, by error code (see backend/controllers/errors.py).
ENGLISH_ERROR_EXPLANATIONS = {
    404: "This alert or brief does not exist.",
    422: "The request is invalid: one of the values must be corrected.",
    503: "The database cannot be reached. Check that Docker is running, then try again.",
}


@contextmanager
def friendly_api_errors() -> Iterator[None]:
    """Show a clear explanation when the API fails inside the `with` block.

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
        say(
            "Aucune donnée pour cette période. Choisissez une période plus longue dans la "
            "barre latérale, ou vérifiez que la collecte est démarrée.",
            "No data for this period. Choose a longer period in the sidebar, or check that "
            "the collection is running.",
        )
    )


def _show_api_unavailable() -> None:
    st.error(
        say(
            "Impossible de joindre l'API : les données ne peuvent pas être affichées.",
            "The API cannot be reached: the data cannot be shown.",
        )
    )
    st.write(
        say(
            "Démarrez-la dans un terminal, depuis le dossier du projet, puis rechargez la page :",
            "Start it in a terminal, from the project folder, then reload the page:",
        )
    )
    st.code(START_API_COMMAND, language="bash")


def _show_refused_request(error: ApiRefusedRequestError) -> None:
    code = error.status_code
    if is_english():
        explanation = ENGLISH_ERROR_EXPLANATIONS.get(code, "Read the API terminal to know more.")
        st.error(f"The API could not answer (code {code}). {explanation}")
        return

    explanation = error.french_message or "Lisez le terminal de l'API pour en savoir plus."
    st.error(f"L'API n'a pas pu répondre (code {code}). {explanation}")
