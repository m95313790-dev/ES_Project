"""Typed, environment-driven application settings."""

from __future__ import annotations

from functools import lru_cache
from typing import Literal
from zoneinfo import ZoneInfo

from pydantic import Field, field_validator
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

    # --- Identity, tokens, cookies, CSRF (F-002 / ADR-0002) ---
    jwt_secret: str = "development-only-secret-change-me-please-32b"
    jwt_algorithm: Literal["HS256"] = "HS256"
    jwt_issuer: str = "digital-library"
    jwt_audience: str = "digital-library-clients"

    access_token_minutes: int = Field(default=60, ge=1)
    refresh_idle_days: int = Field(default=14, ge=1)
    refresh_absolute_days: int = Field(default=30, ge=1)
    refresh_reuse_grace_seconds: int = Field(default=60, ge=0)
    verification_token_hours: int = Field(default=24, ge=1)
    reset_token_minutes: int = Field(default=30, ge=1)

    access_cookie_name: str = "dl_access"
    refresh_cookie_name: str = "dl_refresh"
    csrf_cookie_name: str = "dl_csrf"
    csrf_header_name: str = "X-CSRF-Token"
    frontend_base_url: str = "http://localhost:5173"
    #: Built Vue SPA output; relative paths resolve from the repository root (F-017).
    frontend_dist_dir: str = "frontend/dist"

    # --- Email adapter / outbox (F-002 / ADR-0003) ---
    smtp_host: str = "localhost"
    smtp_port: int = Field(default=1025, ge=1, le=65_535)
    smtp_username: str = ""
    smtp_password: str = ""
    email_from: str = "noreply@library.local"
    outbox_max_attempts: int = Field(default=3, ge=1)

    @field_validator("jwt_secret")
    @classmethod
    def _require_jwt_secret_length(cls, value: str) -> str:
        if len(value) < 32:
            raise ValueError("jwt_secret must contain at least 32 characters")
        return value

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
