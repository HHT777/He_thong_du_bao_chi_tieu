"""Reproduce the notebook's fixed simulation and record provenance."""

import argparse
import json
import math
import subprocess
import sys
from importlib.metadata import version
from pathlib import Path

from ngansach.config import SimConfig
from ngansach.evaluation.metrics import bootstrap_diff_by_household, mae, wape
from ngansach.experiment import METHODS, evaluate_rq2, run_experiment


ROOT = Path(__file__).resolve().parents[2]
GOLDEN = ROOT / "tests" / "golden" / "legacy_expected.json"
RESULT = ROOT / "artifacts" / "results" / "reproduction.json"


def compare(expected: object, actual: object, tolerance: float = 0) -> dict[str, object]:
    """Compare a reproduced value with its immutable source expectation."""
    delta = float(actual) - float(expected) if isinstance(actual, (int, float)) else None
    passed = abs(delta) <= tolerance + 1e-12 if delta is not None else actual == expected
    return {
        "expected": expected,
        "actual": actual,
        "delta": delta,
        "tolerance": tolerance,
        "pass": passed,
    }


def safe_number(value: float | int | None) -> float | int | None:
    """Convert nonfinite statistics to JSON null."""
    if value is None:
        return None
    if isinstance(value, float) and not math.isfinite(value):
        return None
    return value


def library_versions() -> dict[str, str]:
    """Record the installed versions that produced the result."""
    return {name: version(name) for name in ("numpy", "pandas", "scikit-learn", "xgboost")}


def git_sha() -> str:
    """Read the exact source revision when available."""
    result = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True, capture_output=True, check=False
    )
    return result.stdout.strip() if result.returncode == 0 else "unavailable"


def reproduce(quick: bool = False) -> dict[str, object]:
    """Run the P1 experiment without changing the simulation or model choices."""
    golden = json.loads(GOLDEN.read_text(encoding="utf-8"))
    cfg = SimConfig()
    frame, train, validation, test = run_experiment(cfg)
    actual_wape = {
        method: [
            wape(test[test.mark_day == day][method], test[test.mark_day == day].total)
            for day in cfg.marks
        ]
        for method in METHODS
    }
    actual_mae = {
        method: [
            mae(test[test.mark_day == day][method], test[test.mark_day == day].total)
            for day in cfg.marks
        ]
        for method in METHODS
    }
    alerts = {str(k): evaluate_rq2(validation, test, k, cfg.marks) for k in (2, 3, 5)}
    comparisons = {
        "shape_rows": compare(golden["shape"][0], len(frame)),
        "shape_columns": compare(golden["shape"][1], len(frame.columns)),
        "over_rate_rounded": compare(
            golden["over_rate_rounded"], round(float(frame.over_limit.mean()), 3)
        ),
        "test_over_periods": compare(
            golden["test_over_periods"], int((test[test.mark_day == 10].cross_day > 0).sum())
        ),
    }
    for name, partition in (("train", train), ("validation", validation), ("test", test)):
        comparisons[f"split_{name}"] = compare(
            golden["split_periods"][name], len(partition) // len(cfg.marks)
        )
    for method in METHODS:
        tolerance = (
            golden["tolerance"]["rf_xgb_wape"]
            if method in ("rf", "xgb")
            else golden["tolerance"]["lr_wape"]
        )
        for index, day in enumerate(cfg.marks):
            comparisons[f"wape_{method}_{day}"] = compare(
                golden["wape_percent"][method][index] / 100,
                actual_wape[method][index],
                tolerance,
            )
    for method, expected_costs in golden["cost"].items():
        tolerance = golden["tolerance"]["rf_xgb_cost"] if method in ("rf", "xgb") else 0.0005
        for index, k in enumerate((2, 3, 5)):
            comparisons[f"cost_{method}_{k}"] = compare(
                expected_costs[index], alerts[str(k)][method]["cost"], tolerance
            )
    for method, expected in golden["k3"].items():
        for field, expected_value in expected.items():
            comparisons[f"k3_{method}_{field}"] = compare(
                expected_value, alerts["3"][method][field]
            )
    sensitivity = None
    if not quick:
        observations = []
        for seed in range(100, 105):
            sensitivity_cfg = SimConfig(seed=seed)
            _, _, val_seed, test_seed = run_experiment(sensitivity_cfg)
            day20 = test_seed[test_seed.mark_day == 20]
            cost3 = evaluate_rq2(val_seed, test_seed, 3, sensitivity_cfg.marks)
            observations.append(
                {
                    "seed": seed,
                    "wape20": {m: wape(day20[m], day20.total) for m in ("lr", "rf", "xgb")},
                    "cost3": {m: cost3[m]["cost"] for m in ("lr", "rf", "xgb")},
                }
            )
        sensitivity = {
            "observations": observations,
            "mean": {
                metric: {
                    method: sum(row[metric][method] for row in observations) / len(observations)
                    for method in ("lr", "rf", "xgb")
                }
                for metric in ("wape20", "cost3")
            },
        }
        for metric, expected_methods in golden["sensitivity_sigma_012_mean"].items():
            for method, expected_value in expected_methods.items():
                tolerance = (
                    golden["tolerance"]["rf_xgb_wape"]
                    if metric == "wape20" and method in ("rf", "xgb")
                    else golden["tolerance"]["rf_xgb_cost"]
                    if metric == "cost3" and method in ("rf", "xgb")
                    else 0.0005
                )
                comparisons[f"sensitivity_{metric}_{method}"] = compare(
                    expected_value, sensitivity["mean"][metric][method], tolerance
                )
    bootstrap = {
        method: {
            str(day): interval
            for day, interval in bootstrap_diff_by_household(test, method, marks=cfg.marks).items()
        }
        for method in ("rf", "xgb")
    }
    result = {
        "status": "PASS" if all(item["pass"] for item in comparisons.values()) else "FAIL",
        "scope": "quick" if quick else "full",
        "note": "Chỉ áp dụng cho các kịch bản đã tạo.",
        "config": cfg.to_dict(),
        "config_hash": cfg.config_hash(),
        "git_sha": git_sha(),
        "python_version": sys.version.split()[0],
        "library_versions": library_versions(),
        "data": {"shape": list(frame.shape), "over_rate": float(frame.over_limit.mean())},
        "wape": actual_wape,
        "mae_vnd": actual_mae,
        "alerts": {
            k: {
                method: {field: safe_number(value) for field, value in row.items()}
                for method, row in methods.items()
            }
            for k, methods in alerts.items()
        },
        "bootstrap_diff_vs_lr": bootstrap,
        "sensitivity": sensitivity,
        "comparisons": comparisons,
    }
    RESULT.parent.mkdir(parents=True, exist_ok=True)
    RESULT.write_text(
        json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    return result


def main() -> int:
    """Run the reproduce subcommand and print every differing golden value."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Tái lập thực nghiệm ngân sách mô phỏng")
    subcommands = parser.add_subparsers(dest="command", required=True)
    reproduce_command = subcommands.add_parser("reproduce")
    reproduce_command.add_argument("--quick", action="store_true")
    arguments = parser.parse_args()
    if arguments.command == "reproduce":
        result = reproduce(quick=arguments.quick)
        print("Mục | Gốc | Tái lập | Chênh lệch | Dung sai | Đạt")
        for name, item in result["comparisons"].items():
            if not item["pass"] or name.startswith("k3_"):
                print(
                    f"{name} | {item['expected']} | {item['actual']} | {item['delta']} | {item['tolerance']} | {item['pass']}"
                )
        print(f"{result['status']}: {RESULT}")
        return 0 if result["status"] == "PASS" else 1
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
