"""P4 Stage A: real SQLite migration, constraints, and append-only triggers."""

from datetime import date, datetime, timezone

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.models import (
    Alert,
    BudgetLimit,
    BudgetPeriod,
    Category,
    Decision,
    Forecast,
    TransactionRecord,
    TransactionRevision,
    User,
)
from app.db.session import make_engine


@pytest.fixture
def migrated_engine(tmp_path):
    db_path = tmp_path / "stage_a.db"
    url = f"sqlite:///{db_path.as_posix()}"
    alembic = Config("alembic.ini")
    alembic.set_main_option("sqlalchemy.url", url)
    command.upgrade(alembic, "head")
    engine = make_engine(url)

    yield engine, alembic
    engine.dispose()


def _seed_rows(session: Session) -> tuple[BudgetLimit, TransactionRevision, Decision]:
    user = User(email="stage-a@example.test", password_hash="hash")
    session.add(user)
    session.flush()
    period = BudgetPeriod(user_id=user.id, year=2026, month=5)
    category = Category(user_id=user.id, name="Ăn uống")
    session.add_all([period, category])
    session.flush()
    limit = BudgetLimit(
        period_id=period.id,
        scope_key=0,
        version=1,
        amount_vnd=10_000_000,
        effective_at=datetime(2026, 5, 1, tzinfo=timezone.utc),
    )
    transaction = TransactionRecord(
        period_id=period.id,
        category_id=category.id,
        txn_date=date(2026, 5, 5),
        entered_at=datetime(2026, 5, 5, tzinfo=timezone.utc),
        amount_vnd=100,
        method="cash",
    )
    session.add_all([limit, transaction])
    session.flush()
    revision = TransactionRevision(
        transaction_id=transaction.id,
        version=2,
        txn_date=transaction.txn_date,
        entered_at=datetime(2026, 5, 6, tzinfo=timezone.utc),
        amount_vnd=150,
        category_id=category.id,
        reason="sửa số tiền",
    )
    forecast = Forecast(
        period_id=period.id,
        budget_limit_id=limit.id,
        mark_day=10,
        data_as_of=date(2026, 5, 10),
        point_vnd=11_000_000,
        lo80_vnd=9_000_000,
        hi80_vnd=13_000_000,
        method="lr",
        confidence="thấp",
    )
    session.add_all([revision, forecast])
    session.flush()
    alert = Alert(
        period_id=period.id,
        forecast_id=forecast.id,
        budget_limit_id=limit.id,
        issued_on=date(2026, 5, 10),
        forecast_vnd=11_000_000,
        limit_vnd=10_000_000,
    )
    session.add(alert)
    session.flush()
    decision = Decision(alert_id=alert.id, choice="reject", action="keep", reason="chi đột xuất")
    session.add(decision)
    session.commit()
    return limit, revision, decision


@pytest.mark.parametrize(
    ("table", "action"),
    [
        (table, action)
        for table in ("budget_limit", "transaction_revision", "decision")
        for action in ("UPDATE", "DELETE")
    ],
)
def test_br03_br07_br14_sqlite_append_only_triggers_reject_update_and_delete(
    migrated_engine, table, action
):
    engine, _ = migrated_engine
    with Session(engine) as session:
        limit, revision, decision = _seed_rows(session)
        ids = {
            "budget_limit": limit.id,
            "transaction_revision": revision.id,
            "decision": decision.id,
        }
    identifier = ids[table]
    statement = (
        f"UPDATE {table} SET id=id WHERE id={identifier}"
        if action == "UPDATE"
        else f"DELETE FROM {table} WHERE id={identifier}"
    )
    with engine.connect() as connection:
        with pytest.raises(IntegrityError) as error:
            connection.execute(text(statement))
        assert "append-only table" in str(error.value.orig)
        connection.rollback()
        assert connection.scalar(text(f"SELECT count(*) FROM {table} WHERE id={identifier}")) == 1


