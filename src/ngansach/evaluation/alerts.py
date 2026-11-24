"""Notebook alert definitions and validation-set threshold selection."""

import numpy as np


def evaluate_alerts(
    forecasts: np.ndarray,
    limits: np.ndarray,
    cross_day: np.ndarray,
    theta: float,
    k: int,
    marks: tuple[int, ...] = (10, 15, 20, 25),
) -> dict[str, float | int]:
    """BR11: count timely hits, false alarms, misses, and assumed cost."""
    triggered = forecasts >= theta * limits[:, None]
    has_alert = triggered.any(1)
    alert_day = np.where(has_alert, np.asarray(marks)[triggered.argmax(1)], 0)
    over = cross_day > 0
    hit = over & has_alert & (alert_day < cross_day)
    missed = over & ~hit
    false_alarm = ~over & has_alert
    return {
        "cost": float((false_alarm.sum() + k * missed.sum()) / len(limits)),
        "recall": float(hit.sum() / max(over.sum(), 1)),
        "false_alarm_rate": float(false_alarm.sum() / max((~over).sum(), 1)),
        "lead_days": float((cross_day - alert_day)[hit].mean()) if hit.any() else float("nan"),
        "false_alarms": int(false_alarm.sum()),
        "misses": int(missed.sum()),
        "over_periods": int(over.sum()),
    }


def tune_theta(
    forecasts: np.ndarray,
    limits: np.ndarray,
    cross_day: np.ndarray,
    k: int,
    marks: tuple[int, ...] = (10, 15, 20, 25),
) -> float:
    """BR11: choose the first minimum on the notebook's validation grid."""
    grid = np.round(np.arange(0.80, 1.201, 0.01), 2)
    index = np.argmin(
        [evaluate_alerts(forecasts, limits, cross_day, value, k, marks)["cost"] for value in grid]
    )
    return float(grid[index])
