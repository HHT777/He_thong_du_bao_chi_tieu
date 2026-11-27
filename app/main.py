"""FastAPI application factory for the budget product."""

import os
import secrets
import mimetypes
from datetime import date
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from sqlalchemy import Engine
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from starlette.responses import Response
from starlette.types import Receive, Scope, Send

from app.config import BusinessConfig
from app.db.session import make_engine, make_session_factory
from app.db.schema import SCHEMA_MESSAGE, schema_is_current
from app.errors import (
    ApiError,
    api_error_handler,
    database_error_handler,
    integrity_error_handler,
    validation_error_handler,
    value_error_handler,
)
from app.routers import (
    alerts,
    audit,
    auth,
    categories,
    close,
    demo,
    forecasts,
    health,
    lab,
    limits,
    periods,
    transactions,
)
from app.security import BodySizeLimitMiddleware
from fastapi.exceptions import RequestValidationError


WEB_ROOT = Path(__file__).resolve().parents[1] / "web"
mimetypes.add_type("text/javascript", ".js")


class FrontendStaticFiles(StaticFiles):
    """Keep unknown API paths out of the frontend static mount."""

    async def get_response(self, path: str, scope: Scope) -> Response:
        if scope["path"] == "/api" or scope["path"].startswith("/api/"):
            raise HTTPException(status_code=404)
        return await super().get_response(path, scope)


class SchemaCheckedApp(FastAPI):
    """Fail ASGI startup cleanly when the real database lacks migrations."""

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] == "lifespan" and self.state.require_migration:
            if not schema_is_current(self.state.engine):
                await receive()
                await send({"type": "lifespan.startup.failed", "message": SCHEMA_MESSAGE})
                return
        await super().__call__(scope, receive, send)


def create_app(
    *,
    engine: Engine | None = None,
    business_config: BusinessConfig | None = None,
    demo_mode: bool | None = None,
    jwt_secret: str | None = None,
    today_override: date | None = None,
    predictor=None,
) -> FastAPI:
    """Create one API with injected DB, clock, and predictor for isolated tests."""
    api = SchemaCheckedApp(title="Quản lý ngân sách và cảnh báo sớm", version="0.1.0")
    api.state.engine = engine or make_engine()
    api.state.require_migration = engine is None
    api.state.session_factory = make_session_factory(api.state.engine)
    api.state.business_config = business_config or BusinessConfig.from_environment()
    api.state.demo_mode = (
        os.getenv("DEMO_MODE", "false").lower() == "true" if demo_mode is None else demo_mode
    )
    environment_secret = os.getenv("JWT_SECRET")
    if os.getenv("APP_ENV", "development").lower() == "production" and not environment_secret:
        raise RuntimeError("Production requires the JWT_SECRET environment variable.")
    api.state.jwt_secret = jwt_secret or environment_secret or secrets.token_urlsafe(32)
    demo_today = os.getenv("DEMO_TODAY") if api.state.demo_mode else None
    api.state.today_override = today_override or (
        date.fromisoformat(demo_today) if demo_today else None
    )
    api.state.predictor = predictor
    api.add_middleware(BodySizeLimitMiddleware)
    api.add_exception_handler(ApiError, api_error_handler)
    api.add_exception_handler(RequestValidationError, validation_error_handler)
    api.add_exception_handler(IntegrityError, integrity_error_handler)
    api.add_exception_handler(SQLAlchemyError, database_error_handler)
    api.add_exception_handler(ValueError, value_error_handler)
    for module in (
        auth,
        periods,
        limits,
        categories,
        transactions,
        forecasts,
        alerts,
        close,
        audit,
        lab,
        health,
    ):
        api.include_router(module.router)
    if api.state.demo_mode:
        api.include_router(demo.router)
    api.mount("/", FrontendStaticFiles(directory=WEB_ROOT, html=True), name="web")
    return api


app = create_app()
