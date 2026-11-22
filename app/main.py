"""Application factory and ASGI entrypoint."""

from __future__ import annotations

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from sqlalchemy import Engine
from starlette.staticfiles import StaticFiles

from app.adapters.email import SmtpEmailSender
from app.api.pages import router as page_router
from app.api.v1.router import api_router
from app.core.config import Settings, get_settings
from app.core.db import create_db_engine, create_session_factory
from app.core.errors import register_exception_handlers

logger = logging.getLogger(__name__)


@asynccontextmanager
async def _lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings: Settings = app.state.settings
    logger.info(
        "Starting %s (%s) on %s", settings.app_name, settings.app_version, settings.environment
    )
    try:
        yield
    finally:
        engine: Engine = app.state.engine
        engine.dispose()
        logger.info("Application stopped")


def create_app(settings: Settings | None = None) -> FastAPI:
    """Build an application instance.

    Accepting explicit settings keeps tests isolated and allows multiple independent app
    instances in a single process.
    """
    resolved = settings or get_settings()
    logging.basicConfig(
        level=resolved.log_level, format="%(asctime)s %(levelname)s %(name)s %(message)s"
    )

    app = FastAPI(
        title=resolved.app_name,
        version=resolved.app_version,
        debug=resolved.debug,
        lifespan=_lifespan,
    )

    engine = create_db_engine(resolved.database_url)
    app.state.settings = resolved
    app.state.engine = engine
    app.state.session_factory = create_session_factory(engine)
    # Default outbound adapter; tests replace this with an in-memory fake after creation.
    app.state.email_sender = SmtpEmailSender(resolved)

    register_exception_handlers(app)
    app.include_router(api_router, prefix=resolved.api_v1_prefix)
    app.include_router(page_router)
    app.mount(
        "/static", StaticFiles(directory=Path(__file__).resolve().parent / "static"), name="static"
    )
    return app


app = create_app()
