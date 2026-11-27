"""Notebook-compatible aggregate metrics and clustered bootstrap."""

import numpy as np
import pandas as pd


def wape(forecast: np.ndarray | pd.Series, actual: np.ndarray | pd.Series) -> float:
    """Return weighted absolute percentage error."""
    return float(np.abs(forecast - actual).sum() / actual.sum())


def mae(forecast: np.ndarray | pd.Series, actual: np.ndarray | pd.Series) -> float:
    """Return mean absolute error in VND."""
    return float(np.abs(forecast - actual).mean())


def bootstrap_diff_by_household(
    table: pd.DataFrame,
    method: str,
    baseline: str = "lr",
    marks: tuple[int, ...] = (10, 15, 20, 25),
    iterations: int = 1000,
    seed: int = 1,
) -> dict[int, tuple[float, float]]:
    """Resample households and compute notebook WAPE-difference intervals."""
    rng = np.random.default_rng(seed)
    result = {}
    for day in marks:
        rows = table[table.mark_day == day]
        grouped = rows.groupby("household_id")
        sums = grouped.apply(
            lambda group: pd.Series(
                {
                    "total": group.total.sum(),
                    "method": np.abs(group[method] - group.total).sum(),
                    "baseline": np.abs(group[baseline] - group.total).sum(),
                }
            ),
            include_groups=False,
        )
        draws = rng.integers(0, len(sums), (iterations, len(sums)))
        difference = (
            sums.method.values[draws].sum(1) - sums.baseline.values[draws].sum(1)
        ) / sums.total.values[draws].sum(1)
        bounds = np.percentile(difference, [2.5, 97.5])
        result[day] = (float(bounds[0]), float(bounds[1]))
    return result
