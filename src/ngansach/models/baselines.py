"""The two notebook rule baselines."""

import numpy as np
import pandas as pd


def linear_extrapolation(table: pd.DataFrame) -> pd.Series:
    """BR09: extrapolate observed cumulative spending to day 30."""
    return table.cumulative / table.mark_day * 30


def typical_ratio(train: pd.DataFrame, marks: tuple[int, ...]) -> dict[int, float]:
    """BR10: learn a median cumulative share for each checkpoint from training only."""
    return {
        day: float(
            np.median(train[train.mark_day == day].cumulative / train[train.mark_day == day].total)
        )
        for day in marks
    }


def ratio_forecast(table: pd.DataFrame, ratios: dict[int, float]) -> pd.Series:
    """BR09: divide observed spending by the training-period typical ratio."""
    return table.cumulative / table.mark_day.map(ratios)
