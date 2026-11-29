"""Pure checkpoint features and fallback forecasts for calendar months."""

from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass
from datetime import date
from typing import cast

from app.config import MODEL_TRAINING_MONTH_DAYS, BusinessConfig
from app.domain.rules import LedgerVersion, as_of_entries, month_bounds, positive_vnd


@dataclass(frozen=True)
class ForecastResult:
    """BR09, BR10: integer-money forecast with explicit confidence."""

    point_vnd: int
    lo80_vnd: int | None
    hi80_vnd: int | None
    p_exceed: float | None
    method: str
    confidence: str
    data_as_of: date
    limitations: tuple[str, ...]
    features: dict[str, float | int]
    lo90_vnd: int | None = None
    hi90_vnd: int | None = None
    contributions: dict[str, int] | None = None


Predictor = Callable[[dict[str, float | int], int], dict[str, object]]


def checkpoint_features(
    versions: Iterable[LedgerVersion],
    day: date,
    limit_vnd: int,
    history_vnd: Sequence[int],
) -> dict[str, float | int]:
    """BR06, BR09: build active-model features from transactions visible at day d."""
    positive_vnd(limit_vnd)
    first, last = month_bounds(day.year, day.month)
    if day > last or day < first:
        raise ValueError("Ngày mốc không thuộc kỳ.")
    if any(
        isinstance(value, bool) or not isinstance(value, int) or value < 0 for value in history_vnd
    ):
        raise ValueError("Lịch sử phải gồm số nguyên đồng không âm.")
    visible = [
        item
        for item in as_of_entries(versions, day)
        if first <= item.txn_date <= day and item.kind == "expense"
    ]
    cumulative = sum(item.amount_vnd for item in visible)
    cutoff = day.day - 5
    before_five = sum(item.amount_vnd for item in visible if item.txn_date.day <= cutoff)
    previous = history_vnd[-1] if history_vnd else 0
    previous_three = sum(history_vnd[-3:]) / 3 if len(history_vnd) >= 3 else 0.0
    # Decision 013: the trained LR scale differs from the calendar-n fallback.
    linear_model_scale = cumulative / day.day * MODEL_TRAINING_MONTH_DAYS
    last_five_model_scale = (cumulative - before_five) / 5 * MODEL_TRAINING_MONTH_DAYS
    return {
        "mark_day": day.day,
        "linear_normalized": linear_model_scale / limit_vnd,
        "previous_normalized": previous / limit_vnd,
        "previous_three_normalized": previous_three / limit_vnd,
        "last_five_normalized": last_five_model_scale / limit_vnd,
        "cumulative_normalized": cumulative / limit_vnd,
        "month_of_year": day.month,
    }


def fallback_forecast(cumulative_vnd: int, day: date) -> int:
    """BR10: extrapolate to the actual n days in this calendar month."""
    if (
        isinstance(cumulative_vnd, bool)
        or not isinstance(cumulative_vnd, int)
        or cumulative_vnd < 0
    ):
        raise ValueError("Chi lũy kế phải là số nguyên đồng không âm.")
    _, last = month_bounds(day.year, day.month)
    return round(cumulative_vnd * last.day / day.day)


def forecast_at(
    versions: Iterable[LedgerVersion],
    day: date,
    limit_vnd: int,
    history_vnd: Sequence[int],
    config: BusinessConfig,
    predictor: Predictor | None = None,
) -> ForecastResult:
    """BR06, BR09, BR10: use only day-d data and fall back when history is short."""
    if day.day not in config.forecast_marks:
        raise ValueError("Ngày dự báo không thuộc mốc đã cấu hình.")
    entries = list(versions)
    features = checkpoint_features(entries, day, limit_vnd, history_vnd)
    first, last = month_bounds(day.year, day.month)
    cumulative = sum(
        item.amount_vnd
        for item in as_of_entries(entries, day)
        if first <= item.txn_date <= day and item.kind == "expense"
    )
    limitations = []
    if last.day != MODEL_TRAINING_MONTH_DAYS:
        limitations.append(
            f"Mô hình active được huấn luyện trên tháng {MODEL_TRAINING_MONTH_DAYS} ngày."
        )
    if len(history_vnd) < 3 or predictor is None:
        limitations.append("Thiếu ít nhất ba tháng lịch sử hoặc chưa có mô hình dự báo.")
        return ForecastResult(
            point_vnd=fallback_forecast(cumulative, day),
            lo80_vnd=None,
            hi80_vnd=None,
            p_exceed=None,
            method="linear_fallback",
            confidence="thấp",
            data_as_of=day,
            limitations=tuple(limitations),
            features=features,
        )
    visible = [
        item
        for item in as_of_entries(entries, day)
        if first <= item.txn_date <= day and item.kind == "expense"
    ]
    predictor_input = {key: value for key, value in features.items() if key != "mark_day"}
    predictor_input.update(
        {
            "limit": limit_vnd,
            "last_transaction_day": max((item.txn_date.day for item in visible), default=0),
            "last_entry_day": max((item.entered_at.date().day for item in visible), default=0),
        }
    )
    predicted = predictor(predictor_input, day.day)
    point = predicted.get("point")
    if isinstance(point, bool) or not isinstance(point, int) or point < 0:
        raise ValueError("Mô hình phải trả dự báo số nguyên đồng không âm.")
    for key in ("lo80", "hi80"):
        value = predicted.get(key)
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError("Khoảng dự báo phải là số nguyên đồng không âm.")
    probability = predicted.get("p_exceed")
    if probability is not None and not 0 <= float(cast(float, probability)) <= 1:
        raise ValueError("Xác suất vượt hạn mức không hợp lệ.")
    return ForecastResult(
        point_vnd=point,
        lo80_vnd=cast(int, predicted["lo80"]),
        hi80_vnd=cast(int, predicted["hi80"]),
        p_exceed=float(cast(float, probability)) if probability is not None else None,
        method=str(predicted.get("method", "active")),
        confidence=str(predicted.get("confidence", "chưa được đánh giá")),
        data_as_of=day,
        limitations=tuple(limitations),
        features=features,
        lo90_vnd=cast(int | None, predicted.get("lo90")),
        hi90_vnd=cast(int | None, predicted.get("hi90")),
        contributions=cast(dict[str, int] | None, predicted.get("contributions")),
    )
