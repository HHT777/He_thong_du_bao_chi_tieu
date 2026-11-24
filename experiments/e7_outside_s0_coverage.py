"""E7: audit interval coverage outside S0 using the frozen active LR model."""

import argparse
import hashlib
import json
import os
import statistics
import tempfile
from dataclasses import replace
from pathlib import Path

import joblib
import numpy as np

from ngansach.cli import git_sha, library_versions
from ngansach.config import SimConfig
from ngansach.features import FEATURES, build_mark_table
from ngansach.models.probabilistic import conformal_quantile
from ngansach.sim.scenarios import generate_scenario
from ngansach.splits import temporal_split

if __package__:
    from .e6_normalized_conformal import EPSILON_VND, normalized_interval
else:
    from e6_normalized_conformal import EPSILON_VND, normalized_interval


ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = ROOT / "artifacts/models/active.joblib"
META_PATH = ROOT / "artifacts/models/active.json"
CELLS = ROOT / "artifacts/results/e7_cells"
RESULT = ROOT / "artifacts/results/e7_outside_s0_coverage.json"
SCENARIOS = ("S1", "S2", "S3")
SEEDS = tuple(range(200, 220))
MARKS = (10, 15, 20, 25)
LEVELS = (80, 90)
BOOTSTRAP_ITERATIONS = 2000
SCHEMA_VERSION = "1"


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


def _model_digest() -> str:
    return hashlib.sha256(MODEL_PATH.read_bytes()).hexdigest()


def _config(scenario: str, seed: int) -> dict[str, object]:
    cfg = replace(SimConfig(), seed=seed, sigma=0.12)
    return {
        "simulation": cfg.to_dict(),
        "scenario": scenario,
        "model_sha256": _model_digest(),
        "model_role": "frozen active LR; no per-seed refit",
        "calibration": "scenario-specific validation",
        "epsilon_vnd": EPSILON_VND,
        "marks": list(MARKS),
        "levels": list(LEVELS),
    }


def _config_hash(config: dict[str, object]) -> str:
    return hashlib.sha256(
        json.dumps(config, ensure_ascii=False, sort_keys=True).encode("utf-8")
    ).hexdigest()


def _coverage(y: np.ndarray, bounds: np.ndarray, mask: np.ndarray | None = None) -> float:
    covered = (y >= bounds[:, 0]) & (y <= bounds[:, 1])
    return float(covered[mask].mean()) if mask is not None else float(covered.mean())


def _point(model: object, table: object) -> np.ndarray:
    """BR06: use only checkpoint features and the frozen model to predict totals."""
    return np.asarray(model.predict(table[list(FEATURES)]), dtype=float) * table["limit"].to_numpy(
        dtype=float
    )


def run_cell(scenario: str, seed: int) -> tuple[dict[str, object], bool]:
    """BR06: calibrate on scenario validation and evaluate once on its test split."""
    if scenario not in SCENARIOS or seed not in SEEDS:
        raise ValueError("E7 requires S1–S3 and seed 200–219")
    metadata = json.loads(META_PATH.read_text(encoding="utf-8"))
    if metadata.get("method") != "lr" or metadata.get("interval_method") != "normalized":
        raise ValueError("E7 requires active LR with normalized interval")
    config = _config(scenario, seed)
    fingerprint = _config_hash(config)
    path = CELLS / f"{scenario}_seed{seed}.json"
    if path.is_file():
        saved = json.loads(path.read_text(encoding="utf-8"))
        if (
            saved.get("status") == "COMPLETE"
            and saved.get("schema_version") == SCHEMA_VERSION
            and saved.get("config_hash") == fingerprint
        ):
            return saved, True
    cfg = replace(SimConfig(), seed=seed, sigma=0.12)
    frame = generate_scenario(cfg, scenario).frame
    _, validation, test = temporal_split(build_mark_table(frame, cfg.marks))
    model = joblib.load(MODEL_PATH)
    validation_point = _point(model, validation)
    test_point = _point(model, test)
    marks = {}
    for day in MARKS:
        val_mask = validation.mark_day.to_numpy() == day
        test_mask = test.mark_day.to_numpy() == day
        val_y = validation.loc[val_mask, "total"].to_numpy(dtype=float)
        test_y = test.loc[test_mask, "total"].to_numpy(dtype=float)
        val_point = validation_point[val_mask]
        point = test_point[test_mask]
        top_cutoff = float(np.quantile(point, 0.90))
        top_mask = point >= top_cutoff
        levels = {}
        for level in LEVELS:
            nominal = level / 100
            old_radius = conformal_quantile(val_y - val_point, nominal)
            old_bounds = np.column_stack((point - old_radius, point + old_radius))
            new_bounds, _ = normalized_interval(val_point, val_y, point, nominal)
            levels[str(level)] = {
                "original": _coverage(test_y, old_bounds),
                "normalized": _coverage(test_y, new_bounds),
                "original_top_decile": _coverage(test_y, old_bounds, top_mask),
                "normalized_top_decile": _coverage(test_y, new_bounds, top_mask),
            }
        marks[str(day)] = {
            "validation_n": len(val_y),
            "test_n": len(test_y),
            "top_decile_n": int(top_mask.sum()),
            "top_decile_cutoff_vnd": top_cutoff,
            "levels": levels,
        }
    payload = {
        "schema_version": SCHEMA_VERSION,
        "status": "COMPLETE",
        "config": config,
        "config_hash": fingerprint,
        "scenario": scenario,
        "seed": seed,
        "library_versions": library_versions(),
        "git_sha": git_sha(),
        "disclaimer": "Dữ liệu mô phỏng; chỉ áp dụng cho các kịch bản đã tạo. Mô hình LR cố định, hiệu chuẩn trên validation của từng kịch bản.",
        "marks": marks,
    }
    _write_atomic(path, payload)
    return payload, False


