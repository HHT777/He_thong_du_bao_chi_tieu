"""Pure alert eligibility, content, and decision checks."""

from dataclasses import dataclass
from datetime import date
from typing import Iterable, cast

from app.config import BusinessConfig
from app.domain.rules import positive_vnd


@dataclass(frozen=True)
class AlertState:
    """BR04, BR13: minimal frozen alert state used for reissue decisions."""

    forecast_vnd: int
    limit_version_id: int
    status: str
    issued_on: date
    limit_vnd: int


def threshold_reached(
    forecast_vnd: int, limit_vnd: int, p_exceed: float | None, config: BusinessConfig
) -> bool:
    """BR11: apply configured theta or probability policy."""
    positive_vnd(limit_vnd)
    if isinstance(forecast_vnd, bool) or not isinstance(forecast_vnd, int) or forecast_vnd < 0:
        raise ValueError("Dự báo phải là số nguyên đồng không âm.")
    if config.alert_policy == "theta":
        return forecast_vnd >= config.alert_theta * limit_vnd
    if p_exceed is None or not 0 <= p_exceed <= 1:
        raise ValueError("Cần xác suất hợp lệ cho chính sách xác suất.")
    return p_exceed >= config.alert_p_star


def can_issue_alert(
    forecast_vnd: int,
    limit_vnd: int,
    p_exceed: float | None,
    limit_version_id: int,
    earlier: Iterable[AlertState],
    config: BusinessConfig,
) -> bool:
    """BR11, BR13: allow at most one open alert and constrained reissue."""
    if not threshold_reached(forecast_vnd, limit_vnd, p_exceed, config):
        return False
    previous = list(earlier)
    if any(item.status in {"open", "deferred"} for item in previous):
        return False
    if not previous:
        return True
    last = max(previous, key=lambda item: item.issued_on)
    return (
        last.status == "resolved"
        or last.limit_version_id != limit_version_id
        or forecast_vnd >= last.forecast_vnd * (1 + config.alert_reissue_growth)
    )


def alert_content(
    forecast_vnd: int,
    lo80_vnd: int | None,
    hi80_vnd: int | None,
    p_exceed: float | None,
    limit_vnd: int,
    limit_version_id: int,
    top_category: tuple[str, int] | None,
    method: str,
    data_as_of: date,
    contributions: dict[str, int] | None = None,
) -> dict[str, object]:
    """BR04, BR12: freeze all facts shown when an alert is issued."""
    positive_vnd(limit_vnd)
    return {
        "forecast_vnd": forecast_vnd,
        "lo80_vnd": lo80_vnd,
        "hi80_vnd": hi80_vnd,
        "p_exceed": p_exceed,
        "limit_vnd": limit_vnd,
        "limit_version_id": limit_version_id,
        "difference_vnd": forecast_vnd - limit_vnd,
        "top_category": top_category,
        "method": method,
        "data_as_of": data_as_of.isoformat(),
        "contributions": contributions or {},
    }


def validate_decision(
    choice: str, action: str, reason: str | None, new_limit_vnd: int | None
) -> str:
    """BR14, BR15: validate a decision without removing its alert."""
    if choice not in {"confirm", "reject", "defer"}:
        raise ValueError("Quyết định cảnh báo không hợp lệ.")
    if action not in {"postpone_spending", "adjust_limit", "keep"}:
        raise ValueError("Hành động cảnh báo không hợp lệ.")
    cleaned = (reason or "").strip()
    if choice == "reject" and not cleaned:
        raise ValueError("Bác bỏ cảnh báo phải ghi lý do.")
    if action == "adjust_limit":
        positive_vnd(cast(int, new_limit_vnd))
    return cleaned
