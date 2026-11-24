"""Route inventory, isolation, and security regression checks for P4 Stage B."""

import re
from datetime import date

import pytest
from fastapi.routing import APIRoute
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event, select
from sqlalchemy.pool import StaticPool

from app.config import BusinessConfig
from app.db.base import Base
from app.db.models import TransactionRevision, User
from app.deps import get_user_id
from app.main import create_app
from app.security import MAX_REQUEST_BODY_BYTES, issue_token


def api_routes(app):
    return [route for route in app.routes if isinstance(route, APIRoute)]


def path_id_cases():
    """BR19: fail collection when a new path-ID route lacks a cross-owner case."""
    cases = {
        ("GET", "/api/periods/{period_id}/overview"): None,
        ("POST", "/api/periods/{period_id}/limits"): {"amount_vnd": 2000},
        ("GET", "/api/periods/{period_id}/limits"): None,
        ("PATCH", "/api/categories/{category_id}"): {"name": "Tên bị đổi"},
        ("DELETE", "/api/categories/{category_id}"): None,
        ("POST", "/api/periods/{period_id}/transactions"): {
            "txn_date": "2026-05-05",
            "amount_vnd": 10,
            "method": "cash",
        },
        ("GET", "/api/periods/{period_id}/transactions"): None,
        ("PATCH", "/api/transactions/{transaction_id}"): {"amount_vnd": 600},
        ("DELETE", "/api/transactions/{transaction_id}"): None,
        ("GET", "/api/periods/{period_id}/review"): None,
        ("POST", "/api/transactions/{transaction_id}/review"): None,
        ("POST", "/api/periods/{period_id}/forecasts/run"): {"mark_day": 10},
        ("GET", "/api/periods/{period_id}/forecasts"): None,
        ("POST", "/api/alerts/{alert_id}/decision"): {"choice": "confirm", "action": "keep"},
        ("POST", "/api/periods/{period_id}/close"): None,
        ("GET", "/api/periods/{period_id}/reconciliation"): None,
        ("GET", "/api/periods/{period_id}/audit"): None,
    }
    app = create_app(demo_mode=False)
    discovered = {
        (method, route.path)
        for route in api_routes(app)
        if re.search(r"\{[^}]+\}", route.path)
        for method in route.methods
    }
    app.state.engine.dispose()
    assert discovered == set(cases), f"Uncovered ID routes: {discovered - set(cases)}"
    return [(method, path, payload) for (method, path), payload in cases.items()]


@pytest.fixture
def owned_api():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )

    @event.listens_for(engine, "connect")
    def foreign_keys(connection, _record):
        connection.execute("PRAGMA foreign_keys=ON")

    Base.metadata.create_all(engine)
    app = create_app(
        engine=engine,
        demo_mode=False,
        jwt_secret="quality-test-secret",
        today_override=date(2026, 5, 1),
        business_config=BusinessConfig(alert_theta=0.01),
    )
    with TestClient(app) as client:

        def register(email):
            response = client.post(
                "/api/auth/register", json={"email": email, "password": "secret-password"}
            )
            assert response.status_code == 201, response.text
            return response.json()["user_id"], {
                "Authorization": f"Bearer {response.json()['access_token']}"
            }

        user_a, owner = register("owner-quality@example.test")
        _, other = register("other-quality@example.test")
        period = client.post("/api/periods", headers=owner, json={"year": 2026, "month": 5})
        assert period.status_code == 201, period.text
        period_id = period.json()["id"]
        limit = client.post(
            f"/api/periods/{period_id}/limits", headers=owner, json={"amount_vnd": 1000}
        )
        assert limit.status_code == 201, limit.text
        category = client.post("/api/categories", headers=owner, json={"name": "Riêng"})
        app.state.today_override = date(2026, 5, 5)
        transaction = client.post(
            f"/api/periods/{period_id}/transactions",
            headers=owner,
            json={"txn_date": "2026-05-05", "amount_vnd": 500, "method": "cash"},
        )
        assert transaction.status_code == 201, transaction.text
        app.state.today_override = date(2026, 5, 10)
        forecast = client.post(
            f"/api/periods/{period_id}/forecasts/run", headers=owner, json={"mark_day": 10}
        )
        assert forecast.status_code == 200, forecast.text
        alert_id = client.get("/api/alerts", headers=owner).json()[0]["id"]
        app.state.today_override = date(2026, 5, 31)
        closed = client.post(f"/api/periods/{period_id}/close", headers=owner)
        assert closed.status_code == 200, closed.text
        ids = {
            "period_id": period_id,
            "category_id": category.json()["id"],
            "transaction_id": transaction.json()["id"],
            "alert_id": alert_id,
            "limit_id": limit.json()["id"],
            "forecast_id": forecast.json()["id"],
            "reconciliation_id": closed.json()["id"],
        }
        yield client, app, engine, user_a, owner, other, ids
    engine.dispose()


