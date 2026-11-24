"""P5 Stage A static hosting and stable active-model demo signal."""

from datetime import date

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.main import create_app


def test_static_frontend_mount_follows_api_routes():
    """P5-A: root and assets load while /api and OpenAPI keep precedence."""
    with TestClient(create_app(demo_mode=False, jwt_secret="frontend-test-secret")) as client:
        page = client.get("/")
        assert page.status_code == 200
        assert '<script type="module" src="js/main.js"></script>' in page.text
        assert "onclick=" not in page.text and "<style" not in page.text
        assert client.get("/js/main.js").status_code == 200
        assert client.get("/css/tokens.css").status_code == 200
        assert client.get("/api/health").json() == {"status": "ok"}
        assert client.get("/docs").status_code == 200
        assert client.get("/openapi.json").status_code == 200


def test_br06_demo_seed_current_month_has_active_alert_at_day_15_and_20():
    """BR06, BR11: fixed demo seed keeps an active-model alert visible at both marks."""
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    app = create_app(
        engine=engine,
        demo_mode=True,
        jwt_secret="demo-signal-secret",
        today_override=date(2026, 11, 1),
    )
    with TestClient(app) as client:
        seeded = client.post("/api/demo/seed")
        assert seeded.status_code == 201, seeded.text
        period_id = seeded.json()["period_id"]
        headers = {"Authorization": f"Bearer {seeded.json()['access_token']}"}
        advanced = client.post("/api/demo/advance", headers=headers, json={"days": 14})
        assert advanced.status_code == 200, advanced.text
        assert advanced.json()["simulated_today"] == "2026-11-15"
        alerts_day_15 = client.get(f"/api/alerts?period_id={period_id}", headers=headers).json()
        assert any(item["status"] == "open" for item in alerts_day_15)
        advanced = client.post("/api/demo/advance", headers=headers, json={"days": 5})
        assert advanced.status_code == 200 and advanced.json()["simulated_today"] == "2026-11-20"
        forecasts = client.get(f"/api/periods/{period_id}/forecasts", headers=headers).json()
        assert [item["mark_day"] for item in forecasts] == [10, 15, 20]
        assert all(item["method"] == "lr" for item in forecasts)
        alerts = client.get(f"/api/alerts?period_id={period_id}", headers=headers).json()
        assert any(
            item["status"] == "open"
            and item["forecast_id"] in {forecast["id"] for forecast in forecasts}
            for item in alerts
        )
        initial_limit = client.get(f"/api/periods/{period_id}/limits", headers=headers).json()[0][
            "amount_vnd"
        ]
        full_demo_spend = sum(
            item["amount_vnd"]
            for item in client.get(f"/api/periods/{period_id}/transactions", headers=headers).json()
        )
        assert full_demo_spend > initial_limit
    engine.dispose()
