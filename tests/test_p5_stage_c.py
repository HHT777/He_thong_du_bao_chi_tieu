"""Stage C read-only research figures and isolated demo reset contracts."""

import json
from datetime import date
from pathlib import Path

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.main import create_app


ROOT = Path(__file__).resolve().parents[1]


def test_lab_figures_are_copied_from_result_json():
    """Lab figures retain the artifact values without browser or API recomputation."""
    source = json.loads((ROOT / "artifacts/results/e4_robustness.json").read_text(encoding="utf-8"))
    berka = json.loads((ROOT / "artifacts/results/external_berka.json").read_text(encoding="utf-8"))
    with TestClient(create_app(demo_mode=False, jwt_secret="test-secret")) as client:
        response = client.get("/api/lab/results")
    assert response.status_code == 200
    figures = response.json()["figures"]
    for scenario in ("S0", "S1", "S2", "S3"):
        assert (
            figures["scenarios"][scenario]["wape"]["lr"]["20"]
            == source["summary"][f"{scenario}|0.12"]["wape"]["lr"]["20"]["mean"]
        )
    assert (
        figures["berka"]["wape"]["lr"]["20"] == berka["margins"]["0.05"]["T1"]["wape"]["lr"]["20"]
    )


def test_br19_demo_reset_restores_canonical_seed_and_rejects_regular_user():
    """BR19: reset regenerates identical data bytes without exposing another owner."""
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    api = create_app(
        engine=engine, demo_mode=True, jwt_secret="test-secret", today_override=date(2026, 11, 1)
    )
    with TestClient(api) as client:
        assert client.get("/api/health").json()["demo_mode"] is True
        regular = client.post(
            "/api/auth/register",
            json={"email": "regular@example.test", "password": "Password1234!"},
        )
        regular_token = regular.json()["access_token"]
        denied = client.post(
            "/api/demo/reset", headers={"Authorization": f"Bearer {regular_token}"}
        )
        assert denied.status_code == 404
        seeded = client.post("/api/demo/seed")
        assert seeded.status_code == 201, seeded.text
        first = seeded.json()
        headers = {"Authorization": f"Bearer {first['access_token']}"}
        advanced = client.post("/api/demo/advance", headers=headers, json={"days": 19})
        assert advanced.status_code == 200
        reset = client.post("/api/demo/reset", headers=headers)
        assert reset.status_code == 201, reset.text
        second = reset.json()
        assert second["simulated_today"] == first["simulated_today"]
        assert second["seed_fingerprint"] == first["seed_fingerprint"]
        assert second["user_id"] != first["user_id"]
        new_headers = {"Authorization": f"Bearer {second['access_token']}"}
        periods = client.get("/api/periods", headers=new_headers).json()
        assert len(periods) == 7
        assert (
            next(row for row in periods if row["simulated_today"])["simulated_today"]
            == "2026-11-01"
        )
    engine.dispose()