def sqlite_dump(engine):
    """Snapshot every table so a rejected cross-owner write must be side-effect free."""
    connection = engine.raw_connection()
    try:
        return tuple(connection.driver_connection.iterdump())
    finally:
        connection.close()


@pytest.mark.parametrize("method,path,payload", path_id_cases())
def test_br19_every_path_id_route_is_404_and_write_is_inert(owned_api, method, path, payload):
    client, _app, engine, _user_a, owner, other, ids = owned_api
    before = sqlite_dump(engine)
    response = client.request(method, path.format(**ids), headers=other, json=payload)
    assert response.status_code == 404, (method, path, response.text)
    assert response.json()["code"] == "not_found"
    assert set(response.json()) == {"code", "message"}
    assert "owner-quality" not in response.text
    assert sqlite_dump(engine) == before
    assert client.get(f"/api/periods/{ids['period_id']}/audit", headers=owner).status_code == 200


def test_br19_query_and_body_ids_are_owner_checked(owned_api):
    client, _app, engine, _user_a, _owner, other, ids = owned_api
    app_with_demo = create_app(demo_mode=True)
    discovered = set()
    for route in api_routes(app_with_demo):
        for method in route.methods:
            discovered.update(
                (method, route.path, field.name)
                for field in route.dependant.query_params
                if field.name.endswith("_id")
            )
            for field in route.dependant.body_params:
                discovered.update(
                    (method, route.path, name)
                    for name in getattr(field.type_, "model_fields", {})
                    if name.endswith("_id")
                )
    app_with_demo.state.engine.dispose()
    assert discovered == {
        ("POST", "/api/periods/{period_id}/limits", "category_id"),
        ("POST", "/api/periods/{period_id}/transactions", "category_id"),
        ("PATCH", "/api/transactions/{transaction_id}", "category_id"),
        ("GET", "/api/alerts", "period_id"),
        ("POST", "/api/demo/advance", "period_id"),
    }
    other_period = client.post(
        "/api/periods", headers=other, json={"year": 2026, "month": 5}
    ).json()["id"]
    assert (
        client.post(
            f"/api/periods/{other_period}/limits", headers=other, json={"amount_vnd": 1000}
        ).status_code
        == 201
    )
    other_transaction = client.post(
        f"/api/periods/{other_period}/transactions",
        headers=other,
        json={"txn_date": "2026-05-05", "amount_vnd": 10, "method": "cash"},
    )
    assert other_transaction.status_code == 201, other_transaction.text
    other_tx_id = other_transaction.json()["id"]
    before = sqlite_dump(engine)
    response = client.get(f"/api/alerts?period_id={ids['period_id']}", headers=other)
    assert response.status_code == 404 and response.json()["code"] == "not_found"
    body_id_cases = [
        (
            f"/api/periods/{other_period}/limits",
            {"amount_vnd": 100, "category_id": ids["category_id"]},
        ),
        (
            f"/api/periods/{other_period}/transactions",
            {
                "txn_date": "2026-05-05",
                "amount_vnd": 10,
                "method": "cash",
                "category_id": ids["category_id"],
            },
        ),
    ]
    for path, payload in body_id_cases:
        response = client.post(path, headers=other, json=payload)
        assert response.status_code == 404 and response.json()["code"] == "not_found"
    patched = client.patch(
        f"/api/transactions/{other_tx_id}",
        headers=other,
        json={"category_id": ids["category_id"]},
    )
    assert patched.status_code == 404 and patched.json()["code"] == "not_found"
    assert sqlite_dump(engine) == before


