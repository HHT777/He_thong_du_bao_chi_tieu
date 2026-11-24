"""Product defaults locked in decision 013; no service or web dependencies."""

import os
from math import isfinite
from dataclasses import dataclass


# Decision 013: active.json has no training-month-days key; the S0 model used 30 days.
MODEL_TRAINING_MONTH_DAYS = 30


@dataclass(frozen=True)
class BusinessConfig:
    """BR09, BR11, BR13, BR16, BR18: configurable proposed business thresholds."""

    forecast_marks: tuple[int, ...] = (10, 15, 20, 25)
    alert_theta: float = 1.01
    alert_p_star: float = 0.41
    alert_policy: str = "theta"
    alert_reissue_growth: float = 0.05
    review_median_multiplier: float = 3.0
    review_min_samples: int = 3
    review_limit_fraction: float = 0.30
    exceed_definition: str = "limit_at_close"

    def __post_init__(self) -> None:
        """BR09, BR11, BR13, BR16, BR18: reject invalid business configuration."""
        if not self.forecast_marks or any(day < 1 or day > 28 for day in self.forecast_marks):
            raise ValueError("Mốc dự báo phải nằm trong ngày 1–28 của mọi tháng.")
        if tuple(sorted(set(self.forecast_marks))) != self.forecast_marks:
            raise ValueError("Mốc dự báo phải tăng dần và không trùng.")
        if self.alert_policy not in {"theta", "probability"}:
            raise ValueError("Chính sách cảnh báo không hợp lệ.")
        if self.exceed_definition not in {"limit_at_close", "limit_at_alert"}:
            raise ValueError("Định nghĩa vượt hạn mức không hợp lệ.")
        if not isfinite(self.alert_theta) or not isfinite(self.alert_p_star):
            raise ValueError("Ngưỡng cảnh báo không hợp lệ.")
        if self.alert_theta <= 0 or not 0 <= self.alert_p_star <= 1:
            raise ValueError("Ngưỡng cảnh báo không hợp lệ.")
        if not all(
            isfinite(value)
            for value in (
                self.alert_reissue_growth,
                self.review_median_multiplier,
                self.review_limit_fraction,
            )
        ):
            raise ValueError("Ngưỡng rà soát hoặc phát lại không hợp lệ.")
        if self.alert_reissue_growth < 0 or self.review_median_multiplier <= 0:
            raise ValueError("Ngưỡng rà soát hoặc phát lại không hợp lệ.")
        if self.review_min_samples < 1 or not 0 <= self.review_limit_fraction <= 1:
            raise ValueError("Ngưỡng rà soát không hợp lệ.")

    @classmethod
    def from_environment(cls) -> "BusinessConfig":
        """BR09, BR11, BR13, BR16, BR18: load replaceable defaults from environment."""
        defaults = cls()
        marks = os.getenv("FORECAST_MARKS")
        return cls(
            forecast_marks=tuple(int(part.strip()) for part in marks.split(","))
            if marks
            else defaults.forecast_marks,
            alert_theta=float(os.getenv("ALERT_THETA", defaults.alert_theta)),
            alert_p_star=float(os.getenv("ALERT_P_STAR", defaults.alert_p_star)),
            alert_policy=os.getenv("ALERT_POLICY", defaults.alert_policy),
            alert_reissue_growth=float(
                os.getenv("ALERT_REISSUE_GROWTH", defaults.alert_reissue_growth)
            ),
            review_median_multiplier=float(
                os.getenv("REVIEW_MEDIAN_MULTIPLIER", defaults.review_median_multiplier)
            ),
            review_min_samples=int(os.getenv("REVIEW_MIN_SAMPLES", defaults.review_min_samples)),
            review_limit_fraction=float(
                os.getenv("REVIEW_LIMIT_FRACTION", defaults.review_limit_fraction)
            ),
            exceed_definition=os.getenv("EXCEED_DEFINITION", defaults.exceed_definition),
        )
