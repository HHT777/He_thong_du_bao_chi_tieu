"""Notebook model hyperparameters without tuning or replacement."""

from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from xgboost import XGBRegressor


def make_models(seed: int) -> dict[str, object]:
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
