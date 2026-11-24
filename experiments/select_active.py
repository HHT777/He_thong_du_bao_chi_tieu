"""E5: choose one deployable point model only after the full E4 grid exists."""

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression

from ngansach.cli import git_sha, library_versions
from ngansach.config import SimConfig
from ngansach.evaluation.alerts import evaluate_alerts, tune_theta
from ngansach.experiment import alert_arrays
from ngansach.features import FEATURES, build_mark_table
from ngansach.models.probabilistic import conformal_quantile
from ngansach.models.registry import make_models
from ngansach.sim.scenarios import generate_scenario
from ngansach.splits import temporal_split


ROOT = Path(__file__).resolve().parents[1]
ROBUSTNESS = ROOT / "artifacts/results/e4_robustness.json"
RESULT = ROOT / "artifacts/results/select_active.json"
ACTIVE_MODEL = ROOT / "artifacts/models/active.joblib"
ACTIVE_META = ROOT / "artifacts/models/active.json"
E6_RESULT = ROOT / "artifacts/results/e6_normalized_conformal.json"
ORDER = ("lr", "rf", "xgb")
SIGMAS = (0.08, 0.12, 0.18)


def _write_json(path: Path, payload: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )


def choose_model(cells: list[dict[str, object]]) -> dict[str, object]:
    """Choose lowest mean k=3 cost, preferring simpler within paired one-SE gap."""
    costs = {method: np.asarray([cell["cost3"][method] for cell in cells]) for method in ORDER}
    means = {method: float(costs[method].mean()) for method in ORDER}
    best = min(ORDER, key=lambda method: means[method])
    differences = {}
    eligible = []
    for method in ORDER:
        difference = costs[method] - costs[best]
        se = (
            float(difference.std(ddof=1) / np.sqrt(len(difference))) if len(difference) > 1 else 0.0
        )
        gap = means[method] - means[best]
        differences[method] = {
            "gap_vs_best": gap,
            "paired_standard_error": se,
            "ci95_approx": [gap - 1.96 * se, gap + 1.96 * se],
        }
        if gap <= se + 1e-12:
            eligible.append(method)
    selected = next(method for method in ORDER if method in eligible)
    return {
        "selected": selected,
        "minimum_mean": best,
        "mean_cost3": means,
        "comparison": differences,
        "simpler_first": list(ORDER),
    }


def choose_alert_policy(aggregate: dict[str, object], method: str) -> dict[str, object]:
    """BR11: apply locked decision 006 to paired k=3 cost intervals."""
    evidence = {}
    for scenario in ("S0", "S1", "S2", "S3"):
        evidence[scenario] = {}
        for sigma in SIGMAS:
            key = f"{scenario}|{sigma:.2f}"
            try:
                score = aggregate["summary"][key]["policy_prob_vs_theta"][method]["3"]
                lower, upper = score["ci95"]
                if score["n_seeds"] != 20:
                    raise KeyError("incomplete seed count")
                evidence[scenario][f"{sigma:.2f}"] = {
                    "mean_difference": score["mean_difference"],
                    "ci95": [lower, upper],
                    "strictly_lower": upper < 0,
                    "not_worse": upper <= 0,
                }
            except (KeyError, TypeError):
                return {
                    "recommended": "theta",
                    "reason": "INCOMPLETE_EVIDENCE",
                    "evidence": evidence,
                }
    s0_s1 = all(
        sum(item["strictly_lower"] for item in evidence[scenario].values()) >= 2
        for scenario in ("S0", "S1")
    )
    s2_s3 = all(
        all(item["not_worse"] for item in evidence[scenario].values()) for scenario in ("S2", "S3")
    )
    return {
        "recommended": "probability" if s0_s1 and s2_s3 else "theta",
        "reason": "DECISION_006_ALL_CONDITIONS_MET" if s0_s1 and s2_s3 else "DECISION_006_DEFAULT",
        "evidence": evidence,
    }


def _validation_residuals(
    train: pd.DataFrame, validation: pd.DataFrame, method: str, seed: int
) -> tuple[dict[int, np.ndarray], np.ndarray]:
    model = make_models(seed)[method]
    model.fit(train[list(FEATURES)], train.total / train["limit"])
    point = np.asarray(model.predict(validation[list(FEATURES)]), dtype=float) * validation[
        "limit"
    ].to_numpy(dtype=float)
    residuals = {
        day: np.sort(
            (
                validation.loc[validation.mark_day == day, "total"]
                - point[validation.mark_day.to_numpy() == day]
            ).to_numpy()
        )
        for day in (10, 15, 20, 25)
    }
    return residuals, point


def _interval_calibration(
    validation: pd.DataFrame, point: np.ndarray, method: str
) -> tuple[str, dict[str, dict[str, object]]]:
    """BR06: calibrate the E6 interval on validation only when E6 passed."""
    interval_method = "original"
    if method == "lr" and E6_RESULT.is_file():
        e6 = json.loads(E6_RESULT.read_text(encoding="utf-8"))
        if (
            e6.get("status") == "COMPLETE"
            and e6.get("completed_seeds") == 20
            and e6.get("acceptance", {}).get("accepted") is True
        ):
            interval_method = "normalized"
    if interval_method == "original":
        return interval_method, {}
    epsilon = 50_000
    by_mark = {}
    for day in (10, 15, 20, 25):
        mask = validation.mark_day.to_numpy() == day
        val_point = point[mask]
        residuals = validation.loc[mask, "total"].to_numpy(dtype=float) - val_point
        scale = LinearRegression().fit(val_point.reshape(-1, 1), np.abs(residuals))
        predicted_scale = np.maximum(scale.predict(val_point.reshape(-1, 1)), epsilon)
        scores = np.abs(residuals) / predicted_scale
        by_mark[str(day)] = {
            "scale_intercept_vnd": float(scale.intercept_),
            "scale_slope": float(scale.coef_[0]),
            "epsilon_vnd": epsilon,
            "quantiles": {
                str(int(level * 100)): conformal_quantile(scores, level) for level in (0.80, 0.90)
            },
        }
    return interval_method, by_mark


