"""Uniform Vietnamese API errors without exposing internal exceptions."""

import logging

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError, SQLAlchemyError


logger = logging.getLogger(__name__)


class ApiError(Exception):
    """Represent a safe public API failure."""

    def __init__(self, status: int, code: str, message: str, **details: object) -> None:
        self.status = status
        self.code = code
        self.message = message
        self.details = details


def api_error_handler(_request: Request, error: ApiError) -> JSONResponse:
    """Return a stable code and Vietnamese message."""
    return JSONResponse(
        status_code=error.status,
        content={"code": error.code, "message": error.message, **error.details},
    )


def validation_error_handler(_request: Request, _error: RequestValidationError) -> JSONResponse:
    """Hide framework validation internals from clients."""
    return JSONResponse(
        status_code=422,
        content={"code": "invalid_input", "message": "Dữ liệu đầu vào không hợp lệ."},
    )


def integrity_error_handler(_request: Request, _error: IntegrityError) -> JSONResponse:
    """Translate database constraints without exposing SQL or a stack trace."""
    return JSONResponse(
        status_code=409,
        content={"code": "conflict", "message": "Dữ liệu xung đột hoặc vi phạm ràng buộc."},
    )


def database_error_handler(_request: Request, error: SQLAlchemyError) -> JSONResponse:
    """Log unexpected database failures while keeping API details private."""
    logger.error("Lỗi cơ sở dữ liệu", exc_info=(type(error), error, error.__traceback__))
    return JSONResponse(
        status_code=500,
        content={"code": "database_error", "message": "Lỗi cơ sở dữ liệu. Vui lòng thử lại sau."},
    )


def value_error_handler(_request: Request, error: ValueError) -> JSONResponse:
    """Translate rejected business inputs without exposing a traceback."""
    return JSONResponse(
        status_code=422,
        content={"code": "invalid_input", "message": str(error)},
    )
