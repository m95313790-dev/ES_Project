"""Operational liveness and readiness endpoints."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.api.deps import get_db_session
from app.api.v1.schemas.health import HealthResponse, ReadinessResponse

router = APIRouter(tags=["operations"])


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Liveness probe",
    operation_id="health_check",
)
def health() -> HealthResponse:
    """Report that the process is alive without touching external dependencies."""
    return HealthResponse()


@router.get(
    "/ready",
    response_model=ReadinessResponse,
    summary="Readiness probe",
    operation_id="readiness_check",
    responses={
        status.HTTP_503_SERVICE_UNAVAILABLE: {
            "description": "Database is unavailable; response uses the standard error envelope."
        }
    },
)
def ready(session: Annotated[Session, Depends(get_db_session)]) -> ReadinessResponse:
    """Report readiness by verifying database connectivity."""
    session.execute(text("SELECT 1"))
    return ReadinessResponse()
