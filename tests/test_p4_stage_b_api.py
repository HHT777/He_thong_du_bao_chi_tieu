"""Stage B API contracts on a separate in-memory SQLite database per test."""

from datetime import date

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.pool import StaticPool

from app.config import BusinessConfig
from app.db.base import Base
from app.main import create_app
from app.security import issue_token


@pytest.fixture
def api():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )

    @event.listens_for(engine, "connect")
    def foreign_keys(connection, _record):
        connection.execute("PRAGMA foreign_keys=ON")

    Base.metadata.create_all(engine)
    app = create_app(
        engine=engine,
        jwt_secret="test-secret-for-stage-b-only",
        today_override=date(2026, 5, 1),
        business_config=BusinessConfig(alert_theta=0.01),
        demo_mode=False,
    )
    with TestClient(app) as client:
        yield client, app
    engine.dispose()


def register(client: TestClient, email: str) -> tuple[int, dict[str, str]]:
    response = client.post(
        "/api/auth/register", json={"email": email, "password": "strong-password"}
    )
    assert response.status_code == 201, response.text
    payload = response.json()
    return payload["user_id"], {"Authorization": f"Bearer {payload['access_token']}"}


def create_period_and_limit(client: TestClient, headers: dict[str, str]) -> int:
    response = client.post("/api/periods", headers=headers, json={"year": 2026, "month": 5})
    assert response.status_code == 201, response.text
    period_id = response.json()["id"]
    response = client.post(
        f"/api/periods/{period_id}/limits", headers=headers, json={"amount_vnd": 1000}
    )
    assert response.status_code == 201, response.text
    return period_id


def test_br19_register_login_expiry_and_openapi(api):
    client, app = api
    assert client.get("/api/health").json() == {"status": "ok", "demo_mode": False}
    assert client.get("/docs").status_code == 200
    assert client.get("/api/me").status_code == 401
    user_id, headers = register(client, "owner@example.test")
    assert client.get("/api/me", headers=headers).json() == {
        "id": user_id,
        "email": "owner@example.test",
    }
    assert (
        client.post(
            "/api/auth/login", json={"email": "owner@example.test", "password": "wrong"}
        ).status_code
        == 401
    )
    assert (
        client.post(
            "/api/auth/login", json={"email": "owner@example.test", "password": "strong-password"}
        ).status_code
        == 200
    )
    expired = issue_token(user_id, app.state.jwt_secret, minutes=-1)
    assert client.get("/api/me", headers={"Authorization": f"Bearer {expired}"}).status_code == 401
    assert (
        client.post(
            "/api/auth/register",
            json={"email": "owner@example.test", "password": "strong-password"},
        ).status_code
        == 409
    )
    assert "/api/demo/seed" not in app.openapi()["paths"]


def test_br01_br02_br03_period_limit_and_warning(api):
    client, _ = api
    _, headers = register(client, "limits@example.test")
    period_id = create_period_and_limit(client, headers)
    category = client.post("/api/categories", headers=headers, json={"name": "Ăn uống"}).json()
    response = client.post(
        f"/api/periods/{period_id}/limits",
        headers=headers,
        json={"amount_vnd": 1200, "category_id": category["id"]},
    )
    assert response.status_code == 201
    assert response.json()["warnings"]
    versions = client.get(f"/api/periods/{period_id}/limits", headers=headers).json()
    assert len(versions) == 2
    assert (
        client.get(f"/api/periods/{period_id}/overview", headers=headers).json()["limit_vnd"]
        == 1000
    )


def test_br05_br06_br08_transaction_duplicate_force_and_as_of(api):
    client, app = api
    _, headers = register(client, "transactions@example.test")
    period_id = create_period_and_limit(client, headers)
    category_id = client.post("/api/categories", headers=headers, json={"name": "Ăn uống"}).json()[
        "id"
    ]
    app.state.today_override = date(2026, 5, 5)
    payload = {
        "txn_date": "2026-05-05",
        "amount_vnd": 100,
        "category_id": category_id,
        "method": "cash",
    }
    first = client.post(f"/api/periods/{period_id}/transactions", headers=headers, json=payload)
    assert first.status_code == 201, first.text
    duplicate = client.post(f"/api/periods/{period_id}/transactions", headers=headers, json=payload)
    assert duplicate.status_code == 409 and duplicate.json()["code"] == "needs_confirmation"
    forced = client.post(
        f"/api/periods/{period_id}/transactions", headers=headers, json={**payload, "force": True}
    )
    assert forced.status_code == 201
    assert (
        client.post(
            f"/api/periods/{period_id}/transactions",
            headers=headers,
            json={**payload, "amount_vnd": -5},
        ).status_code
        == 422
    )
    assert (
        client.post(
            f"/api/periods/{period_id}/transactions",
            headers=headers,
            json={**payload, "txn_date": "2026-05-06"},
        ).status_code
        == 422
    )
    app.state.today_override = date(2026, 5, 10)
    forecast = client.post(
        f"/api/periods/{period_id}/forecasts/run", headers=headers, json={"mark_day": 10}
    )
    assert forecast.status_code == 200, forecast.text
    assert forecast.json()["point_vnd"] == 620  # 200 / 10 * 31
    assert (
        client.post(
            f"/api/periods/{period_id}/forecasts/run", headers=headers, json={"mark_day": 10}
        ).json()["id"]
        == forecast.json()["id"]
    )


