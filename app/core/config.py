"""Typed, environment-driven application settings."""

from __future__ import annotations

from functools import lru_cache
from typing import Literal
from zoneinfo import ZoneInfo

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

Environment = Literal["development", "test", "production"]
LogLevel = Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]


class Settings(BaseSettings):
    """Settings resolved from `LIBRARY_*` environment variables and `.env`.

    The file values are loaded relative to the process working directory, which is the
    repository root for local development and tests.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="LIBRARY_",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = "Digital Library Management System"
    app_version: str = "0.1.0"
    environment: Environment = "development"
    debug: bool = False
    log_level: LogLevel = "INFO"

    api_v1_prefix: str = "/api/v1"

    database_url: str = "sqlite+pysqlite:///./library_dev.db"

    #: IANA timezone used to interpret due dates and fine calculations.
    timezone: str = "Asia/Tehran"

    @field_validator("database_url")
    @classmethod
    def _require_database_url(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("database_url must not be blank")
        if "://" not in value:
            raise ValueError("database_url must be a SQLAlchemy URL, e.g. sqlite+pysqlite:///./db")
        return value

    @field_validator("api_v1_prefix")
    @classmethod
    def _normalize_api_prefix(cls, value: str) -> str:
        if not value.startswith("/"):
            raise ValueError("api_v1_prefix must start with '/'")
        return value.rstrip("/") or "/"

    @field_validator("timezone")
    @classmethod
    def _require_iana_timezone(cls, value: str) -> str:
        try:
            ZoneInfo(value)
        except (KeyError, ValueError) as exc:
            raise ValueError(f"Unknown IANA timezone: {value!r}") from exc
        return value


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return the process-wide settings instance."""
    return Settings()
