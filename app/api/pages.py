"""Static demo page routes; no API contract or business logic lives here (F-016)."""

from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import HTMLResponse

router = APIRouter(tags=["demo pages"])

_AUTH_PAGE = Path(__file__).resolve().parents[1] / "static" / "auth.html"


def _read_auth_page() -> str:
    """Read on each request so local edits are visible without a restart."""
    return _AUTH_PAGE.read_text(encoding="utf-8")


@router.get("/login", response_class=HTMLResponse, include_in_schema=False)
def login_page() -> HTMLResponse:
    """Serve the combined login/register demo page."""
    return HTMLResponse(content=_read_auth_page())


@router.get("/register", response_class=HTMLResponse, include_in_schema=False)
def register_page() -> HTMLResponse:
    """Serve the same page with the registration tab available."""
    return HTMLResponse(content=_read_auth_page())
