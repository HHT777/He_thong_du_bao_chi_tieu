"""Resumable E4 grid: one JSON checkpoint per seed, sigma, and scenario."""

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

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402

from ngansach.cli import git_sha, library_versions
from ngansach.config import SimConfig
from ngansach.evaluation.metrics import wape
from ngansach.evaluation.paired import paired_cost, paired_wape
from ngansach.evaluation.policy import compare_policies, residual_policy, stratified_seed_interval
from ngansach.experiment import evaluate_rq2, train_and_predict
from ngansach.sim.scenarios import ASSUMPTIONS, SCENARIOS, generate_scenario


ROOT = Path(__file__).resolve().parents[1]
CELLS = ROOT / "artifacts" / "results" / "e4_cells"
RESULT = ROOT / "artifacts" / "results" / "e4_robustness.json"
FIGURE = ROOT / "artifacts" / "figures" / "e4_wape20.png"
SIGMAS = (0.08, 0.12, 0.18)
METHODS = ("lr", "rf", "xgb")
BOOTSTRAP_ITERATIONS = 1000
SCHEMA_VERSION = "2"


def _cell_path(seed: int, sigma: float, scenario: str) -> Path:
    return CELLS / f"{scenario}_seed{seed}_sigma{sigma:.2f}.json"


def _cell_config(seed: int, sigma: float, scenario: str) -> dict[str, object]:
    cfg = replace(SimConfig(), seed=seed, sigma=sigma)
    return {
        "simulation": cfg.to_dict(),
        "scenario": scenario,
        "scenario_assumptions": ASSUMPTIONS[scenario],
        "bootstrap_iterations": BOOTSTRAP_ITERATIONS,
        "n_jobs": 1,
        "probability_policy": "validation residual CDF per point model; p* selected on validation",
        "policy_cost_weights": [2, 3, 5],
    }


