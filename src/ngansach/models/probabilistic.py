"""Validation-only calibration for exceedance probabilities and LR intervals."""

from dataclasses import dataclass
from typing import cast

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, log_loss, roc_auc_score

from ngansach.features import FEATURES


@dataclass
class ProbabilisticResult:
    validation_probabilities: dict[str, np.ndarray]
    test_probabilities: dict[str, np.ndarray]
    intervals: dict[str, dict[int, np.ndarray]]
    residuals_by_mark: dict[int, np.ndarray]


def _empirical_probability(
    point: np.ndarray, limits: np.ndarray, residuals: np.ndarray
) -> np.ndarray:
    return np.mean(point[:, None] + residuals[None, :] > limits[:, None], axis=1)


def conformal_quantile(residuals: np.ndarray, coverage: float) -> float:
    """Use the finite-sample split-conformal absolute-residual quantile."""
    rank = min(len(residuals), int(np.ceil((len(residuals) + 1) * coverage)))
    return float(np.sort(np.abs(residuals))[rank - 1])


def fit_probabilistic(
    train: pd.DataFrame,
    validation: pd.DataFrame,
    test: pd.DataFrame,
    marks: tuple[int, ...],
    seed: int,
) -> ProbabilisticResult:
    """BR06, BR11: fit classifiers on train; calibrate only on validation."""
    y_train = (train.total > train["limit"]).astype(int)
    logistic = LogisticRegression(max_iter=1000, random_state=seed).fit(
        train[list(FEATURES)], y_train
    )
    histgb = HistGradientBoostingClassifier(random_state=seed).fit(train[list(FEATURES)], y_train)
    raw = {
        "logistic": (
            logistic.predict_proba(validation[list(FEATURES)])[:, 1],
            logistic.predict_proba(test[list(FEATURES)])[:, 1],
        ),
        "histgb_cal": (
            histgb.predict_proba(validation[list(FEATURES)])[:, 1],
            histgb.predict_proba(test[list(FEATURES)])[:, 1],
        ),
    }
    val_probs = {name: np.empty(len(validation), dtype=float) for name in ("conformal_lr", *raw)}
    test_probs = {name: np.empty(len(test), dtype=float) for name in ("conformal_lr", *raw)}
    intervals: dict[str, dict[int, np.ndarray]] = {"80": {}, "90": {}}
    residuals_by_mark = {}
    for day in marks:
        val_mask = validation.mark_day.to_numpy() == day
        test_mask = test.mark_day.to_numpy() == day
        val_rows = validation.loc[val_mask]
        test_rows = test.loc[test_mask]
        residuals = (val_rows.total - val_rows.lr).to_numpy(dtype=float)
        residuals_by_mark[day] = np.sort(residuals)
        val_probs["conformal_lr"][val_mask] = _empirical_probability(
            val_rows.lr.to_numpy(), val_rows["limit"].to_numpy(), residuals
        )
        test_probs["conformal_lr"][test_mask] = _empirical_probability(
            test_rows.lr.to_numpy(), test_rows["limit"].to_numpy(), residuals
        )
        for coverage, key in ((0.80, "80"), (0.90, "90")):
            radius = conformal_quantile(residuals, coverage)
            intervals[key][day] = np.column_stack(
                (test_rows.lr.to_numpy() - radius, test_rows.lr.to_numpy() + radius)
            )
        labels = (val_rows.total > val_rows["limit"]).astype(int).to_numpy()
        for name, (raw_val, raw_test) in raw.items():
            if name == "logistic":
                val_logit = np.log(
                    np.clip(raw_val[val_mask], 1e-6, 1 - 1e-6)
                    / np.clip(1 - raw_val[val_mask], 1e-6, 1 - 1e-6)
                )
                test_logit = np.log(
                    np.clip(raw_test[test_mask], 1e-6, 1 - 1e-6)
                    / np.clip(1 - raw_test[test_mask], 1e-6, 1 - 1e-6)
                )
                calibrator = LogisticRegression(random_state=seed).fit(
                    val_logit.reshape(-1, 1), labels
                )
                val_probs[name][val_mask] = calibrator.predict_proba(val_logit.reshape(-1, 1))[:, 1]
                test_probs[name][test_mask] = calibrator.predict_proba(test_logit.reshape(-1, 1))[
                    :, 1
                ]
            else:
                calibrator = IsotonicRegression(out_of_bounds="clip").fit(raw_val[val_mask], labels)
                val_probs[name][val_mask] = calibrator.predict(raw_val[val_mask])
                test_probs[name][test_mask] = calibrator.predict(raw_test[test_mask])
    return ProbabilisticResult(val_probs, test_probs, intervals, residuals_by_mark)


def reliability(
    labels: np.ndarray, probabilities: np.ndarray, bins: int = 10
) -> list[dict[str, float | int | None]]:
    """Return count, mean probability and observed rate for equal-width bins."""
    edges = np.linspace(0, 1, bins + 1)
    result = []
    for index in range(bins):
        mask = (probabilities >= edges[index]) & (
            probabilities < edges[index + 1] if index < bins - 1 else probabilities <= 1
        )
        result.append(
            {
                "lo": float(edges[index]),
                "hi": float(edges[index + 1]),
                "count": int(mask.sum()),
                "mean_predicted": float(probabilities[mask].mean()) if mask.any() else None,
                "observed_rate": float(labels[mask].mean()) if mask.any() else None,
            }
        )
    return result


def probability_metrics(labels: np.ndarray, probabilities: np.ndarray) -> dict[str, object]:
    """Return Brier, log loss, ROC-AUC, ECE(10), and reliability bins."""
    clipped = np.clip(probabilities, 1e-6, 1 - 1e-6)
    bins = reliability(labels, probabilities)
    ece = sum(
        (cast(int, item["count"]) / len(labels))
        * abs(cast(float, item["mean_predicted"]) - cast(float, item["observed_rate"]))
        for item in bins
        if item["count"]
    )
    return {
        "brier": float(brier_score_loss(labels, probabilities)),
        "log_loss": float(log_loss(labels, clipped, labels=[0, 1])),
        "roc_auc": float(roc_auc_score(labels, probabilities))
        if len(np.unique(labels)) == 2
        else None,
        "ece10": float(ece),
        "reliability": bins,
    }