def test_br14_br17_decision_adjust_limit_and_close(api):
    client, app = api
    _, headers = register(client, "close@example.test")
    period_id = create_period_and_limit(client, headers)
    app.state.today_override = date(2026, 5, 5)
    transaction = client.post(
        f"/api/periods/{period_id}/transactions",
        headers=headers,
        json={"txn_date": "2026-05-05", "amount_vnd": 500, "method": "cash"},
    )
    assert transaction.status_code == 201
    transaction_id = transaction.json()["id"]
    app.state.today_override = date(2026, 5, 10)
    forecast = client.post(
        f"/api/periods/{period_id}/forecasts/run", headers=headers, json={"mark_day": 10}
    )
    assert forecast.status_code == 200, forecast.text
    alerts = client.get("/api/alerts", headers=headers).json()
    assert len(alerts) == 1
    alert_id = alerts[0]["id"]
    rejected = client.post(
        f"/api/alerts/{alert_id}/decision",
        headers=headers,
        json={"choice": "reject", "action": "keep", "reason": ""},
    )
    assert rejected.status_code == 422
    adjusted = client.post(
        f"/api/alerts/{alert_id}/decision",
        headers=headers,
        json={"choice": "confirm", "action": "adjust_limit", "new_limit_vnd": 2000},
    )
    assert adjusted.status_code == 200, adjusted.text
    assert adjusted.json()["new_limit_id"]
    assert len(client.get(f"/api/periods/{period_id}/limits", headers=headers).json()) == 2
    app.state.today_override = date(2026, 5, 31)
    closed = client.post(f"/api/periods/{period_id}/close", headers=headers)
    assert closed.status_code == 200, closed.text
    assert closed.json()["total_vnd"] == 500
    assert closed.json()["exceed_close"] is False
    assert len(client.get(f"/api/periods/{period_id}/audit", headers=headers).json()) >= 3
    assert (
        client.patch(
            f"/api/transactions/{transaction_id}", headers=headers, json={"amount_vnd": 600}
        ).status_code
        == 422
    )
    corrected = client.patch(
        f"/api/transactions/{transaction_id}",
        headers=headers,
        json={"amount_vnd": 600, "reason": "sửa sau đóng"},
    )
    assert corrected.status_code == 200, corrected.text


def test_br19_cross_user_period_category_transaction_forecast_alert_is_404(api):
    client, app = api
    _, owner = register(client, "a@example.test")
    _, other = register(client, "b@example.test")
    period_id = create_period_and_limit(client, owner)
    category_id = client.post("/api/categories", headers=owner, json={"name": "Riêng"}).json()["id"]
    app.state.today_override = date(2026, 5, 5)
    transaction_id = client.post(
        f"/api/periods/{period_id}/transactions",
        headers=owner,
        json={
            "txn_date": "2026-05-05",
            "amount_vnd": 500,
            "category_id": category_id,
            "method": "cash",
        },
    ).json()["id"]
    app.state.today_override = date(2026, 5, 10)
    forecast_id = client.post(
        f"/api/periods/{period_id}/forecasts/run", headers=owner, json={"mark_day": 10}
    ).json()["id"]
    assert forecast_id
    alert_id = client.get("/api/alerts", headers=owner).json()[0]["id"]
    checks = [
        ("get", f"/api/periods/{period_id}/overview", None),
        ("get", f"/api/periods/{period_id}/limits", None),
        ("post", f"/api/periods/{period_id}/limits", {"amount_vnd": 2000}),
        ("get", f"/api/periods/{period_id}/transactions", None),
        (
            "post",
            f"/api/periods/{period_id}/transactions",
            {"txn_date": "2026-05-05", "amount_vnd": 50, "method": "cash"},
        ),
        ("get", f"/api/periods/{period_id}/review", None),
        ("get", f"/api/periods/{period_id}/forecasts", None),
        ("post", f"/api/periods/{period_id}/forecasts/run", {"mark_day": 10}),
        ("get", f"/api/periods/{period_id}/audit", None),
        ("post", f"/api/periods/{period_id}/close", None),
        ("get", f"/api/periods/{period_id}/reconciliation", None),
        ("get", f"/api/alerts?period_id={period_id}", None),
        ("post", f"/api/alerts/{alert_id}/decision", {"choice": "confirm", "action": "keep"}),
        ("patch", f"/api/transactions/{transaction_id}", {"amount_vnd": 600}),
        ("delete", f"/api/transactions/{transaction_id}", None),
        ("post", f"/api/transactions/{transaction_id}/review", None),
        ("patch", f"/api/categories/{category_id}", {"name": "Đổi"}),
        ("delete", f"/api/categories/{category_id}", None),
    ]
    for method, path, payload in checks:
        response = (
            getattr(client, method)(path, headers=other, json=payload)
            if payload is not None
            else getattr(client, method)(path, headers=other)
        )
        assert response.status_code == 404, (method, path, response.text)
    assert client.get("/api/periods", headers=other).json() == []
    assert client.get("/api/categories", headers=other).json() == []
    assert client.get("/api/alerts", headers=other).json() == []


