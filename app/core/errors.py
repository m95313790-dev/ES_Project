"""Consistent API error envelope and exception handlers."""

from __future__ import annotations

import logging
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response
from sqlalchemy.exc import SQLAlchemyError
from starlette.exceptions import HTTPException as StarletteHTTPException

logger = logging.getLogger(__name__)

_STATUS_ERROR_CODES: dict[int, str] = {
    400: "bad_request",
    401: "unauthorized",
    403: "forbidden",
    404: "not_found",
    405: "method_not_allowed",
    409: "conflict",
    422: "validation_error",
    429: "rate_limited",
    500: "internal_error",
    503: "service_unavailable",
}

_STATUS_MESSAGES: dict[int, str] = {
    400: "The request could not be understood.",
    401: "Authentication is required.",
    403: "You are not allowed to perform this action.",
    404: "The requested resource was not found.",
    405: "The request method is not supported for this resource.",
    409: "The request conflicts with the current state.",
    422: "The request failed validation.",
    429: "Too many requests. Please try again later.",
    500: "An unexpected error occurred.",
    503: "The service is temporarily unavailable.",
}


def error_code_for_status(status_code: int) -> str:
    """Return the stable error code for an HTTP status code."""
    return _STATUS_ERROR_CODES.get(status_code, f"http_{status_code}")


class ApiError(Exception):
    """An application error carrying a stable public code and HTTP status.

    Application services raise this without depending on any web framework; the handler below
    translates it into the shared F-001 error envelope at the API boundary.
    """

    def __init__(
        self,
        status_code: int,
        code: str,
        message: str,
        *,
        details: list[dict[str, Any]] | None = None,
    ) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.code = code
        self.message = message
        self.details = details


async def api_error_handler(request: Request, exc: Exception) -> Response:
    """Map an ``ApiError`` raised by application logic into the standard envelope."""
    if not isinstance(exc, ApiError):
        return _internal_error_response()
    return JSONResponse(
        status_code=exc.status_code,
        content=error_envelope(exc.code, exc.message, exc.details),
    )


def error_envelope(
    code: str,
    message: str,
    details: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Build the single JSON error shape used by the public API."""
    error: dict[str, Any] = {"code": code, "message": message}
    if details:
        error["details"] = details
    return {"error": error}


def _sanitize_validation_details(exc: RequestValidationError) -> list[dict[str, Any]]:
    details: list[dict[str, Any]] = []
    for error in exc.errors():
        details.append(
            {
                "loc": [str(part) for part in error.get("loc", ())],
                "msg": str(error.get("msg", "")),
                "type": str(error.get("type", "")),
            }
        )
    return details


async def http_exception_handler(request: Request, exc: Exception) -> Response:
    """Map Starlette/FastAPI HTTP errors into the standard envelope."""
    if not isinstance(exc, StarletteHTTPException):
        return _internal_error_response()

    if isinstance(exc.detail, dict):
        # Allow framework-level errors (e.g. CSRF) to carry an explicit stable code.
        code = str(exc.detail.get("code") or error_code_for_status(exc.status_code))
        message = str(exc.detail.get("message") or _STATUS_MESSAGES.get(exc.status_code, ""))
        details = exc.detail.get("details")
        return JSONResponse(
            status_code=exc.status_code,
            content=error_envelope(code, message, details if isinstance(details, list) else None),
            headers=getattr(exc, "headers", None),
        )

    message = (
        exc.detail
        if isinstance(exc.detail, str) and exc.detail
        else _STATUS_MESSAGES.get(exc.status_code, "Request failed.")
    )
    return JSONResponse(
        status_code=exc.status_code,
        content=error_envelope(error_code_for_status(exc.status_code), message),
        headers=getattr(exc, "headers", None),
    )


async def validation_exception_handler(request: Request, exc: Exception) -> Response:
    """Map request-validation failures into the standard envelope."""
    if not isinstance(exc, RequestValidationError):
        return _internal_error_response()

    return JSONResponse(
        status_code=422,
        content=error_envelope(
            "validation_error",
            _STATUS_MESSAGES[422],
            _sanitize_validation_details(exc),
        ),
    )


async def database_exception_handler(request: Request, exc: Exception) -> Response:
    """Return a generic 503 when the database cannot serve the request."""
    if not isinstance(exc, SQLAlchemyError):
        return _internal_error_response()

    logger.error("Database error while handling %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=503,
        content=error_envelope(
            "database_unavailable",
            "The database is temporarily unavailable. Please try again later.",
        ),
    )


def _internal_error_response() -> JSONResponse:
    return JSONResponse(
        status_code=500,
        content=error_envelope("internal_error", _STATUS_MESSAGES[500]),
    )


def register_exception_handlers(app: FastAPI) -> None:
    """Attach the shared error handlers to an application instance."""
    app.add_exception_handler(StarletteHTTPException, http_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(SQLAlchemyError, database_exception_handler)
    app.add_exception_handler(ApiError, api_error_handler)
