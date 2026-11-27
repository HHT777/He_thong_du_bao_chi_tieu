"""Verbatim random draw sequence from the source notebook, with English names."""

from pathlib import Path

import numpy as np
import pandas as pd

from ngansach.config import SimConfig


VIETNAMESE_COLUMNS = {
    "household_id": "Mã hộ",
    "period": "Kỳ (năm-tháng)",
    "month_of_year": "Tháng trong năm",
    "limit": "Hạn mức tháng (đồng)",
    "total": "Tổng chi cả tháng (đồng)",
    "over_limit": "Vượt hạn mức (1 = có)",
    "cross_day": "Ngày vượt hạn mức đầu tiên",
    "previous_month": "Chi tháng trước (đồng)",
    "previous_three_mean": "Chi trung bình 3 tháng trước (đồng)",
    "cumulative_5": "Chi lũy kế đến ngày 5 (đồng)",
    "cumulative_10": "Chi lũy kế đến ngày 10 (đồng)",
    "cumulative_15": "Chi lũy kế đến ngày 15 (đồng)",
    "cumulative_20": "Chi lũy kế đến ngày 20 (đồng)",
    "cumulative_25": "Chi lũy kế đến ngày 25 (đồng)",
    "cumulative_30": "Chi lũy kế đến ngày 30 (đồng)",
    "spike": "Có đột biến đơn lẻ (1 = có)",
    "streak": "Có chuỗi chi cao liên tiếp (1 = có)",
}


def generate_with_daily(cfg: SimConfig) -> tuple[pd.DataFrame, np.ndarray]:
    """Generate notebook-identical rows and rounded daily VND for all simulated months."""
    rng = np.random.default_rng(cfg.seed)
    base = rng.lognormal(np.log(cfg.base_monthly), cfg.base_sigma, cfg.n_households)
    early_factor = rng.uniform(0, 1.2, cfg.n_households)
    margin = rng.uniform(0, cfg.limit_margin_max, cfg.n_households)
    days = np.arange(1, 31)
    weekend = np.where((days % 7) >= 5, 1.2, 1.0)
    rows = []
    daily = np.empty((cfg.n_households, cfg.n_months, 30), dtype=np.int64)
    for household in range(cfg.n_households):
        history: list[int] = []
        for month in range(cfg.n_months):
            month_of_year = month % 12
            season = (
                cfg.seasonal_jan_feb
                if month_of_year in (0, 1)
                else cfg.seasonal_dec
                if month_of_year == 11
                else 1.0
            )
            expected = base[household] * season * (1 + cfg.trend_per_month * month)
            monthly_total = expected * np.exp(rng.normal(0, cfg.sigma) - cfg.sigma**2 / 2)
            weights = (1 + early_factor[household] * np.exp(-days / 6)) * weekend
            amounts = (
                monthly_total
                * weights
                / weights.sum()
                * np.exp(rng.normal(0, cfg.daily_sigma, 30) - cfg.daily_sigma**2 / 2)
            )
            spike = streak = 0
            if rng.random() < cfg.spike_probability:
                spike = 1
                amounts[rng.integers(4, 30)] += monthly_total * rng.uniform(0.15, 0.35)
            if rng.random() < cfg.streak_probability:
                streak = 1
                start = rng.integers(4, 25)
                amounts[start : start + rng.integers(3, 6)] *= rng.uniform(1.8, 2.5)
            amounts = np.round(amounts / cfg.round_day) * cfg.round_day
            daily[household, month] = amounts.astype(np.int64)
            cumulative = np.cumsum(amounts)
            limit = np.round(expected * (1 + margin[household]) / cfg.round_limit) * cfg.round_limit
            total = cumulative[-1]
            over_limit = total > limit
            cross_day = int(np.argmax(cumulative > limit)) + 1 if over_limit else 0
            if len(history) >= 3:
                rows.append(
                    {
                        "household_id": household,
                        "month": month,
                        "limit": limit,
                        "total": total,
                        "over_limit": int(over_limit),
                        "cross_day": cross_day,
                        "spike": spike,
                        "streak": streak,
                        "previous_month": history[-1],
                        "previous_three_mean": (
                            np.round(np.mean(history[-3:]) / cfg.round_day) * cfg.round_day
                        ),
                        "month_of_year": month_of_year + 1,
                        **{
                            f"cumulative_{day}": cumulative[day - 1]
                            for day in (5, 10, 15, 20, 25, 30)
                        },
                    }
                )
            history.append(total)
    frame = pd.DataFrame(rows)
    categorical = {
        "household_id",
        "month",
        "over_limit",
        "cross_day",
        "spike",
        "streak",
        "month_of_year",
    }
    numeric = frame.select_dtypes("number").columns.difference(categorical)
    frame[numeric] = frame[numeric].astype("int64")
    return frame, daily


def generate(cfg: SimConfig) -> pd.DataFrame:
    """Return notebook-identical exported-month rows without the daily array."""
    return generate_with_daily(cfg)[0]


def export_vietnamese_csv(frame: pd.DataFrame, path: str | Path) -> pd.DataFrame:
    """Export the exact legacy column order with a UTF-8 BOM."""
    output = frame.copy()
    output["period"] = (
        (2023 + output.month // 12).astype(str)
        + "-"
        + (output.month % 12 + 1).astype(str).str.zfill(2)
    )
    columns = list(VIETNAMESE_COLUMNS)
    output = output[columns].rename(columns=VIETNAMESE_COLUMNS)
    output.to_csv(path, index=False, encoding="utf-8-sig", lineterminator="\n")
    return output
