"""One fixed experiment matching the source notebook's data flow."""

import numpy as np
import pandas as pd

from ngansach.config import SimConfig
from ngansach.evaluation.alerts import evaluate_alerts, tune_theta
from ngansach.features import FEATURES, build_mark_table
from ngansach.models.baselines import linear_extrapolation, ratio_forecast, typical_ratio
from ngansach.models.registry import Regressor, make_models
from ngansach.sim.generator import generate
from ngansach.splits import temporal_split


METHODS = ("lr", "rf", "xgb", "linear", "ratio")


def train_and_predict(
    frame: pd.DataFrame,
    cfg: SimConfig,
    normalize_by: str = "limit",
    feature_columns: tuple[str, ...] = FEATURES,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, dict[str, Regressor]]:
    """BR06, BR09: fit on training months and forecast at fixed checkpoints."""
    table = build_mark_table(frame, cfg.marks, normalize_by=normalize_by)
    train, validation, test = temporal_split(table)
    ratios = typical_ratio(train, cfg.marks)
    scale_column = "limit" if normalize_by == "limit" else "previous_three_mean"
    target = train.total / train[scale_column]
    models = make_models(cfg.seed)
    for model in models.values():
        model.fit(train[list(feature_columns)], target)
    for partition in (train, validation, test):
        for name, model in models.items():
            partition[name] = (
                model.predict(partition[list(feature_columns)]) * partition[scale_column]
            )
        partition["ratio"] = ratio_forecast(partition, ratios)
        partition["linear"] = linear_extrapolation(partition)
    return train, validation, test, models


def alert_arrays(table: pd.DataFrame, method: str) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Sort period checkpoints exactly as the notebook before alert scoring."""
    ordered = table.sort_values(["household_id", "month", "mark_day"])
    marks = ordered.mark_day.nunique()
    forecasts = ordered[method].to_numpy().reshape(-1, marks)
    periods = ordered.iloc[::marks]
    return forecasts, periods["limit"].to_numpy(), periods.cross_day.to_numpy()


def evaluate_rq2(
    validation: pd.DataFrame,
    test: pd.DataFrame,
    k: int,
    marks: tuple[int, ...] = (10, 15, 20, 25),
) -> dict[str, dict[str, float | int | None]]:
    """BR11: tune each threshold on validation, score once on test."""
    result: dict[str, dict[str, float | int | None]] = {}
    for method in METHODS:
        val_forecasts, val_limits, val_cross = alert_arrays(validation, method)
        test_forecasts, test_limits, test_cross = alert_arrays(test, method)
        theta = tune_theta(val_forecasts, val_limits, val_cross, k, marks)
        result[method] = {
            "theta": theta,
            **evaluate_alerts(test_forecasts, test_limits, test_cross, theta, k, marks),
        }
    forecasts, limits, cross = alert_arrays(test, "lr")
    result["never"] = {"theta": None, **evaluate_alerts(forecasts, limits, cross, 99, k, marks)}
    result["always"] = {"theta": 0.0, **evaluate_alerts(forecasts, limits, cross, 0, k, marks)}
    return result


def run_experiment(cfg: SimConfig) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Generate and score one explicitly configured simulation run."""
    frame = generate(cfg)
    train, validation, test, _ = train_and_predict(frame, cfg)
    return frame, train, validation, test
