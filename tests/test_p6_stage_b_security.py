"""P6 Stage B: transport, authentication, input and log security."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.pool import StaticPool

from app import security
from app.db.base import Base
from app.errors import ApiError
from app.errors import logger as error_logger
from app.main import create_app
from app.security import LoginRateLimiter, issue_token
from app.services import auth_service


@pytest.fixture
def secured_api(monkeypatch):
    """Create an isolated app without production env or external CORS permissions."""
    monkeypatch.delenv("APP_ENV", raising=False)
    monkeypatch.delenv("JWT_SECRET", raising=False)
    monkeypatch.delenv("CORS_ALLOWED_ORIGINS", raising=False)
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    app = create_app(engine=engine, demo_mode=False, jwt_secret="stage-b-test-secret")
    with TestClient(app) as client:
        yield client, app, engine
    engine.dispose()


def _register(client: TestClient, email: str) -> dict[str, object]:
    response = client.post(
        "/api/auth/register", json={"email": email, "password": "safe-password-123"}
    )
    assert response.status_code == 201, response.text
    return response.json()


def test_br19_security_headers_and_default_cors(secured_api):
    """Product pages, API and errors carry strict headers; cross-origin preflight is denied."""
    client, _app, _engine = secured_api
    for path in ("/", "/api/health", "/api/me"):
        response = client.get(path)
        csp = response.headers["content-security-policy"]
        assert "script-src 'self'" in csp and "style-src 'self'" in csp
        assert "'unsafe-inline'" not in csp and "'unsafe-eval'" not in csp
        assert "frame-ancestors 'none'" in csp
        assert response.headers["x-content-type-options"] == "nosniff"
        assert response.headers["referrer-policy"] == "no-referrer"
    denied = client.options(
        "/api/auth/login",
        headers={
            "Origin": "https://untrusted.example",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "Authorization, Content-Type",
        },
    )
    assert denied.status_code == 400
    assert "access-control-allow-origin" not in denied.headers
    assert denied.headers["content-security-policy"]


def test_br19_cors_allows_only_explicit_origins(monkeypatch, secured_api):
    """A configured origin gets preflight permission without wildcard or cookies."""
    _client, _app, engine = secured_api
    monkeypatch.setenv("CORS_ALLOWED_ORIGINS", "https://trusted.example")
    app = create_app(engine=engine, jwt_secret="test-secret", demo_mode=False)
    with TestClient(app) as client:
        response = client.options(
            "/api/auth/login",
            headers={
                "Origin": "https://trusted.example",
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "Authorization, Content-Type",
            },
        )
        assert response.status_code == 200
        assert response.headers["access-control-allow-origin"] == "https://trusted.example"
        assert "access-control-allow-credentials" not in response.headers
        actual = client.get("/api/health", headers={"Origin": "https://trusted.example"})
        assert actual.headers["access-control-allow-origin"] == "https://trusted.example"
    for bad in ("*", "https://trusted.example/path", "ftp://trusted.example"):
        with pytest.raises(ValueError, match="CORS_ALLOWED_ORIGINS"):
            security.cors_origins(bad)


def test_br19_production_docs_and_dotenv_secret(monkeypatch, tmp_path, secured_api):
    """Production needs a secret and hides schema routes; dev keeps routes available."""
    client, _app, engine = secured_api
    docs = client.get("/docs")
    assert docs.status_code == 200
    assert "/api/auth/login" in docs.text and "/openapi.json" in docs.text
    assert "<script" not in docs.text and "<style" not in docs.text
    assert "https://" not in docs.text
    assert client.get("/redoc").status_code == 200
    assert client.get("/openapi.json").status_code == 200
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setattr(security, "DOTENV_PATH", tmp_path / ".env")
    with pytest.raises(RuntimeError, match="JWT_SECRET"):
        create_app(engine=engine)
    monkeypatch.setenv("JWT_SECRET", "   ")
    with pytest.raises(RuntimeError, match="JWT_SECRET"):
        create_app(engine=engine)
    monkeypatch.delenv("JWT_SECRET")
    (tmp_path / ".env").write_text(
        "# chỉ đọc khóa\nJWT_SECRET='dotenv-secret-123'\n", encoding="utf-8"
    )
    production = create_app(engine=engine)
    assert production.state.jwt_secret == "dotenv-secret-123"
    with TestClient(production) as secured:
        for path in ("/docs", "/redoc", "/openapi.json"):
            response = secured.get(path)
            assert response.status_code == 404
            assert "content-security-policy" in response.headers
    monkeypatch.setenv("JWT_SECRET", "environment-wins")
    assert create_app(engine=engine).state.jwt_secret == "environment-wins"


def test_br19_login_rate_limit_is_per_ip_and_expires(secured_api):
    """Five failed attempts stay 401; the sixth is 429 until the window expires."""
    client, app, _engine = secured_api
    _register(client, "rate@example.test")
    now = [0.0]
    app.state.login_limiter = LoginRateLimiter(clock=lambda: now[0])
    payload = {"email": "rate@example.test", "password": "wrong-password"}
    for index in range(5):
        response = client.post(
            "/api/auth/login", json=payload, headers={"X-Forwarded-For": f"10.0.0.{index}"}
        )
        assert response.status_code == 401
    blocked = client.post("/api/auth/login", json=payload)
    assert blocked.status_code == 429
    assert blocked.json()["code"] == "login_rate_limited"
    assert (
        client.post(
            "/api/auth/login", json={**payload, "password": "safe-password-123"}
        ).status_code
        == 429
    )
    now[0] = 61.0
    assert client.post("/api/auth/login", json=payload).status_code == 401
    valid = client.post("/api/auth/login", json={**payload, "password": "safe-password-123"})
    assert valid.status_code == 200
    assert client.post("/api/auth/login", json=payload).status_code == 401


def test_br19_limiter_keeps_independent_connection_ips():
    """One client's bad logins do not consume another client's local window."""
    limiter = LoginRateLimiter(max_attempts=2, window_seconds=60, clock=lambda: 0.0)
    limiter.attempt("192.0.2.1")
    limiter.attempt("192.0.2.1")
    limiter.attempt("192.0.2.2")
    with pytest.raises(ApiError) as error:
        limiter.attempt("192.0.2.1")
    assert error.value.status == 429
    limiter.success("192.0.2.1")
    limiter.attempt("192.0.2.1")


def test_br19_tokens_and_cross_user_access_stay_private(secured_api):
    """Missing, expired and bad signatures return 401; another owner's period is 404."""
    client, app, _engine = secured_api
    owner = _register(client, "owner-p6@example.test")
    other = _register(client, "other-p6@example.test")
    owner_header = {"Authorization": f"Bearer {owner['access_token']}"}
    other_header = {"Authorization": f"Bearer {other['access_token']}"}
    period = client.post("/api/periods", headers=owner_header, json={"year": 2026, "month": 5})
    assert period.status_code == 201
    path = f"/api/periods/{period.json()['id']}/overview"
    assert client.get(path).status_code == 401
    for secret, minutes in ((app.state.jwt_secret, -1), ("wrong-signature", 60)):
        token = issue_token(owner["user_id"], secret, minutes=minutes)
        assert client.get(path, headers={"Authorization": f"Bearer {token}"}).status_code == 401
    denied = client.get(path, headers=other_header)
    assert denied.status_code == 404
    assert "owner-p6@example.test" not in denied.text