def test_br06_late_entry_does_not_change_frozen_day_10_forecast(api):
    client, app = api
    _, headers = register(client, "late@example.test")
    period_id = create_period_and_limit(client, headers)
    app.state.today_override = date(2026, 5, 10)
    path = f"/api/periods/{period_id}/forecasts/run"
    before = client.post(path, headers=headers, json={"mark_day": 10}).json()
    app.state.today_override = date(2026, 5, 11)
    late = client.post(
        f"/api/periods/{period_id}/transactions",
        headers=headers,
        json={"txn_date": "2026-05-05", "amount_vnd": 900, "method": "cash"},
    )
    assert late.status_code == 201, late.text
    after = client.post(path, headers=headers, json={"mark_day": 10}).json()
    assert after == before


def test_br09_demo_seed_advance_and_lab_are_read_only():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    app = create_app(
        engine=engine,
        demo_mode=True,
        jwt_secret="demo-test-secret",
        today_override=date(2026, 5, 1),
    )
    with TestClient(app) as client:
        seed = client.post("/api/demo/seed")
        assert seed.status_code == 201, seed.text
        body = seed.json()
        assert body["history_months"] == 6
        headers = {"Authorization": f"Bearer {body['access_token']}"}
        advanced = client.post("/api/demo/advance", headers=headers, json={"to_mark": True})
        assert advanced.status_code == 200, advanced.text
        assert advanced.json()["simulated_today"] == "2026-05-10"
        assert len(advanced.json()["forecasts"]) == 1
        assert client.get("/api/lab/results", headers=headers).status_code == 200
        model = client.get("/api/lab/model", headers=headers)
        assert model.status_code == 200
        assert model.json()["method"] == "lr"
    engine.dispose()


