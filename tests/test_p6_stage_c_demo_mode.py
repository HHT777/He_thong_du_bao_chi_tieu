"""Production authentication remains at the locked 5/60 threshold."""

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.main import create_app
from app.security import LoginRateLimiter


def test_br19_production_still_blocks_sixth_bad_login(monkeypatch):
    """Demo controls do not change the production login policy."""
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("JWT_SECRET", "production-test-secret")
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    app = create_app(engine=engine, demo_mode=False)
    app.state.login_limiter = LoginRateLimiter(clock=lambda: 0.0)
    with TestClient(app) as client:
        created = client.post(
            "/api/auth/register",
            json={"email": "production-rate@example.test", "password": "safe-password-123"},
        )
        assert created.status_code == 201
        wrong = {"email": "production-rate@example.test", "password": "wrong-password"}
        assert [client.post("/api/auth/login", json=wrong).status_code for _ in range(5)] == [
            401
        ] * 5
        blocked = client.post("/api/auth/login", json=wrong)
        assert blocked.status_code == 429
        assert blocked.json()["code"] == "login_rate_limited"
    engine.dispose()
