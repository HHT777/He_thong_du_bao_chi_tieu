"""E1: compare current, limit-free, and reduced-history features."""

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402

from ngansach.cli import git_sha, library_versions  # noqa: E402
from ngansach.config import SimConfig  # noqa: E402
from ngansach.evaluation.metrics import mae, wape  # noqa: E402
from ngansach.evaluation.paired import paired_cost, paired_wape  # noqa: E402
from ngansach.experiment import evaluate_rq2, train_and_predict  # noqa: E402
from ngansach.features import FEATURES  # noqa: E402
from ngansach.sim.scenarios import generate_scenario  # noqa: E402


ROOT = Path(__file__).resolve().parents[1]
RESULT = ROOT / "artifacts/results/e1_ablation.json"
FIGURE = ROOT / "artifacts/figures/e1_wape.png"
METHODS = ("lr", "rf", "xgb")
CONFIGS = {
    "A0": {"normalize_by": "limit", "features": FEATURES},
    "A1": {"normalize_by": "avg3", "features": FEATURES},
    "A2": {
        "normalize_by": "avg3",
        "features": (
            "mark_day",
            "linear_normalized",
            "last_five_normalized",
            "cumulative_normalized",
        ),
    },
}


def run() -> dict[str, object]:
    """Fit each fixed ablation and bootstrap paired differences by household."""
    cfg = SimConfig()
    data = generate_scenario(cfg, "S0").frame
    partitions = {}
    results = {}
    for name, setting in CONFIGS.items():
        _, validation, test, _ = train_and_predict(
            data, cfg, normalize_by=setting["normalize_by"], feature_columns=setting["features"]
        )
        alerts = evaluate_rq2(validation, test, 3)
        partitions[name] = test
        results[name] = {
            "config": {
                "normalize_by": setting["normalize_by"],
                "features": list(setting["features"]),
            },
            "wape": {
                method: {
                    str(day): wape(
                        test[test.mark_day == day][method], test[test.mark_day == day].total
                    )
                    for day in cfg.marks
                }
                for method in METHODS
            },
            "mae_vnd": {
                method: {
                    str(day): mae(
                        test[test.mark_day == day][method], test[test.mark_day == day].total
                    )
                    for day in cfg.marks
                }
                for method in METHODS
            },
            "cost3": {method: alerts[method]["cost"] for method in METHODS},
            "theta3": {method: alerts[method]["theta"] for method in METHODS},
            "paired_vs_lr": {
                method: {
                    "wape": {
                        str(day): paired_wape(test, method, "lr", day, cfg.seed + day)
                        for day in cfg.marks
                    },
                    "cost3": paired_cost(
                        test,
                        method,
                        "lr",
                        alerts[method]["theta"],
                        alerts["lr"]["theta"],
                        3,
                        cfg.marks,
                        cfg.seed + 1000,
                    ),
                }
                for method in ("rf", "xgb")
            },
        }
    reference = json.loads(
        (ROOT / "artifacts/results/reproduction.json").read_text(encoding="utf-8")
    )["env_baseline"]
    s0_check = {
        "wape_within_1e_6": all(
            abs(results["A0"]["wape"][method][str(day)] - reference["wape"][method][index]) <= 1e-6
            for method in METHODS
            for index, day in enumerate(cfg.marks)
        ),
        "cost3_exact": all(
            results["A0"]["cost3"][method] == reference["cost"][method][1] for method in METHODS
        ),
    }
    if not all(s0_check.values()):
        raise AssertionError("A0 no longer matches the pinned environment baseline")
    for name in ("A1", "A2"):
        test = partitions[name].copy()
        baseline = partitions["A0"]
        comparison = {}
        for method in METHODS:
            base_name = f"{method}_A0"
            test[base_name] = baseline[method].to_numpy()
            comparison[method] = {
                "wape": {
                    str(day): paired_wape(test, method, base_name, day, cfg.seed + day)
                    for day in cfg.marks
                },
                "cost3": paired_cost(
                    test,
                    method,
                    base_name,
                    results[name]["theta3"][method],
                    results["A0"]["theta3"][method],
                    3,
                    cfg.marks,
                    cfg.seed + 1000,
                ),
            }
        results[name]["paired_vs_A0"] = comparison
    payload = {
        "schema_version": "1",
        "config": {
            "simulation": cfg.to_dict(),
            "ablations": {
                name: {"normalize_by": value["normalize_by"], "features": list(value["features"])}
                for name, value in CONFIGS.items()
            },
            "bootstrap_iterations": 1000,
        },
        "seed": cfg.seed,
        "library_versions": library_versions(),
        "git_sha": git_sha(),
        "disclaimer": "Giả định bổ sung do đề tài đặt ra; chỉ áp dụng cho các kịch bản đã tạo. A2 vẫn dùng avg3 làm mẫu số dù bỏ đặc trưng lịch sử tường minh.",
        "s0_env_baseline_check": s0_check,
        "results": results,
    }
    RESULT.parent.mkdir(parents=True, exist_ok=True)
    RESULT.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    FIGURE.parent.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(1, 3, figsize=(12, 4), sharey=True)
    for axis, (name, item) in zip(axes, results.items()):
        for method in METHODS:
            axis.plot(
                cfg.marks,
                [item["wape"][method][str(day)] * 100 for day in cfg.marks],
                marker="o",
                label=method.upper(),
            )
        axis.set(title=name, xlabel="Ngày dự báo", ylabel="WAPE (%)")
        axis.grid(alpha=0.2)
    axes[0].legend()
    fig.suptitle(
        f"E1: đối chứng hạn mức, S0, seed {cfg.seed} — chỉ áp dụng cho các kịch bản đã tạo"
    )
    fig.tight_layout()
    fig.savefig(FIGURE, dpi=140)
    plt.close(fig)
    return payload


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    result = run()
    print(f"E1: {RESULT}; A0 baseline={result['s0_env_baseline_check']}")