def test_br19_oversized_unusual_unicode_and_sql_text(secured_api):
    """Reject invisible controls and long fields; SQL-like email cannot bypass lookup."""
    client, _app, _engine = secured_api
    _register(client, "normal-p6@example.test")
    for email, password in (
        ("a\u202e@example.test", "safe-password-123"),
        ("a\u200b@example.test", "safe-password-123"),
        ("normal-p6@example.test", "x" * 129),
    ):
        response = client.post("/api/auth/register", json={"email": email, "password": password})
        assert response.status_code == 422
        assert set(response.json()) == {"code", "message"}
    long_login = client.post(
        "/api/auth/login", json={"email": "normal-p6@example.test", "password": "x" * 129}
    )
    assert long_login.status_code == 422
    sql_like = client.post(
        "/api/auth/login",
        json={"email": "normal'OR'1'='1@example.test", "password": "safe-password-123"},
    )
    assert sql_like.status_code == 401
    assert (
        client.post(
            "/api/auth/login",
            json={"email": "normal-p6@example.test", "password": "safe-password-123"},
        ).status_code
        == 200
    )


def test_br19_database_logs_omit_statement_parameters(secured_api, monkeypatch):
    """Even an exception message containing submitted data is not logged verbatim."""
    client, _app, _engine = secured_api
    marker = "secret-token-and-password"

    def fail_register(*_args):
        raise SQLAlchemyError(marker)

    logged = []

    def capture_log(message, *args, **kwargs):
        logged.append((message, args, kwargs))

    monkeypatch.setattr(auth_service, "register", fail_register)
    monkeypatch.setattr(error_logger, "error", capture_log)
    response = client.post(
        "/api/auth/register",
        json={"email": "error@example.test", "password": "safe-password-123"},
    )
    assert response.status_code == 500
    assert response.json()["code"] == "database_error"
    assert response.headers["content-security-policy"]
    assert logged
    assert marker not in repr(logged) and marker not in response.text
    assert "SQLAlchemyError" in repr(logged)
