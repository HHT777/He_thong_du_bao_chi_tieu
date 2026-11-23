"""E3: calibrated exceedance probabilities, conformal intervals, and alert policies."""

import json
import os
import sys
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("LOKY_MAX_CPU_COUNT", "1")

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from ngansach.cli import git_sha, library_versions  # noqa: E402
from ngansach.config import SimConfig  # noqa: E402
from ngansach.evaluation.alerts import evaluate_alerts  # noqa: E402
from ngansach.experiment import alert_arrays, evaluate_rq2, run_experiment  # noqa: E402
from ngansach.models.probabilistic import fit_probabilistic, probability_metrics  # noqa: E402


ROOT = Path(__file__).resolve().parents[1]
RESULT = ROOT / "artifacts/results/e3_probabilistic.json"
RELIABILITY_FIGURE = ROOT / "artifacts/figures/e3_reliability.png"
COVERAGE_FIGURE = ROOT / "artifacts/figures/e3_coverage.png"
DECILE_FIGURE = ROOT / "artifacts/figures/e3_day25_deciles.png"
BOOTSTRAP_ITERATIONS = 300


def _household_draws(households: np.ndarray, seed: int) -> list[np.ndarray]:
    unique = np.unique(households)
    groups = [np.flatnonzero(households == household) for household in unique]
    rng = np.random.default_rng(seed)
    return [
        np.concatenate([groups[index] for index in rng.integers(0, len(groups), len(groups))])
        for _ in range(BOOTSTRAP_ITERATIONS)
    ]


def _bootstrap_probability(
    labels: np.ndarray, probabilities: np.ndarray, households: np.ndarray, seed: int
) -> dict[str, list[float]]:
    samples = {key: [] for key in ("brier", "log_loss", "roc_auc", "ece10")}
    for indices in _household_draws(households, seed):
        score = probability_metrics(labels[indices], probabilities[indices])
        for key in samples:
            if score[key] is not None:
                samples[key].append(score[key])
    return {
        key: [float(value) for value in np.percentile(values, (2.5, 97.5))] if values else []
        for key, values in samples.items()
    }


def _coverage(covered: np.ndarray, households: np.ndarray, seed: int) -> dict[str, object]:
    draws = [float(covered[indices].mean()) for indices in _household_draws(households, seed)]
    return {
        "empirical": float(covered.mean()),
        "ci95": [float(value) for value in np.percentile(draws, (2.5, 97.5))],
    }


def _policy(
    val_prob: np.ndarray, test_prob: np.ndarray, validation, test, k: int, threshold: float
) -> dict[str, object]:
    val_copy = validation.assign(probability=val_prob)
    test_copy = test.assign(probability=test_prob)
    val_array, _, val_cross = alert_arrays(val_copy, "probability")
    test_array, _, test_cross = alert_arrays(test_copy, "probability")
    ones_val = np.ones(len(val_cross))
    ones_test = np.ones(len(test_cross))
    if np.isnan(threshold):
        grid = np.round(np.arange(0, 1.001, 0.01), 2)
        threshold = float(
            grid[
                np.argmin(
                    [
                        evaluate_alerts(val_array, ones_val, val_cross, value, k)["cost"]
                        for value in grid
                    ]
                )
            ]
        )
    score = evaluate_alerts(test_array, ones_test, test_cross, threshold, k)
    return {
        "threshold": threshold,
        **{key: value for key, value in score.items() if key != "lead_days"},
        "lead_days": None if np.isnan(score["lead_days"]) else score["lead_days"],
    }


