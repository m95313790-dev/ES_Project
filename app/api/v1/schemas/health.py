"""Pydantic schemas for operational endpoints."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel


class HealthResponse(BaseModel):
    """Liveness response."""

    status: Literal["ok"] = "ok"


class ReadinessResponse(BaseModel):
    """Readiness response; failures use the standard error envelope."""

    status: Literal["ready"] = "ready"
    database: Literal["ok"] = "ok"
