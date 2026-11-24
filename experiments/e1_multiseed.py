"""Resumable 20-seed E1 ablation on S0 at sigma 0.12."""

import argparse
import hashlib
import json
import os
import statistics
import sys
import tempfile
import time
from dataclasses import replace
from pathlib import Path

import numpy as np

if __package__:
    from .e1_ablation import CONFIGS, METHODS
else:
    from e1_ablation import CONFIGS, METHODS
from ngansach.cli import git_sha, library_versions
from ngansach.config import SimConfig
from ngansach.evaluation.metrics import wape
from ngansach.evaluation.policy import (
    paired_household_components,
    paired_interval,
    period_losses,
    stratified_seed_interval,
)
from ngansach.experiment import alert_arrays, evaluate_rq2, train_and_predict
from ngansach.sim.scenarios import generate_scenario


ROOT = Path(__file__).resolve().parents[1]
CELLS = ROOT / "artifacts/results/e1_seeds"
RESULT = ROOT / "artifacts/results/e1_multiseed.json"
SCHEMA_VERSION = "1"
BOOTSTRAP_ITERATIONS = 1000


def _config(seed: int) -> dict[str, object]:
    cfg = replace(SimConfig(), seed=seed, sigma=0.12)
    return {
        "simulation": cfg.to_dict(),
        "scenario": "S0",
        "ablations": {
            name: {"normalize_by": setting["normalize_by"], "features": list(setting["features"])}
            for name, setting in CONFIGS.items()
        },
        "bootstrap_iterations": BOOTSTRAP_ITERATIONS,
        "n_jobs": 1,
    }


def _hash(config: dict[str, object]) -> str:
    return hashlib.sha256(
        json.dumps(config, sort_keys=True, ensure_ascii=False).encode("utf-8")
    ).hexdigest()


def _atomic(path: Path, payload: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", newline="\n", dir=path.parent, suffix=".tmp", delete=False
        ) as handle:
            temporary = Path(handle.name)
            json.dump(payload, handle, ensure_ascii=False, indent=2, allow_nan=False)
            handle.write("\n")
        os.replace(temporary, path)
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()


def _difference_components(table, baseline, method: str, day: int) -> dict[str, object]:
    rows = table.loc[table.mark_day == day].sort_values(["household_id", "month"])
    base_rows = baseline.loc[baseline.mark_day == day].sort_values(["household_id", "month"])
    assert np.array_equal(rows.household_id.to_numpy(), base_rows.household_id.to_numpy())
    numerator = np.abs(rows[method].to_numpy() - rows.total.to_numpy()) - np.abs(
        base_rows[method].to_numpy() - base_rows.total.to_numpy()
    )
    ids, inverse = np.unique(rows.household_id.to_numpy(), return_inverse=True)
    return {
        "household_ids": ids.astype(int).tolist(),
        "household_numerators": np.bincount(inverse, weights=numerator).tolist(),
        "household_denominators": np.bincount(inverse, weights=rows.total.to_numpy()).tolist(),
    }


def _cost_components(
    table, baseline, method: str, theta: float, base_theta: float
) -> dict[str, object]:
    marks = (10, 15, 20, 25)
    forecast, limits, cross = alert_arrays(table, method)
    base_forecast, base_limits, base_cross = alert_arrays(baseline, method)
    assert np.array_equal(cross, base_cross) and np.array_equal(limits, base_limits)
    current_loss = period_losses(forecast, limits, cross, theta, 3, marks)
    base_loss = period_losses(base_forecast, base_limits, base_cross, base_theta, 3, marks)
    periods = table.sort_values(["household_id", "month", "mark_day"]).iloc[:: len(marks)]
    ids, numerator, denominator = paired_household_components(
        periods.household_id.to_numpy(), current_loss, base_loss
    )
    return {
        "household_ids": ids.astype(int).tolist(),
        "household_numerators": numerator.astype(int).tolist(),
        "household_denominators": denominator.astype(int).tolist(),
    }


def _mae_from_checkpoint(cell: dict[str, object], name: str, method: str, day: int) -> float:
    """Recover MAE exactly from WAPE and the stored test target denominator."""
    reference = cell["paired_vs_A0"]["A1"]["lr"]["wape"][str(day)]
    actual_total = sum(reference["household_denominators"])
    test_rows = len(reference["household_ids"]) * 4  # temporal_split test months 20–23
    return float(cell["results"][name]["wape"][method][str(day)] * actual_total / test_rows)


def _mae_components(cell: dict[str, object], name: str, method: str, day: int) -> dict[str, object]:
    """Convert paired absolute-error sums to paired MAE with four periods per household."""
    source = cell["paired_vs_A0"][name][method]["wape"][str(day)]
    return {
        "household_numerators": source["household_numerators"],
        "household_denominators": [4] * len(source["household_ids"]),
    }


