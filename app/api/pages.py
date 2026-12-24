"""Browser entry points for the Vue SPA; no API contract or business logic lives here (F-017)."""

from __future__ import annotations

import logging
from pathlib import Path

from fastapi import APIRouter, Request, status
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse, Response

from app.api.deps import get_settings_from_app
from app.core.config import Settings
from app.core.errors import error_envelope

logger = logging.getLogger(__name__)

router = APIRouter(tags=["demo pages"])

_PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _dist_dir(settings: Settings) -> Path:
    path = Path(settings.frontend_dist_dir)
    return path if path.is_absolute() else _PROJECT_ROOT / path


def _spa_page(suffix: str, request: Request) -> Response:
    settings = get_settings_from_app(request)

    if settings.environment != "production":
        base = settings.frontend_base_url.rstrip("/")
        return RedirectResponse(
            url=f"{base}{suffix}", status_code=status.HTTP_307_TEMPORARY_REDIRECT
        )

    index = _dist_dir(settings) / "index.html"
    if not index.is_file():
        logger.error("Vue SPA build is missing at %s", index)
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content=error_envelope(
                "service_unavailable", "The web interface is not available. Please try again later."
            ),
        )
    return HTMLResponse(content=index.read_text(encoding="utf-8"))


@router.get("/login", response_class=HTMLResponse, include_in_schema=False)
def login_page(request: Request) -> Response:
    """Send the browser to the sign-in view of the frontend application."""
    return _spa_page("/login", request)


@router.get("/register", response_class=HTMLResponse, include_in_schema=False)
def register_page(request: Request) -> Response:
    """Send the browser to the sign-up view of the frontend application."""
    return _spa_page("/register", request)
