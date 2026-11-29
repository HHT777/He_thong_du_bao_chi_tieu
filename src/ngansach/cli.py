"""Reproduce the notebook's fixed simulation and record provenance."""

import argparse
import hashlib
import json
import math
import subprocess
import sys
import tempfile
from importlib.metadata import version
from pathlib import Path
from typing import cast

import numpy as np

from ngansach.config import SimConfig
from ngansach.evaluation.metrics import bootstrap_diff_by_household, mae, wape
from ngansach.experiment import METHODS, evaluate_rq2, run_experiment
from ngansach.sim.generator import export_vietnamese_csv


ROOT = Path(__file__).resolve().parents[2]
GOLDEN = ROOT / "tests" / "golden" / "legacy_expected.json"
RESULT = ROOT / "artifacts" / "results" / "reproduction.json"
DIAGNOSIS = ROOT / "artifacts" / "results" / "p1_drift_diagnosis.json"


def compare(expected: object, actual: object, tolerance: float = 0) -> dict[str, object]:
    """Compare a reproduced value with its immutable source expectation."""
    delta = (
        float(actual) - float(cast(float, expected)) if isinstance(actual, (int, float)) else None
    )
    passed = abs(delta) <= tolerance + 1e-12 if delta is not None else actual == expected
    return {
        "expected": expected,
        "actual": actual,
        "delta": delta,
        "tolerance": tolerance,
        "pass": passed,
    }


def compare_published(expected: float, actual: float, decimals: int) -> dict[str, object]:
    """Match a source table exactly at its stated number of decimal places."""
    result = compare(expected, actual)
    published = float(np.round(actual, decimals))
    result.update(
        {
            "actual_published": published,
            "published_decimals": decimals,
            "pass": published == expected,
        }
    )
    return result