def _seed_ci(values: list[float], metric_key: str) -> dict[str, object]:
    digest = hashlib.sha256(f"20261124|{metric_key}".encode("utf-8")).digest()
    bootstrap_seed = int.from_bytes(digest[:8], "big") % 2**32
    rng = np.random.default_rng(bootstrap_seed)
    data = np.asarray(values, dtype=float)
    indices = rng.integers(0, len(data), size=(BOOTSTRAP_ITERATIONS, len(data)))
    means = data[indices].mean(axis=1)
    return {
        "mean": float(statistics.fmean(values)),
        "ci95_seed_bootstrap": [float(x) for x in np.percentile(means, (2.5, 97.5))],
        "bootstrap_seed": bootstrap_seed,
        "n_seeds": len(values),
    }


def aggregate() -> dict[str, object]:
    """Summarize only the complete 60-cell E7 grid; never select a new policy."""
    cells = {}
    missing = []
    for scenario in SCENARIOS:
        for seed in SEEDS:
            path = CELLS / f"{scenario}_seed{seed}.json"
            if not path.is_file():
                missing.append(path.name)
                continue
            cell = json.loads(path.read_text(encoding="utf-8"))
            if (
                cell.get("status") != "COMPLETE"
                or cell.get("schema_version") != SCHEMA_VERSION
                or cell.get("config_hash") != _config_hash(_config(scenario, seed))
            ):
                missing.append(path.name)
                continue
            cells[(scenario, seed)] = cell
    if missing:
        raise ValueError(f"E7 needs 60 complete cells; missing {missing}")
    summary = {}
    for scenario in SCENARIOS:
        summary[scenario] = {}
        for day in MARKS:
            summary[scenario][str(day)] = {}
            for level in LEVELS:
                summary[scenario][str(day)][str(level)] = {
                    metric: _seed_ci(
                        [
                            cells[(scenario, seed)]["marks"][str(day)]["levels"][str(level)][metric]
                            for seed in SEEDS
                        ],
                        f"e7|{scenario}|{day}|{level}|{metric}",
                    )
                    for metric in (
                        "original",
                        "normalized",
                        "original_top_decile",
                        "normalized_top_decile",
                    )
                }
    s2_shortfalls = [
        {
            "mark_day": day,
            "level": level,
            "mean_coverage": summary["S2"][str(day)][str(level)]["normalized"]["mean"],
        }
        for day in MARKS
        for level in LEVELS
        if summary["S2"][str(day)][str(level)]["normalized"]["mean"] < level / 100 - 0.05
    ]
    result = {
        "schema_version": SCHEMA_VERSION,
        "status": "COMPLETE",
        "config": {
            "scenarios": list(SCENARIOS),
            "seeds": list(SEEDS),
            "sigma": 0.12,
            "marks": list(MARKS),
            "levels": list(LEVELS),
            "epsilon_vnd": EPSILON_VND,
            "model_sha256": _model_digest(),
            "bootstrap_unit": "seed",
            "bootstrap_iterations": BOOTSTRAP_ITERATIONS,
        },
        "completed_cells": len(cells),
        "library_versions": library_versions(),
        "git_sha": git_sha(),
        "disclaimer": "Dữ liệu mô phỏng; chỉ áp dụng cho các kịch bản đã tạo. Hiệu chuẩn lại trên validation từng kịch bản, không đo chuyển miền thiếu nhãn.",
        "summary": summary,
        "s2_normalized_shortfalls_over_0_05": s2_shortfalls,
        "cells": [
            str((CELLS / f"{scenario}_seed{seed}.json").relative_to(ROOT)).replace("\\", "/")
            for scenario in SCENARIOS
            for seed in SEEDS
        ],
    }
    _write_atomic(RESULT, result)
    return result


def main() -> int:
    """Run one E7 checkpoint, resume the grid, or aggregate completed cells."""
    parser = argparse.ArgumentParser(description="E7: độ phủ ngoài S0 của mô hình active")
    parser.add_argument("--scenario", choices=SCENARIOS)
    parser.add_argument("--seed", type=int)
    parser.add_argument("--aggregate", action="store_true")
    args = parser.parse_args()
    if (args.scenario is None) != (args.seed is None):
        parser.error("--scenario and --seed must be supplied together")
    if args.scenario is not None:
        _, skipped = run_cell(args.scenario, args.seed)
        print(f"{'SKIP' if skipped else 'DONE'} E7 {args.scenario} seed {args.seed}")
        return 0
    if not args.aggregate:
        for scenario in SCENARIOS:
            for seed in SEEDS:
                _, skipped = run_cell(scenario, seed)
                print(f"{'SKIP' if skipped else 'DONE'} E7 {scenario} seed {seed}", flush=True)
    result = aggregate()
    print(f"E7: {result['completed_cells']}/60; {RESULT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
