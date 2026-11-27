"""Validation-only residual policy and paired household cost comparisons."""

from typing import cast

import numpy as np
import pandas as pd

from ngansach.evaluation.alerts import evaluate_alerts, tune_theta
from ngansach.experiment import alert_arrays
from ngansach.models.probabilistic import conformal_quantile, probability_metrics


PROBABILITY_GRID = np.round(np.arange(0, 1.001, 0.01), 2)


def residual_policy(
    validation: pd.DataFrame, test: pd.DataFrame, method: str, marks: tuple[int, ...]
) -> dict[str, object]:
    """BR06, BR11: derive probabilities and intervals from validation residuals only."""
    val_probability = np.empty(len(validation), dtype=float)
    test_probability = np.empty(len(test), dtype=float)
    coverage: dict[str, dict[str, float]] = {}
    metrics: dict[str, dict[str, float]] = {}
    calibration_sizes: dict[str, int] = {}
    for day in marks:
        val_mask = validation.mark_day.to_numpy() == day
        test_mask = test.mark_day.to_numpy() == day
        val_rows = validation.loc[val_mask]
        test_rows = test.loc[test_mask]
        residuals = (val_rows.total - val_rows[method]).to_numpy(dtype=float)
        calibration_sizes[str(day)] = len(residuals)
        val_probability[val_mask] = np.mean(
            val_rows[method].to_numpy()[:, None] + residuals[None, :]
            > val_rows["limit"].to_numpy()[:, None],
            axis=1,
        )
        test_probability[test_mask] = np.mean(
            test_rows[method].to_numpy()[:, None] + residuals[None, :]
            > test_rows["limit"].to_numpy()[:, None],
            axis=1,
        )
        coverage[str(day)] = {}
        for nominal in (0.80, 0.90):
            radius = conformal_quantile(residuals, nominal)
            covered = np.abs(test_rows.total.to_numpy() - test_rows[method].to_numpy()) <= radius
            coverage[str(day)][str(int(nominal * 100))] = float(covered.mean())
        labels = (test_rows.total > test_rows["limit"]).astype(int).to_numpy()
        score = probability_metrics(labels, test_probability[test_mask])
        metrics[str(day)] = {key: cast(float, score[key]) for key in ("brier", "ece10")}
    return {
        "validation_probability": val_probability,
        "test_probability": test_probability,
        "coverage": coverage,
        "probability_metrics": metrics,
        "calibration_sizes": calibration_sizes,
    }


def period_losses(
    forecasts: np.ndarray,
    limits: np.ndarray,
    cross_day: np.ndarray,
    threshold: float,
    k: int,
    marks: tuple[int, ...],
) -> np.ndarray:
    """BR11: return the exact notebook loss for every period."""
    triggered = forecasts >= threshold * limits[:, None]
    has_alert = triggered.any(axis=1)
    first_day = np.where(has_alert, np.asarray(marks)[triggered.argmax(axis=1)], 0)
    hit = (cross_day > 0) & has_alert & (first_day < cross_day)
    return ((cross_day == 0) & has_alert).astype(int) + k * ((cross_day > 0) & ~hit)


def paired_household_components(
    household_ids: np.ndarray, losses_a: np.ndarray, losses_b: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """BR11: retain whole-household loss numerators for repeatable paired bootstrap."""
    unique, inverse = np.unique(household_ids, return_inverse=True)
    numerators = np.bincount(inverse, weights=losses_a - losses_b)
    denominators = np.bincount(inverse)
    return unique, numerators, denominators


def paired_interval(
    numerators: np.ndarray, denominators: np.ndarray, seed: int, iterations: int = 1000
) -> list[float]:
    """Bootstrap paired cost by resampling whole households with a fixed seed."""
    rng = np.random.default_rng(seed)
    indices = rng.integers(0, len(numerators), (iterations, len(numerators)))
    draws = numerators[indices].sum(axis=1) / denominators[indices].sum(axis=1)
    return [float(value) for value in np.percentile(draws, (2.5, 97.5))]


def compare_policies(
    validation: pd.DataFrame,
    test: pd.DataFrame,
    method: str,
    val_probability: np.ndarray,
    test_probability: np.ndarray,
    k: int,
    marks: tuple[int, ...],
    bootstrap_seed: int,
    iterations: int = 1000,
) -> dict[str, object]:
    """BR11: tune theta and p* on validation, compare paired costs on test."""
    val_forecasts, val_limits, val_cross = alert_arrays(validation, method)
    test_forecasts, test_limits, test_cross = alert_arrays(test, method)
    val_prob, _, _ = alert_arrays(validation.assign(probability=val_probability), "probability")
    test_prob, _, _ = alert_arrays(test.assign(probability=test_probability), "probability")
    theta = tune_theta(val_forecasts, val_limits, val_cross, k, marks)
    ones = np.ones(len(val_cross), dtype=float)
    p_star = float(
        PROBABILITY_GRID[
            np.argmin(
                [
                    evaluate_alerts(val_prob, ones, val_cross, value, k, marks)["cost"]
                    for value in PROBABILITY_GRID
                ]
            )
        ]
    )
    theta_loss = period_losses(test_forecasts, test_limits, test_cross, theta, k, marks)
    probability_loss = period_losses(
        test_prob, np.ones(len(test_cross), dtype=float), test_cross, p_star, k, marks
    )
    periods = test.sort_values(["household_id", "month", "mark_day"]).iloc[:: len(marks)]
    household_ids, numerators, denominators = paired_household_components(
        periods.household_id.to_numpy(), probability_loss, theta_loss
    )
    return {
        "theta": theta,
        "p_star": p_star,
        "theta_cost": float(theta_loss.mean()),
        "probability_cost": float(probability_loss.mean()),
        "difference": float(numerators.sum() / denominators.sum()),
        "ci95": paired_interval(numerators, denominators, bootstrap_seed, iterations),
        "household_ids": household_ids.astype(int).tolist(),
        "household_numerators": numerators.astype(int).tolist(),
        "household_denominators": denominators.astype(int).tolist(),
    }


def stratified_seed_interval(cells: list[dict[str, object]], seed: int) -> dict[str, object]:
    """Bootstrap households inside each seed, then average each sampled grid cell."""
    rng = np.random.default_rng(seed)
    draws = np.zeros(1000, dtype=float)
    differences = []
    for cell in cells:
        numerator = np.asarray(cell["household_numerators"], dtype=float)
        denominator = np.asarray(cell["household_denominators"], dtype=float)
        differences.append(float(numerator.sum() / denominator.sum()))
        indices = rng.integers(0, len(numerator), (1000, len(numerator)))
        draws += numerator[indices].sum(axis=1) / denominator[indices].sum(axis=1)
    draws /= len(cells)
    return {
        "mean_difference": float(np.mean(differences)),
        "ci95": [float(value) for value in np.percentile(draws, (2.5, 97.5))],
        "n_seeds": len(cells),
        "bootstrap_iterations": 1000,
        "bootstrap_seed": seed,
    }
