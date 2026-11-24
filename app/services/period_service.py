"""Owner-filtered calendar periods and budget overview."""

from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.clock import current_day
from app.db.models import BudgetPeriod
from app.domain.rules import as_of_entries, month_bounds
from app.errors import ApiError
from app.services.common import ledger_versions, owned_period, total_limit_on


def serialize_period(period: BudgetPeriod) -> dict[str, object]:
    """BR01: expose one user's calendar period."""
    return {
        "id": period.id,
        "year": period.year,
        "month": period.month,
        "status": period.status,
        "simulated_today": period.simulated_today,
    }


def create_period(session: Session, user_id: int, year: int, month: int) -> dict[str, object]:
    """BR01, BR19: create a unique owner-month pair."""
    month_bounds(year, month)
    if session.scalar(
        select(BudgetPeriod.id).where(
            BudgetPeriod.user_id == user_id, BudgetPeriod.year == year, BudgetPeriod.month == month
        )
    ):
        raise ApiError(409, "period_exists", "Kỳ ngân sách đã tồn tại.")
    period = BudgetPeriod(user_id=user_id, year=year, month=month)
    session.add(period)
    session.commit()
    return serialize_period(period)


def list_periods(session: Session, user_id: int) -> list[dict[str, object]]:
    """BR01, BR19: list only periods owned by this user."""
    rows = session.scalars(
        select(BudgetPeriod)
        .where(BudgetPeriod.user_id == user_id)
        .order_by(BudgetPeriod.year, BudgetPeriod.month)
    ).all()
    return [serialize_period(row) for row in rows]


def overview(
    session: Session,
    user_id: int,
    period_id: int,
    *,
    demo_mode: bool,
    today_override: date | None,
) -> dict[str, object]:
    """BR01, BR06, BR19: show owner-only cumulative spending as of the clock."""
    period = owned_period(session, user_id, period_id)
    day = current_day(period, demo_mode=demo_mode, override=today_override)
    visible = as_of_entries(ledger_versions(session, period), day)
    total = sum(
        item.amount_vnd
        for item in visible
        if item.kind == "expense"
        and item.txn_date.year == period.year
        and item.txn_date.month == period.month
    )
    try:
        limit = total_limit_on(session, period, day)
    except ApiError as error:
        if error.code != "limit_required":
            raise
        limit = None
    return {
        **serialize_period(period),
        "data_as_of": day,
        "spent_vnd": total,
        "limit_vnd": limit.amount_vnd if limit else None,
        "limit_version_id": limit.id if limit else None,
    }
