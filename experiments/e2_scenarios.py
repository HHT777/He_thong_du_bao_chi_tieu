"""E2: evaluate fixed models under four explicitly synthetic scenarios."""

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from ngansach.cli import git_sha, library_versions  # noqa: E402
from ngansach.config import SimConfig  # noqa: E402
from ngansach.evaluation.metrics import mae, wape  # noqa: E402
from ngansach.evaluation.paired import paired_cost, paired_wape  # noqa: E402
from ngansach.experiment import evaluate_rq2, train_and_predict  # noqa: E402
from ngansach.sim.scenarios import ASSUMPTIONS, SCENARIOS, generate_scenario  # noqa: E402


ROOT = Path(__file__).resolve().parents[1]
RESULT = ROOT / "artifacts/results/e2_scenarios.json"
FIGURE = ROOT / "artifacts/figures/e2_scenarios.png"
METHODS = ("lr", "rf", "xgb")


def run() -> dict[str, object]:
    """Score S0–S3 and bootstrap paired tree-minus-LR differences by household."""
    cfg = SimConfig()
    reference = json.loads(
        (ROOT / "artifacts/results/reproduction.json").read_text(encoding="utf-8")
    )["env_baseline"]
    results = {}
    for scenario in SCENARIOS:
        data = generate_scenario(cfg, scenario)
        _, validation, test, _ = train_and_predict(data.frame, cfg)
        alerts = evaluate_rq2(validation, test, 3)
        results[scenario] = {
            "assumptions": ASSUMPTIONS[scenario],
            "over_rate_test": float((test[test.mark_day == 10].cross_day > 0).mean()),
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
            "counts3": {
                method: {
                    "false_alarms": alerts[method]["false_alarms"],
                    "misses": alerts[method]["misses"],
                }
                for method in METHODS
            },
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
        if scenario == "S0":
            assert np.array_equal(data.daily, generate_scenario(cfg, "S0").daily)
            assert all(
                abs(results["S0"]["wape"][method][str(day)] - reference["wape"][method][index])
                <= 1e-6
                for method in METHODS
                for index, day in enumerate(cfg.marks)
            )
            assert all(
                results["S0"]["counts3"][method]
                == {
                    "false_alarms": reference["k3"][method]["false_alarms"],
                    "misses": reference["k3"][method]["misses"],
                }
                for method in METHODS
            )
    payload = {
        "schema_version": "1",
        "config": {
            "simulation": cfg.to_dict(),
            "scenario_assumptions": ASSUMPTIONS,
            "bootstrap_iterations": 1000,
        },
        "seed": cfg.seed,
        "library_versions": library_versions(),
        "git_sha": git_sha(),
        "disclaimer": "S1–S3 là giả định bổ sung do đề tài đặt ra; chỉ áp dụng cho các kịch bản đã tạo.",
        "results": results,
    }
    RESULT.parent.mkdir(parents=True, exist_ok=True)
    RESULT.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    FIGURE.parent.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    x = np.arange(len(SCENARIOS))
    for offset, method in enumerate(METHODS):
        axes[0].bar(
            x + (offset - 1) * 0.25,
            [results[scenario]["wape"][method]["20"] * 100 for scenario in SCENARIOS],
            width=0.25,
            label=method.upper(),
        )
        axes[1].bar(
            x + (offset - 1) * 0.25,
            [results[scenario]["cost3"][method] for scenario in SCENARIOS],
            width=0.25,
            label=method.upper(),
        )
    for axis, label in zip(axes, ("WAPE ngày 20 (%)", "Chi phí cảnh báo k=3")):
        axis.set_xticks(x, SCENARIOS)
        axis.set_ylabel(label)
        axis.grid(axis="y", alpha=0.2)
    axes[0].legend()
    fig.suptitle(f"E2: kịch bản mô phỏng, seed {cfg.seed} — giả định do đề tài đặt ra")
    fig.tight_layout()
    fig.savefig(FIGURE, dpi=140)
    plt.close(fig)
    return payload


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    result = run()
    print(f"E2: {RESULT}; scenarios={list(result['results'])}")