def run_seed(seed: int, *, force: bool = False) -> tuple[dict[str, object], bool]:
    """Run one fixed E1 seed or reuse its matching JSON checkpoint."""
    if seed not in range(200, 220):
        raise ValueError("E1 seed must be 200–219")
    config = _config(seed)
    fingerprint = _hash(config)
    path = CELLS / f"seed{seed}.json"
    if path.is_file() and not force:
        saved = json.loads(path.read_text(encoding="utf-8"))
        if (
            saved.get("status") == "COMPLETE"
            and saved.get("schema_version") == SCHEMA_VERSION
            and saved.get("config_hash") == fingerprint
        ):
            return saved, True
    start = time.perf_counter()
    cfg = replace(SimConfig(), seed=seed, sigma=0.12)
    frame = generate_scenario(cfg, "S0").frame
    results = {}
    tests = {}
    for name, setting in CONFIGS.items():
        _, validation, test, _ = train_and_predict(
            frame, cfg, normalize_by=setting["normalize_by"], feature_columns=setting["features"]
        )
        alerts = evaluate_rq2(validation, test, 3)
        tests[name] = test
        results[name] = {
            "wape": {
                method: {
                    str(day): wape(
                        test.loc[test.mark_day == day, method],
                        test.loc[test.mark_day == day, "total"],
                    )
                    for day in cfg.marks
                }
                for method in METHODS
            },
            "cost3": {method: alerts[method]["cost"] for method in METHODS},
            "theta3": {method: alerts[method]["theta"] for method in METHODS},
        }
    comparisons = {}
    for name in ("A1", "A2"):
        comparisons[name] = {}
        for method in METHODS:
            by_day = {}
            for day in cfg.marks:
                components = _difference_components(tests[name], tests["A0"], method, day)
                numerator = np.asarray(components["household_numerators"])
                denominator = np.asarray(components["household_denominators"])
                by_day[str(day)] = {
                    **components,
                    "difference": float(numerator.sum() / denominator.sum()),
                    "ci95": paired_interval(
                        numerator, denominator, seed + day, BOOTSTRAP_ITERATIONS
                    ),
                }
            components = _cost_components(
                tests[name],
                tests["A0"],
                method,
                results[name]["theta3"][method],
                results["A0"]["theta3"][method],
            )
            numerator = np.asarray(components["household_numerators"])
            denominator = np.asarray(components["household_denominators"])
            cost3 = {
                **components,
                "difference": float(numerator.sum() / denominator.sum()),
                "ci95": paired_interval(numerator, denominator, seed + 1000, BOOTSTRAP_ITERATIONS),
            }
            comparisons[name][method] = {"wape": by_day, "cost3": cost3}
    payload = {
        "schema_version": SCHEMA_VERSION,
        "status": "COMPLETE",
        "config": config,
        "config_hash": fingerprint,
        "seed": seed,
        "library_versions": library_versions(),
        "git_sha": git_sha(),
        "disclaimer": "Dữ liệu mô phỏng; chỉ áp dụng cho các kịch bản đã tạo. A2 vẫn dùng avg3 làm mẫu số.",
        "seconds": time.perf_counter() - start,
        "results": results,
        "paired_vs_A0": comparisons,
    }
    _atomic(path, payload)
    return payload, False