def test_br19_all_private_routes_reject_missing_expired_and_bad_signature(owned_api):
    client, app, _engine, user_a, _owner, _other, ids = owned_api
    all_fields = {
        "year": 2026,
        "month": 5,
        "amount_vnd": 100,
        "category_id": ids["category_id"],
        "name": "Tên",
        "txn_date": "2026-05-05",
        "method": "cash",
        "mark_day": 10,
        "choice": "confirm",
        "action": "keep",
        "days": 1,
    }
    tokens = [
        None,
        issue_token(user_a, app.state.jwt_secret, minutes=-1),
        issue_token(user_a, "wrong-signature"),
    ]
    routes = [
        route
        for route in api_routes(app)
        if get_user_id in [dependency.call for dependency in route.dependant.dependencies]
    ]
    for route in routes:
        path = route.path.format(**ids)
        for method in route.methods:
            for token in tokens:
                headers = {"Authorization": f"Bearer {token}"} if token else {}
                response = client.request(
                    method,
                    path,
                    headers=headers,
                    json=all_fields if method in {"POST", "PATCH", "DELETE"} else None,
                )
                assert response.status_code == 401, (method, path, response.text)
                assert "traceback" not in response.text.lower()


def test_br19_password_hash_secret_and_body_limit(owned_api, monkeypatch, capsys):
    client, app, engine, user_a, _owner, _other, _ids = owned_api
    with app.state.session_factory() as session:
        stored = session.scalar(select(User).where(User.id == user_a))
        assert stored.password_hash.startswith("$argon2id$")
        assert "secret-password" not in stored.password_hash
    output = capsys.readouterr()
    assert "secret-password" not in output.out + output.err
    fresh = client.post(
        "/api/auth/register",
        json={"email": "capture-quality@example.test", "password": "unique-raw-password"},
    )
    assert fresh.status_code == 201
    captured = capsys.readouterr()
    assert "unique-raw-password" not in captured.out + captured.err
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.delenv("JWT_SECRET", raising=False)
    with pytest.raises(RuntimeError, match="JWT_SECRET"):
        create_app(engine=engine)
    monkeypatch.setenv("JWT_SECRET", "environment-only-secret")
    production = create_app(engine=engine)
    assert production.state.jwt_secret == "environment-only-secret"
    oversized = client.post("/api/auth/register", content=b"x" * (MAX_REQUEST_BODY_BYTES + 1))
    assert oversized.status_code == 413
    assert oversized.json()["code"] == "body_too_large"
    streamed = client.post(
        "/api/auth/register", content=iter([b"x" * MAX_REQUEST_BODY_BYTES, b"x"])
    )
    assert streamed.status_code == 413
    invalid = client.post(
        "/api/auth/register",
        json={"email": "bad", "password": "unique-raw-password"},
    )
    conflict = client.post(
        "/api/auth/register",
        json={"email": "capture-quality@example.test", "password": "unique-raw-password"},
    )
    for response in (oversized, streamed, invalid, conflict):
        assert response.status_code in {409, 413, 422}
        assert set(response.json()) == {"code", "message"}
        assert "traceback" not in response.text.lower()
        assert "unique-raw-password" not in response.text


def test_br09_demo_routes_toggle_and_advance_all_marks_idempotently():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    off = create_app(engine=engine, demo_mode=False, jwt_secret="demo-secret")
    assert not any(route.path.startswith("/api/demo") for route in api_routes(off))

    def fake_predict(features, mark_day):
        limit = features["limit"]
        return {
            "point": limit * 2,
            "lo80": limit,
            "hi80": limit * 3,
            "p_exceed": 0.9,
            "method": "fake",
            "confidence": "test",
        }

    on = create_app(
        engine=engine,
        demo_mode=True,
        jwt_secret="demo-secret",
        today_override=date(2026, 5, 1),
        predictor=fake_predict,
    )
    assert {"/api/demo/seed", "/api/demo/advance"} <= {r.path for r in api_routes(on)}
    with TestClient(off) as client:
        assert client.post("/api/demo/seed").status_code == 404
    with TestClient(on) as client:
        seeded = client.post("/api/demo/seed")
        assert seeded.status_code == 201, seeded.text
        body = seeded.json()
        headers = {"Authorization": f"Bearer {body['access_token']}"}
        for invalid_headers in (
            {},
            {
                "Authorization": f"Bearer {issue_token(body['user_id'], on.state.jwt_secret, minutes=-1)}"
            },
            {"Authorization": f"Bearer {issue_token(body['user_id'], 'wrong-signature')}"},
        ):
            denied = client.post("/api/demo/advance", headers=invalid_headers, json={"days": 1})
            assert denied.status_code == 401
        another = client.post("/api/demo/seed").json()
        another_headers = {"Authorization": f"Bearer {another['access_token']}"}
        blocked = client.post(
            "/api/demo/advance",
            headers=another_headers,
            json={"period_id": body["period_id"], "days": 1},
        )
        assert blocked.status_code == 404 and blocked.json()["code"] == "not_found"
        first = client.post("/api/demo/advance", headers=headers, json={"days": 24})
        assert first.status_code == 200, first.text
        assert [f["mark_day"] for f in first.json()["forecasts"]] == [10, 15, 20, 25]
        period_id = body["period_id"]
        forecasts = client.get(f"/api/periods/{period_id}/forecasts", headers=headers).json()
        assert len(forecasts) == 4
        alerts = client.get("/api/alerts", headers=headers).json()
        assert len([a for a in alerts if a["status"] in {"open", "deferred"}]) == 1
        second = client.post("/api/demo/advance", headers=headers, json={"to_mark": True})
        assert second.status_code == 200 and second.json()["forecasts"] == []
        repeated = client.post(
            f"/api/periods/{period_id}/forecasts/run", headers=headers, json={"mark_day": 10}
        )
        assert repeated.status_code == 200 and repeated.json()["id"] == forecasts[0]["id"]
        assert len(client.get(f"/api/periods/{period_id}/forecasts", headers=headers).json()) == 4
        assert client.get("/api/alerts", headers=headers).json() == alerts
    engine.dispose()


