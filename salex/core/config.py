# salex_backend/core/config.py
"""
Application settings and environment configuration.
"""

from pydantic import AnyUrl, BaseSettings


class Settings(BaseSettings):
    """Global application settings loaded from environment (.env)."""

    BOT_TOKEN: str
    DATABASE_URL: AnyUrl

    AI_API_KEY: str | None = None

    TAPAZ_API_BASE_URL: str | None = None
    LALAFO_API_BASE_URL: str | None = None

    CHROME_DRIVER_PATH: str | None = None

    LOG_LEVEL: str = "INFO"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()