"""Basic, warmed API timing on a 12-month × 200-transaction fixture."""

from datetime import date, datetime, timezone
from statistics import median
from time import perf_counter

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.db.models import BudgetLimit, BudgetPeriod, TransactionRecord
from app.main import create_app


@pytest.mark.slow
def test_br09_twelve_month_api_latency_has_wide_guard():
    """BR09: report measured endpoint times; guard only gross regressions above 500 ms."""
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    app = create_app(
        engine=engine,
        demo_mode=False,
        jwt_secret="performance-test-secret",
        today_override=date(2026, 12, 25),
    )
    with TestClient(app) as client:
        registered = client.post(
            "/api/auth/register",
            json={"email": "performance@example.test", "password": "safe-password-123"},
        )
        assert registered.status_code == 201
        user_id = registered.json()["user_id"]
        headers = {"Authorization": f"Bearer {registered.json()['access_token']}"}
        with app.state.session_factory() as session:
            current_id = None
            for month in range(1, 13):
                period = BudgetPeriod(
                    user_id=user_id,
                    year=2026,
                    month=month,
                    status="open" if month == 12 else "closed",
                )
                session.add(period)
                session.flush()
                if month == 12:
                    current_id = period.id
                session.add(
                    BudgetLimit(
                        period_id=period.id,
                        scope_key=0,
                        version=1,
                        amount_vnd=10_000_000,
                        effective_at=datetime(2026, month, 1, tzinfo=timezone.utc),
                    )
                )
                session.add_all(
                    TransactionRecord(
                        period_id=period.id,
                        txn_date=date(2026, month, index % 20 + 1),
                        entered_at=datetime(2026, month, index % 20 + 1, 12, tzinfo=timezone.utc),
                        amount_vnd=10_000 + index,
                        kind="expense",
                        method="cash",
                    )
                    for index in range(200)
                )
            session.commit()
        assert current_id is not None

        def elapsed_ms(method: str, path: str, **kwargs) -> float:
            started = perf_counter()
            response = client.request(method, path, headers=headers, **kwargs)
            elapsed = (perf_counter() - started) * 1000
            assert response.status_code == 200, response.text
            return elapsed

        prefix = f"/api/periods/{current_id}"
        elapsed_ms("GET", f"{prefix}/overview")
        elapsed_ms("GET", f"{prefix}/transactions")
        elapsed_ms("POST", f"{prefix}/forecasts/run", json={"mark_day": 10})
        samples = {
            "overview": [elapsed_ms("GET", f"{prefix}/overview") for _ in range(3)],
            "transactions": [elapsed_ms("GET", f"{prefix}/transactions") for _ in range(3)],
            "forecasts/run": [
                elapsed_ms("POST", f"{prefix}/forecasts/run", json={"mark_day": mark})
                for mark in (15, 20, 25)
            ],
        }
        measured = {name: round(median(values), 2) for name, values in samples.items()}
        print(f"PERF_12x200_MS {measured}")
        assert all(value < 500 for value in measured.values()), measured
    engine.dispose()