def test_legacy_js_16_behavior_contracts(api):
    """Port the 16 assertions in legacy/kiem_thu_nguyen_mau.js to HTTP contracts."""
    client, app = api
    _, headers = register(client, "legacy-contract@example.test")
    checks = {}
    period_id = create_period_and_limit(client, headers)
    checks["01 limit v1"] = (
        len(client.get(f"/api/periods/{period_id}/limits", headers=headers).json()) == 1
    )
    app.state.today_override = date(2026, 5, 1)
    path = f"/api/periods/{period_id}/transactions"
    payload = {"txn_date": "2026-05-01", "amount_vnd": 100, "method": "cash"}
    checks["02 negative money"] = (
        client.post(path, headers=headers, json={**payload, "amount_vnd": -1}).status_code == 422
    )
    checks["03 future date"] = (
        client.post(path, headers=headers, json={**payload, "txn_date": "2026-05-05"}).status_code
        == 422
    )
    assert client.post(path, headers=headers, json=payload).status_code == 201
    checks["04 duplicate"] = (
        client.post(path, headers=headers, json=payload).json()["code"] == "needs_confirmation"
    )
    checks["05 force duplicate"] = (
        client.post(path, headers=headers, json={**payload, "force": True}).status_code == 201
    )
    app.state.today_override = date(2026, 5, 10)
    forecast_path = f"/api/periods/{period_id}/forecasts/run"
    first = client.post(forecast_path, headers=headers, json={"mark_day": 10}).json()
    checks["06 mark 10"] = first["mark_day"] == 10
    checks["07 calendar extrapolation"] = first["point_vnd"] == round(200 / 10 * 31)
    app.state.today_override = date(2026, 5, 31)
    for mark in (15, 20, 25):
        assert (
            client.post(forecast_path, headers=headers, json={"mark_day": mark}).status_code == 200
        )
    checks["08 four marks"] = (
        len(client.get(f"/api/periods/{period_id}/forecasts", headers=headers).json()) == 4
    )
    alerts = client.get("/api/alerts", headers=headers).json()
    checks["09 one open alert"] = (
        len([a for a in alerts if a["status"] in ("open", "deferred")]) <= 1
    )
    alert_id = alerts[0]["id"]
    decision_path = f"/api/alerts/{alert_id}/decision"
    checks["10 reject needs reason"] = (
        client.post(
            decision_path,
            headers=headers,
            json={"choice": "reject", "action": "keep", "reason": ""},
        ).status_code
        == 422
    )
    checks["11 reject with reason"] = (
        client.post(
            decision_path,
            headers=headers,
            json={"choice": "reject", "action": "keep", "reason": "chi đột xuất"},
        ).status_code
        == 200
    )
    closed = client.post(f"/api/periods/{period_id}/close", headers=headers).json()
    checks["12 close result"] = closed["period_id"] == period_id
    checks["13 reconcile total"] = closed["total_vnd"] == 200 and closed["exceed_close"] is False
    checks["14 closed insert locked"] = (
        client.post(path, headers=headers, json=payload).status_code == 409
    )
    second = client.post("/api/periods", headers=headers, json={"year": 2026, "month": 6}).json()[
        "id"
    ]
    assert (
        client.post(
            f"/api/periods/{second}/limits", headers=headers, json={"amount_vnd": 1000}
        ).status_code
        == 201
    )
    app.state.today_override = date(2026, 6, 10)
    assert (
        client.post(
            f"/api/periods/{second}/transactions",
            headers=headers,
            json={"txn_date": "2026-06-01", "amount_vnd": 500, "method": "cash"},
        ).status_code
        == 201
    )
    assert (
        client.post(
            f"/api/periods/{second}/forecasts/run", headers=headers, json={"mark_day": 10}
        ).status_code
        == 200
    )
    second_alert = client.get(f"/api/alerts?period_id={second}", headers=headers).json()[0]["id"]
    second_decision = f"/api/alerts/{second_alert}/decision"
    checks["15 adjust needs amount"] = (
        client.post(
            second_decision,
            headers=headers,
            json={"choice": "confirm", "action": "adjust_limit", "new_limit_vnd": 0},
        ).status_code
        == 422
    )
    adjusted = client.post(
        second_decision,
        headers=headers,
        json={"choice": "confirm", "action": "adjust_limit", "new_limit_vnd": 2000},
    )
    checks["16 adjust creates v2"] = (
        adjusted.status_code == 200
        and len(client.get(f"/api/periods/{second}/limits", headers=headers).json()) == 2
    )
    assert len(checks) == 16
    assert all(checks.values()), checks


def test_br10_fake_predictor_receives_as_of_features(api):
    client, app = api
    _, headers = register(client, "fake@example.test")
    period_id = create_period_and_limit(client, headers)
    seen = []

    def fake_predict(features, mark_day):
        seen.append((features, mark_day))
        return {
            "point": 1500,
            "lo80": 1200,
            "hi80": 1800,
            "lo90": 1100,
            "hi90": 1900,
            "p_exceed": 0.8,
            "method": "fake",
            "confidence": "test",
        }

    app.state.predictor = fake_predict
    from app.db.models import BudgetPeriod

    with app.state.session_factory() as session:
        for month in (2, 3, 4):
            session.add(BudgetPeriod(user_id=1, year=2026, month=month, status="closed"))
        session.commit()
    app.state.today_override = date(2026, 5, 10)
    response = client.post(
        f"/api/periods/{period_id}/forecasts/run", headers=headers, json={"mark_day": 10}
    )
    assert response.status_code == 200, response.text
    assert response.json()["point_vnd"] == 1500
    assert response.json()["hi90_vnd"] == 1900
    assert len(seen) == 1 and seen[0][1] == 10
    assert seen[0][0]["limit"] == 1000
    assert seen[0][0]["last_transaction_day"] == 0


def test_br10_real_predictor_contract_with_seeded_history():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    app = create_app(
        engine=engine,
        demo_mode=True,
        jwt_secret="real-test-secret",
        today_override=date(2026, 5, 1),
    )
    with TestClient(app) as client:
        body = client.post("/api/demo/seed").json()
        headers = {"Authorization": f"Bearer {body['access_token']}"}
        response = client.post("/api/demo/advance", headers=headers, json={"to_mark": True})
        assert response.status_code == 200, response.text
        forecast = response.json()["forecasts"][0]
        assert forecast["method"] != "linear_fallback"
        assert isinstance(forecast["point_vnd"], int)
        assert isinstance(forecast["lo80_vnd"], int)
        assert isinstance(forecast["hi80_vnd"], int)
    engine.dispose()
