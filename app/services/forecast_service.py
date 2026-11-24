"""Idempotent owner-filtered forecasts from the selected research model."""

import json
from datetime import date
from functools import lru_cache
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.clock import current_day
from app.config import BusinessConfig
from app.db.models import BudgetPeriod, Forecast
from app.domain.forecasting import Predictor, forecast_at
from app.domain.rules import as_of_entries
from app.errors import ApiError
from app.services.common import ledger_versions, owned_period, total_limit_on
from ngansach.forecast_service import predict as active_predict


ROOT = Path(__file__).resolve().parents[2]


@lru_cache(maxsize=1)
def active_metadata() -> dict[str, object]:
    """BR10, BR12: read model limitations and calibration provenance."""
    return json.loads((ROOT / "artifacts/models/active.json").read_text(encoding="utf-8"))


def serialize_forecast(row: Forecast) -> dict[str, object]:
    """BR09, BR12: return integer-money predictions and limitations."""
    return {
        "id": row.id,
        "period_id": row.period_id,
        "budget_limit_id": row.budget_limit_id,
        "mark_day": row.mark_day,
        "data_as_of": row.data_as_of,
        "point_vnd": row.point_vnd,
        "lo80_vnd": row.lo80_vnd,
        "hi80_vnd": row.hi80_vnd,
        "lo90_vnd": row.lo90_vnd,
        "hi90_vnd": row.hi90_vnd,
        "p_exceed": row.p_exceed,
        "p_exceed_label": "Ước lượng hiệu chuẩn trên dữ liệu mô phỏng",
        "method": row.method,
        "confidence": row.confidence,
        "limitations": row.details.get("limitations", []),
        "contributions": row.details.get("contributions", {}),
    }


def history_totals(session: Session, user_id: int, period: BudgetPeriod, day: date) -> list[int]:
    """BR06, BR10, BR19: sum owner-only earlier months visible by forecast day."""
    periods = session.scalars(
        select(BudgetPeriod)
        .where(BudgetPeriod.user_id == user_id)
        .order_by(BudgetPeriod.year, BudgetPeriod.month)
    ).all()
    result = []
    for prior in periods:
        if (prior.year, prior.month) >= (period.year, period.month):
            break
        result.append(
            sum(
                item.amount_vnd
                for item in as_of_entries(ledger_versions(session, prior), day)
                if item.kind == "expense"
            )
        )
    return result


def run_forecast(
    session: Session,
    user_id: int,
    period_id: int,
    mark_day: int,
    config: BusinessConfig,
    *,
    demo_mode: bool,
    today_override: date | None,
    predictor: Predictor | None = None,
) -> dict[str, object]:
    """BR06, BR09, BR10, BR11, BR19: reuse as-of features and persist one snapshot."""
    period = owned_period(session, user_id, period_id)
    if mark_day not in config.forecast_marks:
        raise ApiError(422, "invalid_mark", "Ngày dự báo không thuộc mốc đã cấu hình.")
    day = date(period.year, period.month, mark_day)
    today = current_day(period, demo_mode=demo_mode, override=today_override)
    if day > today:
        raise ApiError(422, "future_mark", "Chưa tới ngày dự báo.")
    limit = total_limit_on(session, period, day)
    existing = session.scalar(
        select(Forecast).where(
            Forecast.period_id == period_id,
            Forecast.mark_day == mark_day,
            Forecast.budget_limit_id == limit.id,
            Forecast.data_as_of == day,
        )
    )
    if existing is not None:
        return serialize_forecast(existing)
    if period.status != "open":
        raise ApiError(409, "period_closed", "Kỳ đã đóng, không thể chạy dự báo mới.")
    result = forecast_at(
        ledger_versions(session, period),
        day,
        limit.amount_vnd,
        history_totals(session, user_id, period, day),
        config,
        predictor or active_predict,
    )
    metadata = active_metadata()
    limitations = list(result.limitations)
    limitations.extend(metadata.get("known_limitations") or [])
    if metadata.get("calibration_note"):
        limitations.append(str(metadata["calibration_note"]))
    row = Forecast(
        period_id=period_id,
        budget_limit_id=limit.id,
        mark_day=mark_day,
        data_as_of=day,
        point_vnd=result.point_vnd,
        lo80_vnd=result.lo80_vnd if result.lo80_vnd is not None else result.point_vnd,
        hi80_vnd=result.hi80_vnd if result.hi80_vnd is not None else result.point_vnd,
        lo90_vnd=result.lo90_vnd,
        hi90_vnd=result.hi90_vnd,
        p_exceed=result.p_exceed,
        method=result.method,
        confidence=result.confidence,
        details={
            "limitations": limitations,
            "features": result.features,
            "contributions": result.contributions or {},
        },
    )
    session.add(row)
    session.flush()
    from app.services.alert_service import maybe_issue_alert

    maybe_issue_alert(session, user_id, period, row, limit, config)
    session.commit()
    return serialize_forecast(row)


def list_forecasts(session: Session, user_id: int, period_id: int) -> list[dict[str, object]]:
    """BR09, BR19: list only forecasts in an owned period."""
    owned_period(session, user_id, period_id)
    rows = session.scalars(
        select(Forecast)
        .where(Forecast.period_id == period_id)
        .order_by(Forecast.mark_day, Forecast.id)
    ).all()
    return [serialize_forecast(row) for row in rows]
