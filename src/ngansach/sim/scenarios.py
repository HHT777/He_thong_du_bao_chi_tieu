"""Additional simulated scenarios; S0 retains the P1 random stream exactly."""

from dataclasses import dataclass

import numpy as np
import pandas as pd

from ngansach.config import SimConfig
from ngansach.sim.generator import generate_with_daily


SCENARIOS = ("S0", "S1", "S2", "S3")
ASSUMPTIONS = {
    "S0": "Bộ sinh P1 không thay đổi.",
    "S1": "Ngày nhận lương/hóa đơn cố định theo hộ; dồn 15–30% tổng chi tháng vào ngày đó, giữ tổng tháng.",
    "S2": "Từ tháng 18, 30% hộ đổi mức chi ×U(0,85;1,15); hạn mức giữ theo kỳ vọng cũ.",
    "S3": "Mỗi tháng xác suất 15% thêm khoản lớn 20–60% tổng tháng vào ngày ngẫu nhiên.",
}


@dataclass(frozen=True)
class ScenarioData:
    frame: pd.DataFrame
    daily: np.ndarray
    scenario: str
    assumptions: str


def _move_to_day(units: np.ndarray, target_day: int, amount: int) -> None:
    """Move integer 50k VND units without changing the monthly total."""
    donors = units.copy()
    donors[target_day] = 0
    amount = min(amount, int(donors.sum()))
    if amount <= 0:
        return
    fractional = donors / donors.sum() * amount
    removal = np.floor(fractional).astype(np.int64)
    remaining = amount - int(removal.sum())
    if remaining:
        order = np.argsort(-(fractional - removal), kind="stable")
        for index in order:
            if remaining == 0:
                break
            if removal[index] < donors[index]:
                removal[index] += 1
                remaining -= 1
    units -= removal
    units[target_day] += amount


def _rebuild_frame(original: pd.DataFrame, daily: np.ndarray, cfg: SimConfig) -> pd.DataFrame:
    """Recompute totals, history and checkpoints after a scenario changes daily cash flow."""
    rows = []
    original_rows = original.set_index(["household_id", "month"])
    for household in range(cfg.n_households):
        history: list[int] = []
        for month in range(cfg.n_months):
            cumulative = np.cumsum(daily[household, month])
            total = int(cumulative[-1])
            if month >= 3:
                row = original_rows.loc[(household, month)].to_dict()
                limit = int(row["limit"])
                row["household_id"] = household
                row["month"] = month
                row["total"] = total
                row["over_limit"] = int(total > limit)
                row["cross_day"] = int(np.argmax(cumulative > limit)) + 1 if total > limit else 0
                row["previous_month"] = history[-1]
                row["previous_three_mean"] = int(
                    np.round(np.mean(history[-3:]) / cfg.round_day) * cfg.round_day
                )
                for day in (5, 10, 15, 20, 25, 30):
                    row[f"cumulative_{day}"] = int(cumulative[day - 1])
                rows.append(row)
            history.append(total)
    return pd.DataFrame(rows)[original.columns].astype(original.dtypes.to_dict())


def generate_scenario(cfg: SimConfig, scenario: str) -> ScenarioData:
    """Generate S0–S3 with an independent scenario RNG and explicit assumptions."""
    if scenario not in SCENARIOS:
        raise ValueError(f"Unknown scenario: {scenario}")
    original, daily = generate_with_daily(cfg)
    if scenario == "S0":
        return ScenarioData(original, daily, scenario, ASSUMPTIONS[scenario])
    daily = daily.copy()
    rng = np.random.default_rng(cfg.seed + 10_000)
    if scenario == "S1":
        paydays = rng.choice(np.asarray([1, 5, 10, 15, 25]), size=cfg.n_households)
        for household in range(cfg.n_households):
            for month in range(cfg.n_months):
                units = daily[household, month] // cfg.round_day
                fraction = rng.uniform(0.15, 0.30)
                _move_to_day(units, int(paydays[household]) - 1, round(int(units.sum()) * fraction))
                daily[household, month] = units * cfg.round_day
    elif scenario == "S2":
        selected = rng.choice(cfg.n_households, size=round(cfg.n_households * 0.30), replace=False)
        factors = rng.uniform(0.85, 1.15, size=len(selected))
        for selected_household, selected_factor in zip(selected, factors):
            daily[selected_household, 18:] = (
                np.round(daily[selected_household, 18:] * selected_factor / cfg.round_day)
                * cfg.round_day
            ).astype(np.int64)
    else:
        for household in range(cfg.n_households):
            for month in range(cfg.n_months):
                if rng.random() < 0.15:
                    day = rng.integers(0, 30)
                    shock_factor = rng.uniform(0.20, 0.60)
                    shock = int(
                        np.round(daily[household, month].sum() * shock_factor / cfg.round_day)
                    )
                    daily[household, month, day] += shock * cfg.round_day
    return ScenarioData(
        _rebuild_frame(original, daily, cfg), daily, scenario, ASSUMPTIONS[scenario]
    )