def diagnosis_proof() -> dict[str, object]:
    """Check that D1 proves port/notebook parity under the locked decision rule."""
    if not DIAGNOSIS.is_file():
        return {"pass": False, "reason": "D1 JSON unavailable"}
    report = json.loads(DIAGNOSIS.read_text(encoding="utf-8"))
    data_ok = all(item["exact"] for item in report["data_columns"].values())
    features_ok = all(item["exact"] for item in report["table_features"].values())
    features_ok &= all(
        item["exact"]
        for partition in report["feature_columns"].values()
        for item in partition.values()
    )
    splits_ok = all(
        item["same_ids"] and item["rows_port"] == item["rows_notebook"]
        for item in report["split_ids"].values()
    )
    ratios_ok = all(item["exact"] for item in report["typical_ratios"].values())
    predictions_ok = all(
        item["max_abs_delta"] <= 1e-9
        if method in ("lr", "rf")
        else item["max_relative_delta"] <= 1e-6
        if method == "xgb"
        else item["exact"]
        for partition in report["prediction_delta"].values()
        for method, item in partition.items()
    )
    scores_ok = all(
        item["theta"]["exact"]
        and item["cost"]["exact"]
        and item["false_alarms"][0] == item["false_alarms"][1]
        and item["misses"][0] == item["misses"][1]
        for item in report["score_delta"].values()
    )
    return {
        "pass": bool(
            data_ok and features_ok and splits_ok and ratios_ok and predictions_ok and scores_ok
        ),
        "data_exact": data_ok,
        "features_exact": features_ok,
        "splits_exact": splits_ok,
        "ratios_exact": ratios_ok,
        "predictions_within_rule": predictions_ok,
        "scores_exact": scores_ok,
        "path": str(DIAGNOSIS.relative_to(ROOT)).replace("\\", "/"),
        "sha256": hashlib.sha256(DIAGNOSIS.read_bytes()).hexdigest(),
        "library_versions": report["library_versions"],
        "n_jobs": report["used_n_jobs"],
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
    with tempfile.TemporaryDirectory(prefix="p1_csv_") as temporary:
        regenerated_csv = Path(temporary) / "simulated.csv"
        export_vietnamese_csv(frame, regenerated_csv)
        csv_exact = (
            regenerated_csv.read_bytes()
            == (ROOT / "legacy" / "du_lieu_mo_phong_tieng_viet.csv").read_bytes()
        )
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
        "csv_bytes": compare(True, csv_exact),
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
        for index, day in enumerate(cfg.marks):
            expected = golden["wape_percent"][method][index]
            actual = actual_wape[method][index]
            comparisons[f"wape_{method}_{day}"] = (
                compare(expected / 100, actual, golden["tolerance"]["rf_xgb_wape"])
                if method in ("rf", "xgb")
                else compare_published(expected, actual * 100, 1)
            )
    for method, expected_costs in golden["cost"].items():
        for index, k in enumerate((2, 3, 5)):
            comparisons[f"cost_{method}_{k}"] = (
                compare(
                    expected_costs[index],
                    alerts[str(k)][method]["cost"],
                    golden["tolerance"]["rf_xgb_cost"],
                )
                if method in ("rf", "xgb")
                else compare_published(
                    expected_costs[index], cast(float, alerts[str(k)][method]["cost"]), 3
                )
            )
    for method, expected in golden["k3"].items():
        for field, expected_value in expected.items():
            actual_count = safe_number(alerts["3"][method][field])
            if method in ("rf", "xgb"):
                tolerance = (
                    golden["tolerance"]["rf_xgb_theta"]
                    if field == "theta"
                    else golden["tolerance"]["rf_xgb_counts"]
                )
                comparison = compare(expected_value, actual_count, tolerance)
            elif (
                field in ("recall", "false_alarm_rate", "lead_days") and expected_value is not None
            ):
                comparison = compare_published(expected_value, cast(float, actual_count), 3)
            else:
                comparison = compare(expected_value, actual_count)
            comparisons[f"k3_{method}_{field}"] = comparison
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
                    method: sum(cast(dict[str, float], row[metric])[method] for row in observations)
                    / len(observations)
                    for method in ("lr", "rf", "xgb")
                }
                for metric in ("wape20", "cost3")
            },
        }
        for metric, expected_methods in golden["sensitivity_sigma_012_mean"].items():
            for method, expected_value in expected_methods.items():
                actual = cast(dict[str, dict[str, float]], sensitivity["mean"])[metric][method]
                comparisons[f"sensitivity_{metric}_{method}"] = (
                    compare(
                        expected_value,
                        actual,
                        golden["tolerance"]["rf_xgb_wape"]
                        if metric == "wape20"
                        else golden["tolerance"]["rf_xgb_cost"],
                    )
                    if method in ("rf", "xgb")
                    else compare_published(expected_value, actual, 3)
                )
    bootstrap = {
        method: {
            str(day): interval
            for day, interval in bootstrap_diff_by_household(test, method, marks=cfg.marks).items()
        }
        for method in ("rf", "xgb")
    }
    proof = diagnosis_proof()
    comparisons_pass = all(item["pass"] for item in comparisons.values())
    status = "PASS_WITH_ENV_DRIFT" if comparisons_pass and proof["pass"] else "FAIL"
    env_baseline = {
        "wape": actual_wape,
        "cost": {
            method: [alerts[str(k)][method]["cost"] for k in (2, 3, 5)]
            for method in (*METHODS, "never", "always")
        },
        "k3": {
            method: {
                field: alerts["3"][method][field] for field in ("theta", "false_alarms", "misses")
            }
            for method in (*METHODS, "never", "always")
        },
        "sensitivity": sensitivity,
    }
    result = {
        "status": status,
        "scope": "quick" if quick else "full",
        "note": "Chỉ áp dụng cho các kịch bản đã tạo.",
        "config": cfg.to_dict(),
        "config_hash": cfg.config_hash(),
        "git_sha": git_sha(),
        "python_version": sys.version.split()[0],
        "library_versions": library_versions(),
        "diagnosis_proof": proof,
        "legacy_reference": golden,
        "env_baseline": env_baseline,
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
        for name, item in cast(dict[str, dict[str, object]], result["comparisons"]).items():
            if not item["pass"] or name.startswith("k3_"):
                print(
                    f"{name} | {item['expected']} | {item['actual']} | {item['delta']} | {item['tolerance']} | {item['pass']}"
                )
        print(f"{result['status']}: {RESULT}")
        return 0 if result["status"] == "PASS_WITH_ENV_DRIFT" else 1
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