def test_br07_revision_delete_keeps_frozen_alert_and_closed_reason(owned_api):
    client, app, _engine, _user_a, owner, _other, ids = owned_api
    alert_before = client.get("/api/alerts", headers=owner).json()[0]
    tx_id = ids["transaction_id"]
    app.state.today_override = date(2026, 5, 31)
    assert (
        client.patch(
            f"/api/transactions/{tx_id}", headers=owner, json={"amount_vnd": 600}
        ).status_code
        == 422
    )
    changed = client.patch(
        f"/api/transactions/{tx_id}",
        headers=owner,
        json={"amount_vnd": 600, "reason": "sửa sau đóng"},
    )
    assert changed.status_code == 200 and changed.json()["version"] == 2
    assert client.get("/api/alerts", headers=owner).json()[0] == alert_before
    assert client.delete(f"/api/transactions/{tx_id}", headers=owner).status_code == 422
    deleted = client.request(
        "DELETE", f"/api/transactions/{tx_id}", headers=owner, json={"reason": "xóa sau đóng"}
    )
    assert deleted.status_code == 200 and deleted.json()["version"] == 3
    assert client.get("/api/alerts", headers=owner).json()[0] == alert_before
    assert client.get(f"/api/periods/{ids['period_id']}/transactions", headers=owner).json() == []
    with app.state.session_factory() as session:
        revisions = session.scalars(
            select(TransactionRevision)
            .where(TransactionRevision.transaction_id == tx_id)
            .order_by(TransactionRevision.version)
        ).all()
        assert [row.version for row in revisions] == [2, 3]


def test_br06_api_excludes_late_entered_transaction_before_first_forecast():
    """BR06: a backdated transaction entered after d cannot affect a new day-d forecast."""
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    app = create_app(
        engine=engine,
        demo_mode=False,
        jwt_secret="late-entry-secret",
        today_override=date(2026, 5, 1),
    )
    with TestClient(app) as client:
        periods = []
        for email in ("baseline-late@example.test", "late-entry@example.test"):
            registered = client.post(
                "/api/auth/register", json={"email": email, "password": "secret-password"}
            )
            assert registered.status_code == 201
            headers = {"Authorization": f"Bearer {registered.json()['access_token']}"}
            period = client.post(
                "/api/periods", headers=headers, json={"year": 2026, "month": 5}
            ).json()["id"]
            assert (
                client.post(
                    f"/api/periods/{period}/limits",
                    headers=headers,
                    json={"amount_vnd": 1000},
                ).status_code
                == 201
            )
            periods.append((period, headers))
        app.state.today_override = date(2026, 5, 11)
        late_period, late_headers = periods[1]
        late = client.post(
            f"/api/periods/{late_period}/transactions",
            headers=late_headers,
            json={"txn_date": "2026-05-05", "amount_vnd": 900, "method": "cash"},
        )
        assert late.status_code == 201, late.text
        results = [
            client.post(
                f"/api/periods/{period}/forecasts/run",
                headers=headers,
                json={"mark_day": 10},
            )
            for period, headers in periods
        ]
        assert all(response.status_code == 200 for response in results)
        assert [response.json()["point_vnd"] for response in results] == [0, 0]
    engine.dispose()
