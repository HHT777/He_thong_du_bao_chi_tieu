"""E6: evaluate normalized conformal LR intervals on 20 fixed S0 seeds."""

import argparse
import hashlib
import json
import os
import statistics
import sys
import tempfile
from dataclasses import replace
from pathlib import Path

import numpy as np
from sklearn.linear_model import LinearRegression

from ngansach.cli import git_sha, library_versions
from ngansach.config import SimConfig
from ngansach.experiment import train_and_predict
from ngansach.models.probabilistic import conformal_quantile
from ngansach.sim.scenarios import generate_scenario


ROOT = Path(__file__).resolve().parents[1]
CELLS = ROOT / "artifacts/results/e6_cells"
RESULT = ROOT / "artifacts/results/e6_normalized_conformal.json"
ROBUSTNESS = ROOT / "artifacts/results/e4_robustness.json"
SEEDS = tuple(range(200, 220))
MARKS = (10, 15, 20, 25)
NOMINALS = (0.80, 0.90)
EPSILON_VND = 50_000
SCHEMA_VERSION = "1"


def _require_full_e4() -> None:
    """Refuse E6 until the complete, provenance-checked E4 grid exists."""
    if not ROBUSTNESS.is_file():
        raise ValueError("E6 requires complete full E4 grid")
    result = json.loads(ROBUSTNESS.read_text(encoding="utf-8"))
    if (
        result.get("grid") != "full"
        or result.get("status") != "COMPLETE"
        or result.get("completed_cells") != 240
    ):
        raise ValueError("E6 requires complete full E4 grid")


