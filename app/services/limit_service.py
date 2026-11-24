"""Append-only total and category limits."""

from datetime import date, datetime, time, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.clock import current_day
from app.db.models import BudgetLimit
from app.domain.rules import LimitVersion, category_limit_warnings, next_limit_version
from app.errors import ApiError
from app.services.common import owned_category, owned_period, utc


def serialize_limit(row: BudgetLimit) -> dict[str, object]:
    """BR03: expose a frozen limit version."""
    return {
        "id": row.id,
        "period_id": row.period_id,
        "category_id": row.category_id,
        "version": row.version,
        "amount_vnd": row.amount_vnd,
        "effective_at": row.effective_at,
        "note": row.note,
    }


def add_limit(
    session: Session,
    user_id: int,
    period_id: int,
    amount_vnd: int,
    category_id: int | None,
    note: str | None,
    *,
    demo_mode: bool,
    today_override: date | None,
    commit: bool = True,
) -> dict[str, object]:
    """BR02, BR03, BR19: append a limit and warn when category totals exceed total."""
    period = owned_period(session, user_id, period_id)
    if period.status != "open":
        raise ApiError(409, "period_closed", "Kỳ đã đóng, không thể đặt hạn mức.")
    if category_id is not None:
        owned_category(session, user_id, category_id)
    day = current_day(period, demo_mode=demo_mode, override=today_override)
    effective_at = (
        datetime.combine(day, time(hour=12), tzinfo=timezone.utc)
        if (demo_mode and period.simulated_today is not None) or today_override is not None
        else datetime.now(timezone.utc)
    )
    rows = session.scalars(select(BudgetLimit).where(BudgetLimit.period_id == period_id)).all()
    prior = [
        LimitVersion(row.version, row.amount_vnd, utc(row.effective_at), row.category_id, row.id)
        for row in rows
    ]
    created = next_limit_version(prior, amount_vnd, effective_at, category_id)
    total = (
        amount_vnd
        if category_id is None
        else next(
            (
                row.amount_vnd
                for row in sorted(rows, key=lambda row: row.id, reverse=True)
                if row.scope_key == 0
            ),
            None,
        )
    )
    if total is None:
        raise ApiError(409, "limit_required", "Cần đặt hạn mức tổng trước hạn mức nhóm.")
    category_amounts: dict[int, int] = {}
    for row in sorted(rows, key=lambda row: row.id):
        if row.category_id is not None:
            category_amounts[row.category_id] = row.amount_vnd
    if category_id is not None:
        category_amounts[category_id] = amount_vnd
    warnings = category_limit_warnings(total, category_amounts.values())
    row = BudgetLimit(
        period_id=period_id,
        category_id=category_id,
        scope_key=category_id or 0,
        version=created.version,
        amount_vnd=amount_vnd,
        effective_at=effective_at,
        note=note,
    )
    session.add(row)
    session.flush()
    result = {**serialize_limit(row), "warnings": warnings}
    if commit:
        session.commit()
    return result


def list_limits(session: Session, user_id: int, period_id: int) -> list[dict[str, object]]:
    """BR03, BR19: list all versions after validating period ownership."""
    owned_period(session, user_id, period_id)
    rows = session.scalars(
        select(BudgetLimit).where(BudgetLimit.period_id == period_id).order_by(BudgetLimit.id)
    ).all()
    return [serialize_limit(row) for row in rows]
