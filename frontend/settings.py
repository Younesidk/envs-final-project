"""The one technical setting of the frontend: the address of the API.

The backend has its own settings file. This one is separate because the frontend
never imports `backend` (MVC: the views only know the HTTP API).
"""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_FOLDER = Path(__file__).resolve().parents[1]


class FrontendSettings(BaseSettings):
    """`VEILLE_API_URL`, from the environment or the `.env` file, fills `api_url`."""

    model_config = SettingsConfigDict(
        env_prefix="VEILLE_", env_file=PROJECT_FOLDER / ".env", extra="ignore"
    )

    api_url: str = "http://127.0.0.1:8000"


@lru_cache
def get_frontend_settings() -> FrontendSettings:
    """Return the settings. They are read once, then remembered."""
    return FrontendSettings()