def run() -> dict[str, object]:
    """Calibrate only on validation, score test, and bootstrap household intervals."""
    cfg = SimConfig()
    _, train, validation, test = run_experiment(cfg)
    fitted = fit_probabilistic(train, validation, test, cfg.marks, cfg.seed)
    per_mark = {}
    coverage = {}
    for day in cfg.marks:
        mask = test.mark_day.to_numpy() == day
        rows = test.loc[mask]
        labels = (rows.total > rows["limit"]).astype(int).to_numpy()
        households = rows.household_id.to_numpy()
        per_mark[str(day)] = {}
        for method, probabilities in fitted.test_probabilities.items():
            score = probability_metrics(labels, probabilities[mask])
            score["ci95"] = _bootstrap_probability(
                labels, probabilities[mask], households, cfg.seed + day
            )
            per_mark[str(day)][method] = score
        coverage[str(day)] = {}
        for nominal in ("80", "90"):
            bounds = fitted.intervals[nominal][day]
            covered = (rows.total.to_numpy() >= bounds[:, 0]) & (
                rows.total.to_numpy() <= bounds[:, 1]
            )
            coverage[str(day)][nominal] = {
                "nominal": int(nominal) / 100,
                **_coverage(covered, households, cfg.seed + day),
            }
    policies = {}
    for k in (2, 3, 5):
        old = evaluate_rq2(validation, test, k)
        policies[str(k)] = {"point_theta_lr": old["lr"]}
        for method in fitted.test_probabilities:
            val_prob = fitted.validation_probabilities[method]
            test_prob = fitted.test_probabilities[method]
            policies[str(k)][method] = {
                "bayes_approx": _policy(val_prob, test_prob, validation, test, k, 1 / (1 + k)),
                "validation_tuned": _policy(val_prob, test_prob, validation, test, k, float("nan")),
            }
    day25_diagnostic = coverage_by_forecast_decile(validation, test, fitted, 25, cfg.seed)
    payload = {
        "schema_version": "1",
        "config": {
            "simulation": cfg.to_dict(),
            "calibration_split": "validation only",
            "ece_bins": 10,
            "bootstrap_iterations": BOOTSTRAP_ITERATIONS,
            "probability_grid_step": 0.01,
        },
        "seed": cfg.seed,
        "library_versions": library_versions(),
        "git_sha": git_sha(),
        "disclaimer": "Dữ liệu mô phỏng; chỉ áp dụng cho các kịch bản đã tạo. Ngưỡng Bayes bỏ qua thời điểm cảnh báo nên chỉ là xấp xỉ.",
        "methods": {
            "conformal_lr": "LR + split conformal per mark; empirical residual CDF",
            "logistic": "Logistic regression + Platt on validation per mark",
            "histgb_cal": "HistGradientBoostingClassifier + isotonic on validation per mark",
        },
        "metrics_by_mark": per_mark,
        "interval_coverage": coverage,
        "day25_coverage_diagnostic": day25_diagnostic,
        "alert_policies": policies,
    }
    RESULT.parent.mkdir(parents=True, exist_ok=True)
    RESULT.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    figure_reliability(per_mark, cfg)
    figure_coverage(coverage, cfg)
    figure_decile_coverage(day25_diagnostic, cfg)
    return payload


def coverage_by_forecast_decile(validation, test, fitted, day: int, seed: int) -> dict[str, object]:
    """Report fixed-radius conformal coverage and residual spread by forecast decile."""
    val_rows = validation.loc[validation.mark_day == day]
    test_rows = test.loc[test.mark_day == day]
    point = test_rows.lr.to_numpy(dtype=float)
    edges = np.quantile(point, np.linspace(0, 1, 11))
    val_bin = np.digitize(val_rows.lr.to_numpy(dtype=float), edges[1:-1])
    test_bin = np.digitize(point, edges[1:-1])
    val_error = (val_rows.total - val_rows.lr).to_numpy(dtype=float)
    test_error = (test_rows.total - test_rows.lr).to_numpy(dtype=float)
    result = []
    for index in range(10):
        val_mask = val_bin == index
        test_mask = test_bin == index
        row = {
            "decile": index + 1,
            "forecast_min_vnd": float(edges[index]),
            "forecast_max_vnd": float(edges[index + 1]),
            "validation_n": int(val_mask.sum()),
            "test_n": int(test_mask.sum()),
            "validation_residual_sd_vnd": float(np.std(val_error[val_mask], ddof=1))
            if val_mask.sum() > 1
            else None,
            "test_residual_sd_vnd": float(np.std(test_error[test_mask], ddof=1))
            if test_mask.sum() > 1
            else None,
        }
        for nominal in ("80", "90"):
            bounds = fitted.intervals[nominal][day]
            covered = (test_rows.total.to_numpy() >= bounds[:, 0]) & (
                test_rows.total.to_numpy() <= bounds[:, 1]
            )
            row[f"coverage{nominal}"] = float(covered[test_mask].mean())
            row[f"coverage{nominal}_ci95"] = _coverage(
                covered[test_mask],
                test_rows.household_id.to_numpy()[test_mask],
                seed + day * 100 + index * 10 + int(nominal),
            )["ci95"]
        result.append(row)
    return {
        "mark_day": day,
        "calibration_n": len(val_rows),
        "test_n": len(test_rows),
        "quantile_edges_from": "test LR point forecasts; descriptive grouping only",
        "method_unchanged": True,
        "deciles": result,
    }