def _config(seed: int) -> dict[str, object]:
    cfg = replace(SimConfig(), seed=seed, sigma=0.12)
    return {
        "simulation": cfg.to_dict(),
        "scenario": "S0",
        "epsilon_vnd": EPSILON_VND,
        "marks": list(MARKS),
        "nominal_coverages": list(NOMINALS),
        "top_decile_acceptance_level": 0.90,
        "scale_model": "LinearRegression(abs(validation residual) ~ validation LR point)",
        "calibration_split": "validation only",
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


def normalized_interval(
    validation_point: np.ndarray,
    validation_total: np.ndarray,
    test_point: np.ndarray,
    nominal: float,
) -> tuple[np.ndarray, dict[str, float]]:
    """BR06: fit residual scale and quantile on validation, then bound test LR points."""
    val_point = np.asarray(validation_point, dtype=float)
    residuals = np.asarray(validation_total, dtype=float) - val_point
    test_point = np.asarray(test_point, dtype=float)
    scale_model = LinearRegression().fit(val_point.reshape(-1, 1), np.abs(residuals))
    val_scale = np.maximum(scale_model.predict(val_point.reshape(-1, 1)), EPSILON_VND)
    test_scale = np.maximum(scale_model.predict(test_point.reshape(-1, 1)), EPSILON_VND)
    scores = np.abs(residuals) / val_scale
    rank = min(len(scores), int(np.ceil((len(scores) + 1) * nominal)))
    q = float(np.sort(scores)[rank - 1])
    radius = q * test_scale
    return np.column_stack((test_point - radius, test_point + radius)), {
        "scale_intercept_vnd": float(scale_model.intercept_),
        "scale_slope": float(scale_model.coef_[0]),
        "epsilon_vnd": EPSILON_VND,
        "normalized_quantile": q,
        "validation_n": len(val_point),
    }


def _coverage(total: np.ndarray, bounds: np.ndarray, mask: np.ndarray | None = None) -> float:
    included = (total >= bounds[:, 0]) & (total <= bounds[:, 1])
    return float(included[mask].mean()) if mask is not None else float(included.mean())


def run_seed(seed: int) -> tuple[dict[str, object], bool]:
    """Run or reuse one S0 seed without changing P1 LR fitting or test split."""
    _require_full_e4()
    if seed not in SEEDS:
        raise ValueError("E6 seed must be 200–219")
    config = _config(seed)
    fingerprint = _hash(config)
    path = CELLS / f"seed{seed}.json"
    if path.is_file():
        saved = json.loads(path.read_text(encoding="utf-8"))
        if (
            saved.get("status") == "COMPLETE"
            and saved.get("schema_version") == SCHEMA_VERSION
            and saved.get("config_hash") == fingerprint
        ):
            return saved, True
    cfg = replace(SimConfig(), seed=seed, sigma=0.12)
    frame = generate_scenario(cfg, "S0").frame
    _, validation, test, _ = train_and_predict(frame, cfg)
    marks = {}
    for day in MARKS:
        val = validation.loc[validation.mark_day == day]
        tested = test.loc[test.mark_day == day]
        val_point = val.lr.to_numpy(dtype=float)
        val_total = val.total.to_numpy(dtype=float)
        test_point = tested.lr.to_numpy(dtype=float)
        test_total = tested.total.to_numpy(dtype=float)
        top_cutoff = float(np.quantile(test_point, 0.90))
        top_mask = test_point >= top_cutoff
        residuals = val_total - val_point
        levels = {}
        for nominal in NOMINALS:
            level = str(int(nominal * 100))
            old_radius = conformal_quantile(residuals, nominal)
            old_bounds = np.column_stack((test_point - old_radius, test_point + old_radius))
            new_bounds, fitted = normalized_interval(val_point, val_total, test_point, nominal)
            levels[level] = {
                "original_coverage": _coverage(test_total, old_bounds),
                "normalized_coverage": _coverage(test_total, new_bounds),
                "original_top_decile_coverage": _coverage(test_total, old_bounds, top_mask),
                "normalized_top_decile_coverage": _coverage(test_total, new_bounds, top_mask),
                "original_radius_vnd": old_radius,
                "normalized_fit": fitted,
            }
        marks[str(day)] = {
            "validation_n": len(val),
            "test_n": len(tested),
            "top_decile_n": int(top_mask.sum()),
            "top_decile_cutoff_vnd": top_cutoff,
            "levels": levels,
        }
    payload = {
        "schema_version": SCHEMA_VERSION,
        "status": "COMPLETE",
        "config": config,
        "config_hash": fingerprint,
        "seed": seed,
        "library_versions": library_versions(),
        "git_sha": git_sha(),
        "disclaimer": "Dữ liệu mô phỏng; chỉ áp dụng cho các kịch bản đã tạo. Dùng cùng validation để fit scale và phân vị, không bảo đảm độ phủ hình thức.",
        "marks": marks,
    }
    _atomic(path, payload)
    return payload, False


def aggregate() -> dict[str, object]:
    """Apply the locked E6 acceptance criteria only after all 20 seed cells exist."""
    _require_full_e4()
    cells = []
    missing = []
    for seed in SEEDS:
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
    if missing:
        raise ValueError(f"E6 needs all 20 seeds; missing {missing}")
    summary = {}
    all_general_ok = True
    for day in MARKS:
        summary[str(day)] = {}
        for nominal in NOMINALS:
            level = str(int(nominal * 100))
            old = [cell["marks"][str(day)]["levels"][level]["original_coverage"] for cell in cells]
            new = [
                cell["marks"][str(day)]["levels"][level]["normalized_coverage"] for cell in cells
            ]
            original_top = [
                cell["marks"][str(day)]["levels"][level]["original_top_decile_coverage"]
                for cell in cells
            ]
            normalized_top = [
                cell["marks"][str(day)]["levels"][level]["normalized_top_decile_coverage"]
                for cell in cells
            ]
            new_mean = float(statistics.fmean(new))
            within = abs(new_mean - nominal) <= 0.03
            all_general_ok &= within
            summary[str(day)][level] = {
                "nominal": nominal,
                "original_mean": float(statistics.fmean(old)),
                "original_std": float(statistics.stdev(old)),
                "normalized_mean": new_mean,
                "normalized_std": float(statistics.stdev(new)),
                "normalized_within_0_03": bool(within),
                "original_top_decile_mean": float(statistics.fmean(original_top)),
                "normalized_top_decile_mean": float(statistics.fmean(normalized_top)),
            }
    high = summary["25"]["90"]
    high_gain = high["normalized_top_decile_mean"] - high["original_top_decile_mean"]
    accepted = bool(all_general_ok and high_gain >= 0.10)
    result = {
        "schema_version": SCHEMA_VERSION,
        "status": "COMPLETE",
        "config": {
            "seeds": list(SEEDS),
            "scenario": "S0",
            "sigma": 0.12,
            "epsilon_vnd": EPSILON_VND,
            "marks": list(MARKS),
            "nominal_coverages": list(NOMINALS),
            "top_decile_acceptance_level": 0.90,
            "decision": "007",
        },
        "seeds": list(SEEDS),
        "library_versions": library_versions(),
        "git_sha": git_sha(),
        "disclaimer": "Dữ liệu mô phỏng; chỉ áp dụng cho các kịch bản đã tạo. Đây là kiểm tra thực nghiệm, không bảo đảm độ phủ hình thức.",
        "completed_seeds": len(cells),
        "summary": summary,
        "acceptance": {
            "all_eight_general_coverages_within_0_03": bool(all_general_ok),
            "day25_top_decile_90_gain": float(high_gain),
            "gain_at_least_0_10": bool(high_gain >= 0.10),
            "accepted": accepted,
        },
        "recommended_lr_interval": "normalized" if accepted else "original",
        "cells": [
            str((CELLS / f"seed{seed}.json").relative_to(ROOT)).replace("\\", "/") for seed in SEEDS
        ],
    }
    _atomic(RESULT, result)
    return result


def main() -> int:
    """Run E6 single seed, all 20 seeds, or aggregate completed checkpoints."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="E6: khoảng Conformal-LR chuẩn hóa trên S0")
    parser.add_argument("--seed", type=int)
    parser.add_argument("--aggregate", action="store_true")
    args = parser.parse_args()
    if args.seed is not None:
        cell, skipped = run_seed(args.seed)
        print(f"{'SKIP' if skipped else 'DONE'} E6 seed {args.seed}")
        return 0
    if not args.aggregate:
        for seed in SEEDS:
            _, skipped = run_seed(seed)
            print(f"{'SKIP' if skipped else 'DONE'} E6 seed {seed}", flush=True)
    result = aggregate()
    print(f"E6: {result['recommended_lr_interval']}; {RESULT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
