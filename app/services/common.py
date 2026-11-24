"""Shared owner filters and immutable ledger reconstruction."""

from datetime import date, datetime, time, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import (
    Alert,
    BudgetLimit,
    BudgetPeriod,
    Category,
    Forecast,
    TransactionRecord,
    TransactionRevision,
)
from app.domain.rules import LedgerVersion, LimitVersion, current_limit
from app.errors import ApiError


def utc(value: datetime) -> datetime:
    """BR06: normalize SQLite's naive timestamps to UTC for as-of comparisons."""
    return (
        value.replace(tzinfo=timezone.utc)
        if value.tzinfo is None
        else value.astimezone(timezone.utc)
    )


def end_of_day(day: date) -> datetime:
    """BR06: include all entries through the selected calendar day."""
    return datetime.combine(day, time.max, tzinfo=timezone.utc)


def entry_time(
    period: BudgetPeriod, day: date, *, demo_mode: bool, override: date | None = None
) -> datetime:
    """BR06: stamp demo entries on simulated day and real entries in UTC."""
    if (demo_mode and period.simulated_today is not None) or override is not None:
        return datetime.combine(day, time(hour=12), tzinfo=timezone.utc)
    return datetime.now(timezone.utc)


def owned_period(session: Session, user_id: int, period_id: int) -> BudgetPeriod:
    """BR19: return only a period belonging to the authenticated user."""
    period = session.scalar(
        select(BudgetPeriod).where(BudgetPeriod.id == period_id, BudgetPeriod.user_id == user_id)
    )
    if period is None:
        raise ApiError(404, "not_found", "Không tìm thấy kỳ ngân sách.")
    return period


def owned_category(session: Session, user_id: int, category_id: int) -> Category:
    """BR19: reject cross-user category access with 404."""
    category = session.scalar(
        select(Category).where(Category.id == category_id, Category.user_id == user_id)
    )
    if category is None:
        raise ApiError(404, "not_found", "Không tìm thấy nhóm chi.")
    return category


def owned_transaction(session: Session, user_id: int, transaction_id: int) -> TransactionRecord:
    """BR19: join to the owner before exposing a transaction."""
    record = session.scalar(
        select(TransactionRecord)
        .join(BudgetPeriod, TransactionRecord.period_id == BudgetPeriod.id)
        .where(TransactionRecord.id == transaction_id, BudgetPeriod.user_id == user_id)
    )
    if record is None:
        raise ApiError(404, "not_found", "Không tìm thấy giao dịch.")
    return record


def owned_forecast(session: Session, user_id: int, forecast_id: int) -> Forecast:
    """BR19: join to the owner before exposing a forecast."""
    forecast = session.scalar(
        select(Forecast)
        .join(BudgetPeriod, Forecast.period_id == BudgetPeriod.id)
        .where(Forecast.id == forecast_id, BudgetPeriod.user_id == user_id)
    )
    if forecast is None:
        raise ApiError(404, "not_found", "Không tìm thấy dự báo.")
    return forecast


def owned_alert(session: Session, user_id: int, alert_id: int) -> Alert:
    """BR19: join to the owner before exposing an alert."""
    alert = session.scalar(
        select(Alert)
        .join(BudgetPeriod, Alert.period_id == BudgetPeriod.id)
        .where(Alert.id == alert_id, BudgetPeriod.user_id == user_id)
    )
    if alert is None:
        raise ApiError(404, "not_found", "Không tìm thấy cảnh báo.")
    return alert


def ledger_versions(session: Session, period: BudgetPeriod) -> list[LedgerVersion]:
    """BR06, BR07, BR19: reconstruct all versions in one already-owned period."""
    originals = session.scalars(
        select(TransactionRecord).where(TransactionRecord.period_id == period.id)
    ).all()
    if not originals:
        return []
    ids = [row.id for row in originals]
    revisions = session.scalars(
        select(TransactionRevision).where(TransactionRevision.transaction_id.in_(ids))
    ).all()
    versions = [
        LedgerVersion(
            row.id,
            1,
            row.txn_date,
            utc(row.entered_at),
            row.amount_vnd,
            row.category_id,
            False,
            row.kind,
        )
        for row in originals
    ]
    versions.extend(
        LedgerVersion(
            row.transaction_id,
            row.version,
            row.txn_date,
            utc(row.entered_at),
            row.amount_vnd,
            row.category_id,
            row.is_deleted,
            row.kind,
            row.reason,
        )
        for row in revisions
    )
    return versions


def total_limit_on(session: Session, period: BudgetPeriod, day: date) -> BudgetLimit:
    """BR02, BR03, BR19: use only an effective total-limit version."""
    rows = session.scalars(
        select(BudgetLimit).where(BudgetLimit.period_id == period.id, BudgetLimit.scope_key == 0)
    ).all()
    selected = current_limit(
        (
            LimitVersion(row.version, row.amount_vnd, utc(row.effective_at), None, row.id)
            for row in rows
        ),
        end_of_day(day),
    )
    if selected is None:
        raise ApiError(409, "limit_required", "Cần đặt hạn mức tổng trước khi tiếp tục.")
    return next(row for row in rows if row.id == selected.id)
