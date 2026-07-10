"""
Centralized application configuration.

We use pydantic-settings so config is validated at startup (fail fast,
not three hours into a bot session), typed, and loaded from a single
.env file rather than scattered os.environ calls throughout the codebase.

get_settings() is cached with lru_cache so the .env file is parsed once
per process, and the same Settings instance can be injected wherever needed.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Strongly-typed application settings, loaded from environment / .env."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    bot_token: str = Field(..., alias="BOT_TOKEN")
    memory_group_id: int = Field(..., alias="MEMORY_GROUP_ID")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    data_directory: Path = Field(default=Path("data"), alias="DATA_DIRECTORY")

    @property
    def voices_directory(self) -> Path:
        return self.data_directory / "voices"

    @property
    def files_directory(self) -> Path:
        return self.data_directory / "files"

    @property
    def texts_directory(self) -> Path:
        return self.data_directory / "texts"

    @property
    def logs_directory(self) -> Path:
        return Path("logs")


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return a cached Settings instance (parsed once per process)."""
    return Settings()  # type: ignore[call-arg]  # values come from .env