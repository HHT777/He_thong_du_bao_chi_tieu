"""Paired household bootstrap for forecast and alert-cost differences."""

import numpy as np
import pandas as pd

from ngansach.experiment import alert_arrays


def _interval(
    differences: np.ndarray, denominators: np.ndarray, seed: int, iterations: int
) -> list[float]:
    rng = np.random.default_rng(seed)
    indices = rng.integers(0, len(differences), (iterations, len(differences)))
    draws = differences[indices].sum(axis=1) / denominators[indices].sum(axis=1)
    return [float(value) for value in np.percentile(draws, (2.5, 97.5))]


def paired_wape(
    table: pd.DataFrame, method: str, baseline: str, day: int, seed: int, iterations: int = 1000
) -> dict[str, float | list[float]]:
    """Bootstrap WAPE(method) minus WAPE(baseline) by whole household."""
    rows = table[table.mark_day == day]
    grouped = rows.groupby("household_id", sort=True)
    numerator = grouped.apply(
        lambda group: np.abs(group[method] - group.total).sum()
        - np.abs(group[baseline] - group.total).sum(),
        include_groups=False,
    ).to_numpy()
    total = grouped.total.sum().to_numpy()
    return {
        "difference": float(numerator.sum() / total.sum()),
        "ci95": _interval(numerator, total, seed, iterations),
    }


def _period_loss(
    table: pd.DataFrame, method: str, theta: float, k: int, marks: tuple[int, ...]
) -> pd.DataFrame:
    forecasts, limits, cross = alert_arrays(table, method)
    triggered = forecasts >= theta * limits[:, None]
    has_alert = triggered.any(1)
    first_alert = np.where(has_alert, np.asarray(marks)[triggered.argmax(1)], 0)
    hit = (cross > 0) & has_alert & (first_alert < cross)
    loss = ((cross == 0) & has_alert).astype(int) + k * ((cross > 0) & ~hit).astype(int)
    periods = table.sort_values(["household_id", "month", "mark_day"]).iloc[:: len(marks)]
    return pd.DataFrame({"household_id": periods.household_id.to_numpy(), "loss": loss})


def paired_cost(
    table: pd.DataFrame,
    method: str,
    baseline: str,
    theta_method: float,
    theta_baseline: float,
    k: int,
    marks: tuple[int, ...],
    seed: int,
    iterations: int = 1000,
) -> dict[str, float | list[float]]:
    """Bootstrap alert cost(method) minus cost(baseline) by whole household."""
    method_loss = _period_loss(table, method, theta_method, k, marks)
    baseline_loss = _period_loss(table, baseline, theta_baseline, k, marks)
    difference = method_loss.loss.to_numpy() - baseline_loss.loss.to_numpy()
    paired = method_loss.assign(difference=difference)
    grouped = paired.groupby("household_id", sort=True)
    numerators = grouped.difference.sum().to_numpy()
    denominators = grouped.size().to_numpy()
    return {
        "difference": float(numerators.sum() / denominators.sum()),
        "ci95": _interval(numerators, denominators, seed, iterations),
    }