def test_br03_br07_br14_sqlite_append_only_tables_accept_insert_and_transaction_update(
    migrated_engine,
):
    engine, _ = migrated_engine
    with Session(engine) as session:
        limit, revision, decision = _seed_rows(session)
        period_id = limit.period_id
        transaction_id = revision.transaction_id
        alert_id = decision.alert_id
    with engine.begin() as connection:
        connection.execute(
            text(
                "INSERT INTO budget_limit "
                "(period_id, scope_key, version, amount_vnd, effective_at) "
                "VALUES (:period_id, 0, 2, 11000000, '2026-05-11')"
            ),
            {"period_id": period_id},
        )
        connection.execute(
            text(
                "INSERT INTO transaction_revision "
                "(transaction_id, version, txn_date, entered_at, amount_vnd, kind, "
                "is_deleted, reason) "
                "VALUES (:transaction_id, 3, '2026-05-05', '2026-05-07', 200, "
                "'expense', 0, 'sửa tiếp')"
            ),
            {"transaction_id": transaction_id},
        )
        connection.execute(
            text(
                "INSERT INTO decision (alert_id, choice, action, created_at) "
                "VALUES (:alert_id, 'confirm', 'keep', '2026-05-12')"
            ),
            {"alert_id": alert_id},
        )
        connection.execute(
            text('UPDATE "transaction" SET amount_vnd=101 WHERE id=:transaction_id'),
            {"transaction_id": transaction_id},
        )
        for table in ("budget_limit", "transaction_revision", "decision"):
            assert connection.scalar(text(f"SELECT count(*) FROM {table}")) == 2
        assert (
            connection.scalar(
                text('SELECT amount_vnd FROM "transaction" WHERE id=:transaction_id'),
                {"transaction_id": transaction_id},
            )
            == 101
        )


def test_br01_br05_sqlite_constraints_and_ten_entities(migrated_engine):
    engine, _ = migrated_engine
    expected = {
        "user",
        "budget_period",
        "category",
        "budget_limit",
        "transaction",
        "transaction_revision",
        "forecast",
        "alert",
        "decision",
        "period_reconciliation",
    }
    assert expected.issubset(set(inspect(engine).get_table_names()))
    with Session(engine) as session:
        _seed_rows(session)
    with engine.connect() as connection:
        with pytest.raises(IntegrityError):
            connection.execute(
                text(
                    "INSERT INTO budget_period (user_id,year,month,status,created_at) VALUES (1,2026,5,'open','2026-05-01')"
                )
            )
        connection.rollback()
        with pytest.raises(IntegrityError):
            connection.execute(
                text(
                    'INSERT INTO "transaction" '
                    "(period_id,txn_date,entered_at,amount_vnd,kind,method,review_status) "
                    "VALUES (1,'2026-05-06','2026-05-06',1.5,'expense','cash','none')"
                )
            )
        connection.rollback()
        with pytest.raises(IntegrityError):
            connection.execute(
                text(
                    'INSERT INTO "transaction" '
                    "(period_id,txn_date,entered_at,amount_vnd,kind,method,review_status) "
                    "VALUES (1,'2026-05-06','2026-05-06',0,'expense','cash','none')"
                )
            )
        connection.rollback()
        with pytest.raises(IntegrityError):
            connection.execute(
                text("INSERT INTO category (user_id,name,archived) VALUES (999,'x',0)")
            )
        connection.rollback()


def test_br03_alembic_upgrade_downgrade_upgrade_round_trip(migrated_engine):
    engine, alembic = migrated_engine
    engine.dispose()
    command.downgrade(alembic, "base")
    check_engine = create_engine(alembic.get_main_option("sqlalchemy.url"))
    assert "budget_limit" not in inspect(check_engine).get_table_names()
    check_engine.dispose()
    command.upgrade(alembic, "head")
    check_engine = create_engine(alembic.get_main_option("sqlalchemy.url"))
    assert "budget_limit" in inspect(check_engine).get_table_names()
    with check_engine.connect() as connection:
        triggers = {
            row[0]
            for row in connection.execute(
                text("SELECT name FROM sqlite_master WHERE type='trigger'")
            )
        }
    assert "forbid_budget_limit_update" in triggers
    command.check(alembic)
    check_engine.dispose()
