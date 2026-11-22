"""Version 1 router composition."""

from __future__ import annotations

from fastapi import APIRouter

from app.api.v1.routes import health, identity

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(identity.router)