def aggregate(quick: bool) -> dict[str, object]:
    """Summarize complete requested E1 seed checkpoints; identify missing seeds."""
    seeds = list(range(200, 203)) if quick else list(range(200, 220))
    cells = []
    missing = []
    for seed in seeds:
        path = CELLS / f"seed{seed}.json"
        if not path.is_file():
            missing.append(seed)
            continue
        cell = json.loads(path.read_text(encoding="utf-8"))
        if (
            cell.get("status") != "COMPLETE"
            or cell.get("schema_version") != SCHEMA_VERSION
            or cell.get("config_hash") != _hash(_config(seed))
        ):
            missing.append(seed)
            continue
        cells.append(cell)
    summary = {}
    if not missing:
        for name in CONFIGS:
            summary[name] = {
                "wape": {
                    method: {
                        str(day): {
                            "mean": float(
                                statistics.fmean(
                                    cell["results"][name]["wape"][method][str(day)]
                                    for cell in cells
                                )
                            ),
                            "std": float(
                                statistics.stdev(
                                    cell["results"][name]["wape"][method][str(day)]
                                    for cell in cells
                                )
                            ),
                        }
                        for day in (10, 15, 20, 25)
                    }
                    for method in METHODS
                },
                "mae_vnd": {
                    method: {
                        str(day): {
                            "mean": float(
                                statistics.fmean(
                                    _mae_from_checkpoint(cell, name, method, day) for cell in cells
                                )
                            ),
                            "std": float(
                                statistics.stdev(
                                    _mae_from_checkpoint(cell, name, method, day) for cell in cells
                                )
                            ),
                        }
                        for day in (10, 15, 20, 25)
                    }
                    for method in METHODS
                },
                "cost3": {
                    method: {
                        "mean": float(
                            statistics.fmean(
                                cell["results"][name]["cost3"][method] for cell in cells
                            )
                        ),
                        "std": float(
                            statistics.stdev(
                                cell["results"][name]["cost3"][method] for cell in cells
                            )
                        ),
                    }
                    for method in METHODS
                },
            }
            if name != "A0":
                summary[name]["paired_vs_A0"] = {
                    method: {
                        "wape": {
                            str(day): {
                                **stratified_seed_interval(
                                    [
                                        cell["paired_vs_A0"][name][method]["wape"][str(day)]
                                        for cell in cells
                                    ],
                                    800000
                                    + (1 if name == "A1" else 2) * 10000
                                    + METHODS.index(method) * 100
                                    + day,
                                ),
                                "point_wins": sum(
                                    cell["paired_vs_A0"][name][method]["wape"][str(day)][
                                        "difference"
                                    ]
                                    < 0
                                    for cell in cells
                                ),
                                "ci_wins": sum(
                                    cell["paired_vs_A0"][name][method]["wape"][str(day)]["ci95"][1]
                                    < 0
                                    for cell in cells
                                ),
                            }
                            for day in (10, 15, 20, 25)
                        },
                        "mae_vnd": {
                            str(day): {
                                **stratified_seed_interval(
                                    [_mae_components(cell, name, method, day) for cell in cells],
                                    820000
                                    + (1 if name == "A1" else 2) * 10000
                                    + METHODS.index(method) * 100
                                    + day,
                                ),
                                "point_wins": sum(
                                    sum(
                                        cell["paired_vs_A0"][name][method]["wape"][str(day)][
                                            "household_numerators"
                                        ]
                                    )
                                    < 0
                                    for cell in cells
                                ),
                            }
                            for day in (10, 15, 20, 25)
                        },
                        "cost3": {
                            **stratified_seed_interval(
                                [cell["paired_vs_A0"][name][method]["cost3"] for cell in cells],
                                850000
                                + (1 if name == "A1" else 2) * 10000
                                + METHODS.index(method) * 100,
                            ),
                            "point_wins": sum(
                                cell["paired_vs_A0"][name][method]["cost3"]["difference"] < 0
                                for cell in cells
                            ),
                            "ci_wins": sum(
                                cell["paired_vs_A0"][name][method]["cost3"]["ci95"][1] < 0
                                for cell in cells
                            ),
                        },
                    }
                    for method in METHODS
                }
    payload = {
        "schema_version": SCHEMA_VERSION,
        "status": "COMPLETE" if not missing else "INCOMPLETE",
        "grid": "quick" if quick else "full",
        "config": {
            "seeds": seeds,
            "scenario": "S0",
            "sigma": 0.12,
            "bootstrap_iterations": BOOTSTRAP_ITERATIONS,
            "mae_derivation": "WAPE times sum(test total) divided by 800 rows; paired MAE uses stored absolute-error differences and four test periods per household",
        },
        "seeds": seeds,
        "completed_seeds": len(cells),
        "missing_seeds": missing,
        "library_versions": library_versions(),
        "git_sha": git_sha(),
        "disclaimer": "Dữ liệu mô phỏng; chỉ áp dụng cho các kịch bản đã tạo. A2 vẫn dùng avg3 làm mẫu số.",
        "summary": summary,
        "cells": [
            str((CELLS / f"seed{cell['seed']}.json").relative_to(ROOT)).replace("\\", "/")
            for cell in cells
        ],
    }
    _atomic(RESULT, payload)
    return payload


def main() -> int:
    """Run one seed, the quick/full E1 grid, or aggregate checkpoints."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="E1 nhiều seed với checkpoint từng seed")
    parser.add_argument("--seed", type=int)
    parser.add_argument("--quick", action="store_true")
    parser.add_argument("--full", action="store_true")
    parser.add_argument("--aggregate", action="store_true")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    if args.seed is not None:
        cell, skipped = run_seed(args.seed, force=args.force)
        print(f"{'SKIP' if skipped else 'DONE'} seed {args.seed}: {cell['seconds']:.2f}s")
        return 0
    if not args.quick and not args.full:
        parser.error("choose --quick, --full, or --seed")
    if not args.aggregate:
        for seed in range(200, 203) if args.quick else range(200, 220):
            cell, skipped = run_seed(seed, force=args.force)
            print(
                f"{'SKIP' if skipped else 'DONE'} seed {seed}: {cell['seconds']:.2f}s", flush=True
            )
    result = aggregate(args.quick)
    print(f"E1 {result['status']}: {result['completed_seeds']}/{len(result['seeds'])} seeds")
    return 0 if result["status"] == "COMPLETE" else 1


if __name__ == "__main__":
    raise SystemExit(main())