def select() -> dict[str, object]:
    """Refuse a partial grid; otherwise select, refit, and persist artifacts."""
    aggregate = json.loads(ROBUSTNESS.read_text(encoding="utf-8")) if ROBUSTNESS.is_file() else None
    if (
        aggregate is None
        or aggregate.get("grid") != "full"
        or aggregate.get("status") != "COMPLETE"
        or aggregate.get("completed_cells") != 240
        or aggregate.get("schema_version") != "2"
    ):
        pending = {
            "schema_version": "1",
            "status": "WAITING_FULL_E4",
            "config": {"requires_grid": "20 seeds × 3 sigmas × S0–S3"},
            "seed": SimConfig().seed,
            "library_versions": library_versions(),
            "git_sha": git_sha(),
            "disclaimer": "Chỉ áp dụng cho các kịch bản đã tạo; chưa chọn mô hình từ lưới chưa đầy đủ.",
            "completed_cells": aggregate.get("completed_cells", 0) if aggregate else 0,
            "recommended_alert_policy": "theta",
            "alert_policy_reason": "DECISION_006_DEFAULT_WHILE_FULL_E4_PENDING",
        }
        _write_json(RESULT, pending)
        return pending
    cells = [
        json.loads((ROOT / relative).read_text(encoding="utf-8")) for relative in aggregate["cells"]
    ]
    choice = choose_model(cells)
    alert_policy = choose_alert_policy(aggregate, choice["selected"])
    cfg = SimConfig()
    frame = generate_scenario(cfg, "S0").frame
    train, validation, _ = temporal_split(build_mark_table(frame, cfg.marks))
    residuals, validation_point = _validation_residuals(
        train, validation, choice["selected"], cfg.seed
    )
    val_forecasts = validation.assign(point=validation_point)
    forecast_array, limits, cross = alert_arrays(val_forecasts, "point")
    theta = tune_theta(forecast_array, limits, cross, 3, cfg.marks)
    probability = np.empty(len(validation), dtype=float)
    for day in cfg.marks:
        mask = validation.mark_day.to_numpy() == day
        probability[mask] = np.mean(
            validation_point[mask, None] + residuals[day][None, :]
            > validation.loc[mask, "limit"].to_numpy()[:, None],
            axis=1,
        )
    probabilities = validation.assign(probability=probability)
    prob_array, _, prob_cross = alert_arrays(probabilities, "probability")
    grid = np.round(np.arange(0, 1.001, 0.01), 2)
    p_star = float(
        grid[
            np.argmin(
                [
                    evaluate_alerts(
                        prob_array, np.ones(len(prob_cross)), prob_cross, value, 3, cfg.marks
                    )["cost"]
                    for value in grid
                ]
            )
        ]
    )
    combined = pd.concat((train, validation), ignore_index=True)
    model = make_models(cfg.seed)[choice["selected"]]
    model.fit(combined[list(FEATURES)], combined.total / combined["limit"])
    ACTIVE_MODEL.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, ACTIVE_MODEL)
    quantiles = {
        str(day): {
            str(int(level * 100)): conformal_quantile(residuals[day], level)
            for level in (0.80, 0.90)
        }
        for day in cfg.marks
    }
    interval_method, normalized_intervals = _interval_calibration(
        validation, validation_point, choice["selected"]
    )
    metadata = {
        "schema_version": "1",
        "method": choice["selected"],
        "features": list(FEATURES),
        "marks": list(cfg.marks),
        "seed": cfg.seed,
        "config": cfg.to_dict(),
        "library_versions": library_versions(),
        "git_sha": git_sha(),
        "trained_at_utc": datetime.now(timezone.utc).isoformat(),
        "theta3_recommended": theta,
        "p_star3_recommended": p_star,
        "recommended_alert_policy": alert_policy["recommended"],
        "alert_policy_decision": alert_policy,
        "quantiles_vnd": quantiles,
        "interval_method": interval_method,
        "normalized_intervals": normalized_intervals,
        "residuals_vnd": {str(day): residuals[day].tolist() for day in cfg.marks},
        "calibration_note": "Residuals from train-only model on validation; final model refit on train+validation, so formal split-conformal coverage is not guaranteed after refit.",
        "disclaimer": "Chỉ áp dụng cho các kịch bản đã tạo.",
    }
    _write_json(ACTIVE_META, metadata)
    payload = {
        "schema_version": "1",
        "status": "SELECTED",
        "config": {
            "selection": "lowest mean k=3 cost across full S0–S3 grid; simpler within paired one standard error",
            "simulation": cfg.to_dict(),
        },
        "seed": cfg.seed,
        "library_versions": library_versions(),
        "git_sha": git_sha(),
        "disclaimer": "Chỉ áp dụng cho các kịch bản đã tạo.",
        "choice": choice,
        "alert_policy": alert_policy,
        "active_model": str(ACTIVE_MODEL.relative_to(ROOT)).replace("\\", "/"),
        "active_metadata": str(ACTIVE_META.relative_to(ROOT)).replace("\\", "/"),
        "interval_method": interval_method,
    }
    _write_json(RESULT, payload)
    return payload


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    result = select()
    print(f"E5: {result['status']}; {RESULT}")
    raise SystemExit(0 if result["status"] == "SELECTED" else 2)
