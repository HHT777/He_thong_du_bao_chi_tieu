"""FastAPI application factory for the budget product."""

import os
import secrets
import mimetypes
from datetime import date
from html import escape
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy import Engine
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from starlette.responses import Response
from starlette.types import Message, Receive, Scope, Send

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
from app.security import (
    SECURITY_HEADERS,
    BodySizeLimitMiddleware,
    LoginRateLimiter,
    cors_origins,
    jwt_secret_from_dotenv,
)
from fastapi.exceptions import RequestValidationError


WEB_ROOT = Path(__file__).resolve().parents[1] / "web"
mimetypes.add_type("text/javascript", ".js")


def _developer_docs_html(api: FastAPI) -> str:
    """Render the dev API index without inline script, style, or external assets."""
    rows = []
    for path, operations in api.openapi()["paths"].items():
        for method, operation in operations.items():
            rows.append(
                "<tr><td>"
                + escape(method.upper())
                + "</td><td><code>"
                + escape(path)
                + "</code></td><td>"
                + escape(operation.get("summary", ""))
                + "</td></tr>"
            )
    return (
        '<!doctype html><html lang="vi"><head><meta charset="UTF-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        '<link rel="stylesheet" href="/css/tokens.css">'
        '<link rel="stylesheet" href="/css/base.css">'
        '<link rel="stylesheet" href="/css/components.css">'
        "<title>Tài liệu API</title></head><body><main><h1>Tài liệu API</h1>"
        '<p><a href="/openapi.json">Tải đặc tả OpenAPI JSON</a></p>'
        '<table class="data-table"><thead><tr><th>Phương thức</th><th>Đường dẫn</th>'
        "<th>Mô tả</th></tr></thead><tbody>"
        + "".join(rows)
        + "</tbody></table></main></body></html>"
    )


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
        if scope["type"] != "http":
            await super().__call__(scope, receive, send)
            return

        async def secure_send(message: Message) -> None:
            if message["type"] == "http.response.start":
                message.setdefault("headers", []).extend(SECURITY_HEADERS)
            await send(message)

        await super().__call__(scope, receive, secure_send)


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
    production = os.getenv("APP_ENV", "development").lower() == "production"
    api = SchemaCheckedApp(
        title="Quản lý ngân sách và cảnh báo sớm",
        version="0.1.0",
        docs_url=None,
        redoc_url=None,
        openapi_url=None if production else "/openapi.json",
    )
    api.state.engine = engine or make_engine()
    api.state.require_migration = engine is None
    api.state.session_factory = make_session_factory(api.state.engine)
    api.state.business_config = business_config or BusinessConfig.from_environment()
    api.state.demo_mode = (
        os.getenv("DEMO_MODE", "false").lower() == "true" if demo_mode is None else demo_mode
    )
    environment_secret = (os.getenv("JWT_SECRET") or "").strip() or jwt_secret_from_dotenv()
    if production and not environment_secret:
        raise RuntimeError("Chế độ production yêu cầu JWT_SECRET trong môi trường hoặc .env.")
    api.state.jwt_secret = jwt_secret or environment_secret or secrets.token_urlsafe(32)
    api.state.login_limiter = LoginRateLimiter()
    demo_today = os.getenv("DEMO_TODAY") if api.state.demo_mode else None
    api.state.today_override = today_override or (
        date.fromisoformat(demo_today) if demo_today else None
    )
    api.state.predictor = predictor
    api.add_middleware(BodySizeLimitMiddleware)
    api.add_middleware(
        CORSMiddleware,
        allow_origins=cors_origins(),
        allow_credentials=False,
        allow_methods=["GET", "POST", "PATCH", "DELETE"],
        allow_headers=["Authorization", "Content-Type"],
    )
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
    if not production:

        @api.get("/docs", include_in_schema=False)
        def developer_docs() -> HTMLResponse:
            """Serve a CSP-safe development API index."""
            return HTMLResponse(_developer_docs_html(api))

        @api.get("/redoc", include_in_schema=False)
        def developer_redoc() -> RedirectResponse:
            """Keep the old development URL pointing to the API index."""
            return RedirectResponse("/docs")

    api.mount("/", FrontendStaticFiles(directory=WEB_ROOT, html=True), name="web")
    return api


app = create_app()
