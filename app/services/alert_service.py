"""Owner-filtered alert issuance and append-only decisions."""

from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import BusinessConfig
from app.db.models import Alert, BudgetLimit, BudgetPeriod, Category, Decision, Forecast
from app.domain.alerts import AlertState, alert_content, can_issue_alert, validate_decision
from app.domain.rules import as_of_entries
from app.errors import ApiError
from app.services.common import ledger_versions, owned_alert, owned_period
from app.services.limit_service import add_limit


def serialize_alert(row: Alert) -> dict[str, object]:
    """BR04, BR12: return frozen alert content and its current status."""
    return {
        "id": row.id,
        "period_id": row.period_id,
        "forecast_id": row.forecast_id,
        "budget_limit_id": row.budget_limit_id,
        "status": row.status,
        "issued_on": row.issued_on,
        "forecast_vnd": row.forecast_vnd,
        "limit_vnd": row.limit_vnd,
        "p_exceed": row.p_exceed,
        "details": row.details,
    }


def maybe_issue_alert(
    session: Session,
    user_id: int,
    period: BudgetPeriod,
    forecast: Forecast,
    limit: BudgetLimit,
    config: BusinessConfig,
) -> Alert | None:
    """BR04, BR11, BR12, BR13: issue one alert with immutable forecast and limit facts."""
    earlier = session.scalars(
        select(Alert).where(Alert.period_id == period.id).order_by(Alert.id)
    ).all()
    states = [
        AlertState(row.forecast_vnd, row.budget_limit_id, row.status, row.issued_on, row.limit_vnd)
        for row in earlier
    ]
    if not can_issue_alert(
        forecast.point_vnd, limit.amount_vnd, forecast.p_exceed, limit.id, states, config
    ):
        return None
    visible = as_of_entries(ledger_versions(session, period), forecast.data_as_of)
    category_sums: dict[int | None, int] = {}
    for item in visible:
        if item.kind == "expense":
            category_sums[item.category_id] = (
                category_sums.get(item.category_id, 0) + item.amount_vnd
            )
    top = None
    if category_sums:
        category_id, amount = max(category_sums.items(), key=lambda pair: pair[1])
        category = (
            session.scalar(
                select(Category).where(Category.id == category_id, Category.user_id == user_id)
            )
            if category_id is not None
            else None
        )
        top = (category.name if category else "Chưa phân loại", amount)
    details = alert_content(
        forecast.point_vnd,
        forecast.lo80_vnd,
        forecast.hi80_vnd,
        forecast.p_exceed,
        limit.amount_vnd,
        limit.id,
        top,
        forecast.method,
        forecast.data_as_of,
        forecast.details.get("contributions", {}),
    )
    details["p_exceed_label"] = "Ước lượng hiệu chuẩn trên dữ liệu mô phỏng"
    row = Alert(
        period_id=period.id,
        forecast_id=forecast.id,
        budget_limit_id=limit.id,
        status="open",
        issued_on=forecast.data_as_of,
        forecast_vnd=forecast.point_vnd,
        limit_vnd=limit.amount_vnd,
        p_exceed=forecast.p_exceed,
        details=details,
    )
    session.add(row)
    session.flush()
    return row


def list_alerts(
    session: Session, user_id: int, period_id: int | None = None
) -> list[dict[str, object]]:
    """BR13, BR19: list alerts only through owned periods."""
    if period_id is not None:
        owned_period(session, user_id, period_id)
    query = (
        select(Alert)
        .join(BudgetPeriod, Alert.period_id == BudgetPeriod.id)
        .where(BudgetPeriod.user_id == user_id)
        .order_by(Alert.id)
    )
    if period_id is not None:
        query = query.where(Alert.period_id == period_id)
    return [serialize_alert(row) for row in session.scalars(query).all()]


def decide_alert(
    session: Session,
    user_id: int,
    alert_id: int,
    payload: dict[str, object],
    *,
    demo_mode: bool,
    today_override: date | None,
) -> dict[str, object]:
    """BR14, BR15, BR19: append a decision; adjustment appends a new limit version."""
    alert = owned_alert(session, user_id, alert_id)
    if alert.status not in {"open", "deferred"}:
        raise ApiError(409, "alert_handled", "Cảnh báo đã được xử lý.")
    reason = validate_decision(
        payload["choice"], payload["action"], payload.get("reason"), payload.get("new_limit_vnd")
    )
    new_limit_id = None
    if payload["action"] == "adjust_limit":
        created = add_limit(
            session,
            user_id,
            alert.period_id,
            payload["new_limit_vnd"],
            None,
            f"Điều chỉnh sau cảnh báo #{alert.id}",
            demo_mode=demo_mode,
            today_override=today_override,
            commit=False,
        )
        new_limit_id = created["id"]
    row = Decision(
        alert_id=alert.id,
        choice=payload["choice"],
        action=payload["action"],
        reason=reason or None,
        new_limit_id=new_limit_id,
    )
    session.add(row)
    alert.status = "deferred" if payload["choice"] == "defer" else "resolved"
    session.commit()
    return {
        "id": row.id,
        "alert_id": alert.id,
        "choice": row.choice,
        "action": row.action,
        "reason": row.reason,
        "new_limit_id": row.new_limit_id,
        "alert_status": alert.status,
    }