def _config_hash(config: dict[str, object]) -> str:
    payload = json.dumps(config, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _write_atomic(path: Path, payload: dict[str, object]) -> None:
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


def _reference_git_sha() -> str:
    """Use the common computational SHA of completed checkpoints, retaining execution SHA separately."""
    references = set()
    for path in CELLS.glob("*.json"):
        cell = json.loads(path.read_text(encoding="utf-8"))
        if cell.get("status") != "COMPLETE" or cell.get("schema_version") != SCHEMA_VERSION:
            continue
        try:
            expected = _config_hash(_cell_config(cell["seed"], cell["sigma"], cell["scenario"]))
        except (KeyError, ValueError):
            continue
        if cell.get("config_hash") == expected:
            references.add(cell["git_sha"])
    if len(references) > 1:
        raise RuntimeError("E4 checkpoints have mixed git_sha; refusing to run or aggregate")
    return next(iter(references)) if references else git_sha()


def run_cell(
    seed: int, sigma: float, scenario: str, *, force: bool = False
) -> tuple[dict[str, object], bool]:
    """Run one complete grid cell, or reuse its matching JSON checkpoint."""
    if seed not in range(200, 220) or sigma not in SIGMAS or scenario not in SCENARIOS:
        raise ValueError("Cell must use seed 200–219, sigma 0.08/0.12/0.18, scenario S0–S3")
    config = _cell_config(seed, sigma, scenario)
    fingerprint = _config_hash(config)
    path = _cell_path(seed, sigma, scenario)
    if path.is_file() and not force:
        saved = json.loads(path.read_text(encoding="utf-8"))
        if (
            saved.get("status") == "COMPLETE"
            and saved.get("schema_version") == SCHEMA_VERSION
            and saved.get("config_hash") == fingerprint
        ):
            return saved, True
    start = time.perf_counter()
    cfg = replace(SimConfig(), seed=seed, sigma=sigma)
    scenario_data = generate_scenario(cfg, scenario)
    _, validation, test, _ = train_and_predict(scenario_data.frame, cfg)
    alerts = evaluate_rq2(validation, test, 3, cfg.marks)
    wapes = {
        method: {
            str(day): wape(test[test.mark_day == day][method], test[test.mark_day == day].total)
            for day in cfg.marks
        }
        for method in METHODS
    }
    paired = {}
    for method in ("rf", "xgb"):
        paired[method] = {
            "wape_vs_lr": {
                str(day): paired_wape(test, method, "lr", day, seed + day, BOOTSTRAP_ITERATIONS)
                for day in cfg.marks
            },
            "cost3_vs_lr": paired_cost(
                test,
                method,
                "lr",
                alerts[method]["theta"],
                alerts["lr"]["theta"],
                3,
                cfg.marks,
                seed + 1000,
                BOOTSTRAP_ITERATIONS,
            ),
        }
    policies = {}
    coverage = {}
    probability_metrics = {}
    calibration_sizes = {}
    for method_index, method in enumerate(METHODS):
        calibrated = residual_policy(validation, test, method, cfg.marks)
        coverage[method] = calibrated["coverage"]
        probability_metrics[method] = calibrated["probability_metrics"]
        calibration_sizes[method] = calibrated["calibration_sizes"]
        policies[method] = {}
        for k in (2, 3, 5):
            bootstrap_seed = (
                seed * 10000
                + SCENARIOS.index(scenario) * 1000
                + SIGMAS.index(sigma) * 100
                + method_index * 10
                + k
            )
            policies[method][str(k)] = compare_policies(
                validation,
                test,
                method,
                calibrated["validation_probability"],
                calibrated["test_probability"],
                k,
                cfg.marks,
                bootstrap_seed,
                BOOTSTRAP_ITERATIONS,
            )
    payload = {
        "schema_version": SCHEMA_VERSION,
        "status": "COMPLETE",
        "config": config,
        "config_hash": fingerprint,
        "seed": seed,
        "sigma": sigma,
        "scenario": scenario,
        "library_versions": library_versions(),
        "git_sha": _reference_git_sha(),
        "execution_git_sha": git_sha(),
        "disclaimer": "Giả định bổ sung do đề tài đặt ra; chỉ áp dụng cho các kịch bản đã tạo.",
        "seconds": time.perf_counter() - start,
        "wape": wapes,
        "cost3": {method: alerts[method]["cost"] for method in METHODS},
        "theta3": {method: alerts[method]["theta"] for method in METHODS},
        "counts3": {
            method: {
                "false_alarms": alerts[method]["false_alarms"],
                "misses": alerts[method]["misses"],
            }
            for method in METHODS
        },
        "paired_bootstrap": paired,
        "policy_prob_vs_theta": policies,
        "interval_coverage": coverage,
        "probability_metrics": probability_metrics,
        "calibration_sizes": calibration_sizes,
    }
    _write_atomic(path, payload)
    return payload, False


def grid(quick: bool) -> list[tuple[int, float, str]]:
    """Return the fixed quick grid or the unreduced full E4 grid."""
    seeds = range(200, 203) if quick else range(200, 220)
    scenarios = ("S0", "S1") if quick else SCENARIOS
    return [(seed, sigma, scenario) for seed in seeds for sigma in SIGMAS for scenario in scenarios]


def _stats(values: list[float]) -> dict[str, float]:
    return {
        "mean": statistics.fmean(values),
        "std": statistics.stdev(values) if len(values) > 1 else 0.0,
    }


def aggregate(quick: bool) -> dict[str, object]:
    """Summarize only a complete requested grid; retain missing cell IDs otherwise."""
    cells = []
    missing = []
    for seed, sigma, scenario in grid(quick):
        path = _cell_path(seed, sigma, scenario)
        expected_hash = _config_hash(_cell_config(seed, sigma, scenario))
        if not path.is_file():
            missing.append(path.name)
            continue
        cell = json.loads(path.read_text(encoding="utf-8"))
        if (
            cell.get("status") != "COMPLETE"
            or cell.get("schema_version") != SCHEMA_VERSION
            or cell.get("config_hash") != expected_hash
        ):
            missing.append(path.name)
            continue
        cells.append(cell)
    if len({cell["git_sha"] for cell in cells}) > 1:
        raise RuntimeError("E4 cells have mixed git_sha; refusing aggregate")
    summary = {}
    if not missing:
        for scenario in ("S0", "S1") if quick else SCENARIOS:
            for sigma in SIGMAS:
                subset = [
                    cell
                    for cell in cells
                    if cell["scenario"] == scenario and cell["sigma"] == sigma
                ]
                key = f"{scenario}|{sigma:.2f}"
                summary[key] = {
                    "wape": {
                        method: {
                            str(day): _stats([cell["wape"][method][str(day)] for cell in subset])
                            for day in (10, 15, 20, 25)
                        }
                        for method in METHODS
                    },
                    "cost3": {
                        method: _stats([cell["cost3"][method] for cell in subset])
                        for method in METHODS
                    },
                    "paired_vs_lr": {
                        method: {
                            "wape20": _stats(
                                [
                                    cell["paired_bootstrap"][method]["wape_vs_lr"]["20"][
                                        "difference"
                                    ]
                                    for cell in subset
                                ]
                            ),
                            "cost3": _stats(
                                [
                                    cell["paired_bootstrap"][method]["cost3_vs_lr"]["difference"]
                                    for cell in subset
                                ]
                            ),
                            "point_wins_wape20": sum(
                                cell["paired_bootstrap"][method]["wape_vs_lr"]["20"]["difference"]
                                < 0
                                for cell in subset
                            ),
                            "ci_wins_wape20": sum(
                                cell["paired_bootstrap"][method]["wape_vs_lr"]["20"]["ci95"][1] < 0
                                for cell in subset
                            ),
                            "point_wins_cost3": sum(
                                cell["paired_bootstrap"][method]["cost3_vs_lr"]["difference"] < 0
                                for cell in subset
                            ),
                            "ci_wins_cost3": sum(
                                cell["paired_bootstrap"][method]["cost3_vs_lr"]["ci95"][1] < 0
                                for cell in subset
                            ),
                        }
                        for method in ("rf", "xgb")
                    },
                    "policy_prob_vs_theta": {
                        method: {
                            str(k): stratified_seed_interval(
                                [cell["policy_prob_vs_theta"][method][str(k)] for cell in subset],
                                900000
                                + SCENARIOS.index(scenario) * 10000
                                + SIGMAS.index(sigma) * 1000
                                + METHODS.index(method) * 100
                                + k,
                            )
                            for k in (2, 3, 5)
                        }
                        for method in METHODS
                    },
                    "coverage": {
                        method: {
                            str(day): {
                                nominal: _stats(
                                    [
                                        cell["interval_coverage"][method][str(day)][nominal]
                                        for cell in subset
                                    ]
                                )
                                for nominal in ("80", "90")
                            }
                            for day in (10, 15, 20, 25)
                        }
                        for method in METHODS
                    },
                    "probability_metrics": {
                        method: {
                            str(day): {
                                metric: _stats(
                                    [
                                        cell["probability_metrics"][method][str(day)][metric]
                                        for cell in subset
                                    ]
                                )
                                for metric in ("brier", "ece10")
                            }
                            for day in (10, 15, 20, 25)
                        }
                        for method in METHODS
                    },
                }
    result = {
        "schema_version": SCHEMA_VERSION,
        "status": "COMPLETE" if not missing else "INCOMPLETE",
        "grid": "quick" if quick else "full",
        "config": {
            "seeds": [200, 201, 202] if quick else list(range(200, 220)),
            "sigmas": list(SIGMAS),
            "scenarios": ["S0", "S1"] if quick else list(SCENARIOS),
            "bootstrap_iterations": BOOTSTRAP_ITERATIONS,
        },
        "completed_cells": len(cells),
        "expected_cells": len(grid(quick)),
        "missing_cells": missing,
        "library_versions": library_versions(),
        "git_sha": git_sha(),
        "disclaimer": "Giả định bổ sung do đề tài đặt ra; chỉ áp dụng cho các kịch bản đã tạo.",
        "summary": summary,
        "cells": [
            str(
                _cell_path(cell["seed"], cell["sigma"], cell["scenario"]).relative_to(ROOT)
            ).replace("\\", "/")
            for cell in cells
        ],
    }
    _write_atomic(RESULT, result)
    if not missing:
        labels = list(summary)
        positions = list(range(len(labels)))
        fig, ax = plt.subplots(figsize=(10, 4.5))
        for index, method in enumerate(METHODS):
            ax.errorbar(
                [position + (index - 1) * 0.08 for position in positions],
                [summary[label]["wape"][method]["20"]["mean"] for label in labels],
                yerr=[summary[label]["wape"][method]["20"]["std"] for label in labels],
                marker="o",
                linestyle="none",
                label=method.upper(),
                capsize=2,
            )
        ax.set_xticks(positions, labels, rotation=45)
        ax.set_ylabel("WAPE tại ngày 20 (trung bình ± độ lệch chuẩn)")
        ax.set_title(f"E4: kịch bản giả định; {len(cells)} ô, seed {result['config']['seeds']}")
        ax.legend()
        fig.tight_layout()
        FIGURE.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(FIGURE, dpi=150)
        plt.close(fig)
    return result


def main() -> int:
    """Run one cell, a resumable grid, or aggregate existing checkpoints."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="E4: lưới độ vững có checkpoint từng ô")
    parser.add_argument("--quick", action="store_true")
    parser.add_argument("--full", action="store_true")
    parser.add_argument("--aggregate", action="store_true")
    parser.add_argument("--force", action="store_true", help="Recompute matching checkpoints")
    parser.add_argument("--seed", type=int)
    parser.add_argument("--sigma", type=float)
    parser.add_argument("--scenario", choices=SCENARIOS)
    args = parser.parse_args()
    if args.seed is not None:
        if args.sigma is None or args.scenario is None:
            parser.error("--seed requires --sigma and --scenario")
        cell, skipped = run_cell(args.seed, args.sigma, args.scenario, force=args.force)
        print(
            f"{'SKIP' if skipped else 'DONE'} {args.seed}/{args.sigma:.2f}/{args.scenario}: {cell['seconds']:.2f}s"
        )
        return 0
    if not args.quick and not args.full:
        parser.error("choose --quick, --full, or one --seed/--sigma/--scenario cell")
    if not args.aggregate:
        for seed, sigma, scenario in grid(args.quick):
            cell, skipped = run_cell(seed, sigma, scenario, force=args.force)
            print(
                f"{'SKIP' if skipped else 'DONE'} {seed}/{sigma:.2f}/{scenario}: {cell['seconds']:.2f}s",
                flush=True,
            )
    result = aggregate(args.quick)
    print(
        f"{result['status']}: {result['completed_cells']}/{result['expected_cells']} cells; {RESULT}"
    )
    return 0 if result["status"] == "COMPLETE" else 1


if __name__ == "__main__":
    raise SystemExit(main())
