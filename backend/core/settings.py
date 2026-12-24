"""Technical settings: where the database, the queue and the API live.

These values depend on the computer that runs the app, so they come from
environment variables (or a `.env` file). What we *watch* is a different matter:
it lives in `config/watch_sheet.yaml`.
"""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_FOLDER = Path(__file__).resolve().parents[2]

# Good enough to try the app. Everybody can read it here, so it protects nobody.
PUBLIC_AUTHOR_CODE_SECRET = "change-me"


class Settings(BaseSettings):
    """All technical settings. `VEILLE_DATABASE_URL` fills `database_url`, etc."""

    model_config = SettingsConfigDict(
        env_prefix="VEILLE_", env_file=PROJECT_FOLDER / ".env", extra="ignore"
    )

    # 127.0.0.1 means "this computer", like localhost. We avoid the word localhost
    # because Windows first tries IPv6 for it and loses 2 seconds per connection.
    database_url: str = "postgresql+psycopg://veille:veille@127.0.0.1:5433/veille"
    kafka_servers: str = "127.0.0.1:9092"
    api_url: str = "http://127.0.0.1:8000"
    author_code_secret: str = PUBLIC_AUTHOR_CODE_SECRET
    watch_sheet_path: Path = PROJECT_FOLDER / "config" / "watch_sheet.yaml"


@lru_cache
def get_settings() -> Settings:
    """Return the settings. They are read once, then remembered."""
    return Settings()
