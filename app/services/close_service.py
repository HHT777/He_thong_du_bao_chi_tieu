"""Owner-filtered close and reconciliation persistence."""

from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.clock import current_day
from app.config import BusinessConfig
from app.db.models import Alert, Forecast, PeriodReconciliation
from app.domain.reconciliation import AlertSnapshot, ForecastSnapshot, reconcile_period
from app.domain.rules import month_bounds
from app.errors import ApiError
from app.services.common import ledger_versions, owned_period, total_limit_on


def serialize_reconciliation(row: PeriodReconciliation) -> dict[str, object]:
    """BR17, BR18: expose both exceed definitions and detailed comparisons."""
    return {
        "id": row.id,
        "period_id": row.period_id,
        "total_vnd": row.total_vnd,
        "limit_close_vnd": row.limit_close_vnd,
        "limit_alert_vnd": row.limit_alert_vnd,
        "exceed_close": row.exceed_close,
        "exceed_alert": row.exceed_alert,
        "first_cross_day": row.first_cross_day,
        "missed": row.missed,
        "lead_days": row.lead_days,
        "details": row.details,
    }


def close_period(
    session: Session,
    user_id: int,
    period_id: int,
    config: BusinessConfig,
    *,
    demo_mode: bool,
    today_override: date | None,
) -> dict[str, object]:
    """BR15, BR17, BR18, BR19: close only an owned month after its last day."""
    period = owned_period(session, user_id, period_id)
    existing = session.scalar(
        select(PeriodReconciliation).where(PeriodReconciliation.period_id == period_id)
    )
    if existing is not None:
        return serialize_reconciliation(existing)
    _, last = month_bounds(period.year, period.month)
    day = current_day(period, demo_mode=demo_mode, override=today_override)
    if day < last:
        raise ApiError(409, "period_not_ended", "Chưa đến ngày cuối kỳ.")
    limit = total_limit_on(session, period, day)
    alerts = session.scalars(select(Alert).where(Alert.period_id == period_id)).all()
    forecasts = session.scalars(select(Forecast).where(Forecast.period_id == period_id)).all()
    result = reconcile_period(
        ledger_versions(session, period),
        period.year,
        period.month,
        day,
        limit.amount_vnd,
        [
            AlertSnapshot(row.id, row.issued_on, row.limit_vnd, row.budget_limit_id)
            for row in alerts
        ],
        [ForecastSnapshot(row.mark_day, row.point_vnd) for row in forecasts],
        config,
    )
    row = PeriodReconciliation(
        period_id=period_id,
        total_vnd=result["total_vnd"],
        limit_close_vnd=result["limit_close_vnd"],
        limit_alert_vnd=result["limit_alert_vnd"],
        exceed_close=result["exceed_close"],
        exceed_alert=result["exceed_alert"],
        first_cross_day=result["first_cross_close_day"],
        missed=result["missed"],
        lead_days=result["lead_days"],
        details=result,
    )
    session.add(row)
    period.status = "closed"
    session.commit()
    return serialize_reconciliation(row)


def get_reconciliation(session: Session, user_id: int, period_id: int) -> dict[str, object]:
    """BR17, BR19: expose a close result only after owner validation."""
    owned_period(session, user_id, period_id)
    row = session.scalar(
        select(PeriodReconciliation).where(PeriodReconciliation.period_id == period_id)
    )
    if row is None:
        raise ApiError(404, "not_found", "Kỳ chưa có kết quả đối chiếu.")
    return serialize_reconciliation(row)
