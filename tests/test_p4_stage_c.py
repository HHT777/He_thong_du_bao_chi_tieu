"""Stage C demo credential and artifact-read regression checks."""

import json
import re
from pathlib import Path

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.main import create_app


ROOT = Path(__file__).resolve().parents[1]


def test_br19_demo_seed_login_and_clock_only_when_enabled(monkeypatch):
    """BR19: optional demo credentials authenticate without exposing raw password."""
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    monkeypatch.setenv("DEMO_TODAY", "2026-11-01")
    off = create_app(engine=engine, demo_mode=False, jwt_secret="test-secret")
    assert off.state.today_override is None
    with TestClient(off) as client:
        assert client.post("/api/demo/seed").status_code == 404
    on = create_app(engine=engine, demo_mode=True, jwt_secret="test-secret")
    assert on.state.today_override.isoformat() == "2026-11-01"
    with TestClient(on) as client:
        seeded = client.post(
            "/api/demo/seed",
            json={"email": "demo-login@example.test", "password": "private-demo-password"},
        )
        assert seeded.status_code == 201, seeded.text
        assert seeded.json()["simulated_today"] == "2026-11-01"
        assert "password" not in seeded.json()
        logged_in = client.post(
            "/api/auth/login",
            json={"email": "demo-login@example.test", "password": "private-demo-password"},
        )
        assert logged_in.status_code == 200
        assert logged_in.json()["user_id"] == seeded.json()["user_id"]
        assert (
            client.post(
                "/api/auth/login",
                json={"email": "demo-login@example.test", "password": "wrong-password"},
            ).status_code
            == 401
        )
    engine.dispose()


def test_br19_lab_responses_only_expose_curated_artifact_metadata():
    """BR19: lab endpoints cannot disclose host paths or arbitrary JSON fields."""
    with TestClient(create_app(demo_mode=False, jwt_secret="test-secret")) as client:
        results = client.get("/api/lab/results")
        model = client.get("/api/lab/model")
    assert results.status_code == model.status_code == 200
    payload = results.json()
    assert set(payload) == {"results", "figures", "disclaimer"}
    allowed = {"reproduction.json", "e4_robustness.json", "external_berka.json"}
    for item in payload["results"]:
        assert set(item) == {"file", "status", "data_source"}
        assert item["file"] in allowed
        expected = json.loads(
            (ROOT / "artifacts/results" / item["file"]).read_text(encoding="utf-8")
        )
        assert item["status"] == expected.get("status")
        assert item["data_source"] == expected.get("data_source")
    assert model.json()["source"] == "artifacts/models/active.json"
    assert "residuals_vnd" not in model.json()
    response_text = results.text + model.text
    assert str(ROOT.resolve()) not in response_text
    assert not re.search(r"[A-Za-z]:[\\/]|/(?:home|Users)/", response_text)