def figure_decile_coverage(diagnostic: dict[str, object], cfg: SimConfig) -> None:
    """Show observed 80/90 coverage by LR forecast decile at day 25."""
    DECILE_FIGURE.parent.mkdir(parents=True, exist_ok=True)
    fig, axis = plt.subplots(figsize=(9, 4))
    x = np.arange(1, 11)
    for nominal in ("80", "90"):
        axis.plot(
            x,
            [row[f"coverage{nominal}"] for row in diagnostic["deciles"]],
            marker="o",
            label=f"Độ phủ {nominal}%",
        )
        axis.axhline(int(nominal) / 100, linestyle="--", alpha=0.4)
    axis.set(xlabel="Thập phân vị dự báo LR", ylabel="Độ phủ thực nghiệm", ylim=(0, 1))
    axis.legend()
    fig.suptitle(f"E3: độ phủ ngày 25, S0, seed {cfg.seed} — chỉ áp dụng cho các kịch bản đã tạo")
    fig.tight_layout()
    fig.savefig(DECILE_FIGURE, dpi=140)
    plt.close(fig)


def figure_reliability(per_mark: dict[str, object], cfg: SimConfig) -> None:
    """Draw one Vietnamese reliability panel per checkpoint."""
    RELIABILITY_FIGURE.parent.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(2, 2, figsize=(9, 8))
    for axis, day in zip(axes.flat, cfg.marks):
        axis.plot([0, 1], [0, 1], "k--", alpha=0.5, label="Lý tưởng")
        for method, score in per_mark[str(day)].items():
            bins = [item for item in score["reliability"] if item["count"]]
            axis.plot(
                [item["mean_predicted"] for item in bins],
                [item["observed_rate"] for item in bins],
                marker="o",
                label=method,
            )
        axis.set(
            title=f"Ngày {day}",
            xlabel="Xác suất dự báo",
            ylabel="Tỷ lệ vượt thực tế",
            xlim=(0, 1),
            ylim=(0, 1),
        )
    axes[0, 0].legend(fontsize=7)
    fig.suptitle(f"E3: hiệu chuẩn, S0, seed {cfg.seed} — chỉ áp dụng cho các kịch bản đã tạo")
    fig.tight_layout()
    fig.savefig(RELIABILITY_FIGURE, dpi=140)
    plt.close(fig)


def figure_coverage(coverage: dict[str, object], cfg: SimConfig) -> None:
    """Draw empirical versus nominal 80% and 90% interval coverage."""
    fig, axis = plt.subplots(figsize=(8, 4))
    x = np.arange(len(cfg.marks))
    for offset, nominal in ((-0.2, "80"), (0.2, "90")):
        axis.bar(
            x + offset,
            [coverage[str(day)][nominal]["empirical"] for day in cfg.marks],
            width=0.35,
            label=f"Khoảng {nominal}%",
        )
        axis.axhline(int(nominal) / 100, linestyle="--", alpha=0.5)
    axis.set(
        xticks=x,
        xticklabels=[f"Ngày {day}" for day in cfg.marks],
        ylim=(0, 1),
        ylabel="Độ phủ thực nghiệm",
    )
    axis.legend()
    fig.suptitle(f"E3: độ phủ conformal, S0, seed {cfg.seed} — chỉ áp dụng cho các kịch bản đã tạo")
    fig.tight_layout()
    fig.savefig(COVERAGE_FIGURE, dpi=140)
    plt.close(fig)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    result = run()
    print(f"E3: {RESULT}; marks={list(result['metrics_by_mark'])}")
