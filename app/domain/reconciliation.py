"""Pure end-of-period comparison under both BR18 definitions."""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date
from typing import cast

from app.config import BusinessConfig
from app.domain.rules import LedgerVersion, as_of_entries, month_bounds, positive_vnd


@dataclass(frozen=True)
class ForecastSnapshot:
    """BR17: forecast value to compare with the final total."""

    mark_day: int
    point_vnd: int


@dataclass(frozen=True)
class AlertSnapshot:
    """BR04, BR18: alert keeps the limit used when it was issued."""

    alert_id: int
    issued_on: date
    limit_vnd: int
    limit_version_id: int
    action: str | None = None


def first_cross_day(entries: Iterable[LedgerVersion], limit_vnd: int) -> int | None:
    """BR17, BR18: find the first transaction day with cumulative expense > limit."""
    positive_vnd(limit_vnd)
    total = 0
    for item in sorted(entries, key=lambda entry: (entry.txn_date, entry.transaction_id)):
        total += item.amount_vnd
        if total > limit_vnd:
            return item.txn_date.day
    return None


def reconcile_period(
    versions: Iterable[LedgerVersion],
    year: int,
    month: int,
    closed_on: date,
    limit_close_vnd: int,
    alerts: Iterable[AlertSnapshot],
    forecasts: Iterable[ForecastSnapshot],
    config: BusinessConfig,
) -> dict[str, object]:
    """BR04, BR15, BR17, BR18: report both exceed rules and classify alerts."""
    positive_vnd(limit_close_vnd)
    first, last = month_bounds(year, month)
    if closed_on < last:
        raise ValueError("Chỉ đối chiếu sau ngày cuối kỳ.")
    visible = [
        item
        for item in as_of_entries(versions, closed_on)
        if first <= item.txn_date <= last and item.kind == "expense"
    ]
    total = sum(item.amount_vnd for item in visible)
    alert_list = sorted(alerts, key=lambda item: (item.issued_on, item.alert_id))
    earliest = alert_list[0] if alert_list else None
    limit_alert = earliest.limit_vnd if earliest else None
    cross_close = first_cross_day(visible, limit_close_vnd)
    cross_alert = first_cross_day(visible, limit_alert) if limit_alert is not None else None
    exceed_close = total > limit_close_vnd
    exceed_alert = total > limit_alert if limit_alert is not None else None
    selected_exceed = exceed_close if config.exceed_definition == "limit_at_close" else exceed_alert
    selected_cross = cross_close if config.exceed_definition == "limit_at_close" else cross_alert
    rows = []
    for alert in alert_list:
        if selected_exceed is None:
            outcome = "undefined"
        elif not selected_exceed:
            outcome = "false_alarm"
        elif selected_cross is not None and alert.issued_on.day < selected_cross:
            outcome = "timely"
        else:
            outcome = "late"
        rows.append(
            {
                "alert_id": alert.alert_id,
                "issued_on": alert.issued_on.isoformat(),
                "limit_version_id": alert.limit_version_id,
                "action": alert.action,
                "outcome": outcome,
                "lead_days": (
                    selected_cross - alert.issued_on.day
                    if outcome == "timely" and selected_cross is not None
                    else 0
                ),
            }
        )
    timely = [row for row in rows if row["outcome"] == "timely"]
    forecast_rows = [
        {
            "mark_day": forecast.mark_day,
            "point_vnd": forecast.point_vnd,
            "error_vnd": forecast.point_vnd - total,
        }
        for forecast in forecasts
    ]
    return {
        "total_vnd": total,
        "limit_close_vnd": limit_close_vnd,
        "limit_alert_vnd": limit_alert,
        "exceed_close": exceed_close,
        "exceed_alert": exceed_alert,
        "first_cross_close_day": cross_close,
        "first_cross_alert_day": cross_alert,
        "selected_definition": config.exceed_definition,
        "selected_exceed": selected_exceed,
        "missed": bool(selected_exceed and not timely),
        "lead_days": max((cast(int, row["lead_days"]) for row in timely), default=0),
        "alerts": rows,
        "forecasts": forecast_rows,
    }
