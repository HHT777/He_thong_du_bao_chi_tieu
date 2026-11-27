"""Notebook model hyperparameters without tuning or replacement."""

from typing import Protocol

import numpy as np

from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from xgboost import XGBRegressor


class Regressor(Protocol):
    """Only the estimator methods used by the fixed notebook workflow."""

    def fit(self, x: object, y: object) -> object: ...

    def predict(self, x: object) -> np.ndarray: ...


def make_models(seed: int) -> dict[str, Regressor]:
    """Construct LR, RF, and XGBoost with the source notebook parameters."""
    return {
        "lr": LinearRegression(),
        "rf": RandomForestRegressor(
            n_estimators=300, min_samples_leaf=5, random_state=seed, n_jobs=1
        ),
        "xgb": XGBRegressor(
            n_estimators=500,
            max_depth=4,
            learning_rate=0.05,
            subsample=0.8,
            tree_method="hist",
            random_state=seed,
            n_jobs=1,
        ),
    }
