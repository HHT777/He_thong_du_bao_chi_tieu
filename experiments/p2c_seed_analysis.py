"""P2c seed-level paired analyses; run only after the complete E4 grid exists."""

import hashlib
import json
import math
import statistics
from pathlib import Path

import numpy as np

from ngansach.cli import git_sha, library_versions


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "artifacts/results"
OUTPUT = RESULTS / "p2c_seed_analysis.json"
SEEDS = tuple(range(200, 220))
METHODS = ("lr", "rf", "xgb")
MARKS = (10, 15, 20, 25)
SIGMAS = (0.08, 0.12, 0.18)
SCENARIOS = ("S0", "S1", "S2", "S3")
ITERATIONS = 2000


def seed_statistics(values: list[float], metric_key: str) -> dict[str, object]:
    """Return fixed-seed percentile CI and exact two-sided sign-test p-value."""
    if len(values) != len(SEEDS):
        raise ValueError("Expected exactly 20 paired seed differences")
    data = np.asarray(values, dtype=float)
    digest = hashlib.sha256(f"20261123|{metric_key}".encode("utf-8")).digest()
    bootstrap_seed = int.from_bytes(digest[:8], "big") % (2**32)
    rng = np.random.default_rng(bootstrap_seed)
    indices = rng.integers(0, len(data), size=(ITERATIONS, len(data)))
    draws = data[indices].mean(axis=1)
    wins = int((data < 0).sum())
    losses = int((data > 0).sum())
    ties = int((data == 0).sum())
    n = wins + losses
    p_value = (
        min(1.0, 2 * sum(math.comb(n, i) for i in range(min(wins, losses) + 1)) / 2**n)
        if n
        else 1.0
    )
    return {
        "mean_difference": float(statistics.fmean(values)),
        "ci95_seed_bootstrap": [float(x) for x in np.percentile(draws, (2.5, 97.5))],
        "seed_wins": wins,
        "seed_losses": losses,
        "seed_ties": ties,
        "sign_test_p_two_sided": float(p_value),
        "bootstrap_iterations": ITERATIONS,
        "bootstrap_seed": bootstrap_seed,
        "per_seed_difference": {str(seed): float(value) for seed, value in zip(SEEDS, values)},
    }


def _load_complete() -> tuple[
    dict[str, object],
    dict[str, object],
    dict[int, dict[str, object]],
    dict[tuple[str, float, int], dict[str, object]],
]:
    e1 = json.loads((RESULTS / "e1_multiseed.json").read_text(encoding="utf-8"))
    e4 = json.loads((RESULTS / "e4_robustness.json").read_text(encoding="utf-8"))
    if (
        e1.get("grid") != "full"
        or e1.get("status") != "COMPLETE"
        or e1.get("completed_seeds") != 20
    ):
        raise ValueError("E1 full 20 seeds required")
    if (
        e4.get("grid") != "full"
        or e4.get("status") != "COMPLETE"
        or e4.get("completed_cells") != 240
    ):
        raise ValueError("E4 full 240 cells required")
    e1_cells = {
        seed: json.loads((RESULTS / "e1_seeds" / f"seed{seed}.json").read_text(encoding="utf-8"))
        for seed in SEEDS
    }
    e4_cells = {}
    shas = set()
    for relative in e4["cells"]:
        cell = json.loads((ROOT / relative).read_text(encoding="utf-8"))
        key = (cell["scenario"], cell["sigma"], cell["seed"])
        e4_cells[key] = cell
        shas.add(cell["git_sha"])
    if len(e4_cells) != 240 or len(shas) != 1:
        raise ValueError("E4 cells incomplete or mixed git_sha")
    return e1, e4, e1_cells, e4_cells


def run() -> dict[str, object]:
    """Analyze seed-to-seed stability without changing model or policy selection."""
    e1, e4, e1_cells, e4_cells = _load_complete()
    e1_result = {}
    for ablation in ("A1", "A2"):
        e1_result[ablation] = {}
        for method in METHODS:
            item = {}
            for day in MARKS:
                values = [
                    e1_cells[seed]["paired_vs_A0"][ablation][method]["wape"][str(day)]["difference"]
                    for seed in SEEDS
                ]
                item.setdefault("wape", {})[str(day)] = seed_statistics(
                    values, f"e1|{ablation}|{method}|wape|{day}"
                )
                mae_values = []
                for seed in SEEDS:
                    components = e1_cells[seed]["paired_vs_A0"][ablation][method]["wape"][str(day)]
                    numerator = sum(components["household_numerators"])
                    n_rows = len(components["household_ids"]) * 4
                    mae_values.append(numerator / n_rows)
                item.setdefault("mae_vnd", {})[str(day)] = seed_statistics(
                    mae_values, f"e1|{ablation}|{method}|mae|{day}"
                )
            values = [
                e1_cells[seed]["paired_vs_A0"][ablation][method]["cost3"]["difference"]
                for seed in SEEDS
            ]
            item["cost3"] = seed_statistics(values, f"e1|{ablation}|{method}|cost3")
            e1_result[ablation][method] = item
    e4_result = {}
    for scenario in SCENARIOS:
        for sigma in SIGMAS:
            group_key = f"{scenario}|{sigma:.2f}"
            group = {}
            for method in ("rf", "xgb"):
                comparison = {}
                for day in MARKS:
                    values = [
                        e4_cells[(scenario, sigma, seed)]["paired_bootstrap"][method]["wape_vs_lr"][
                            str(day)
                        ]["difference"]
                        for seed in SEEDS
                    ]
                    comparison.setdefault("wape_vs_lr", {})[str(day)] = seed_statistics(
                        values, f"e4|{group_key}|{method}|wape|{day}"
                    )
                values = [
                    e4_cells[(scenario, sigma, seed)]["paired_bootstrap"][method]["cost3_vs_lr"][
                        "difference"
                    ]
                    for seed in SEEDS
                ]
                comparison["cost3_vs_lr"] = seed_statistics(
                    values, f"e4|{group_key}|{method}|cost3"
                )
                group[method] = comparison
            group["policy_prob_vs_theta"] = {
                method: {
                    str(k): seed_statistics(
                        [
                            e4_cells[(scenario, sigma, seed)]["policy_prob_vs_theta"][method][
                                str(k)
                            ]["difference"]
                            for seed in SEEDS
                        ],
                        f"e4|{group_key}|{method}|policy|{k}",
                    )
                    for k in (2, 3, 5)
                }
                for method in METHODS
            }
            e4_result[group_key] = group
    scenario_overview = {}
    for scenario in SCENARIOS:
        subset = [e4_cells[(scenario, sigma, seed)] for sigma in SIGMAS for seed in SEEDS]
        scenario_overview[scenario] = {
            "n_cells": len(subset),
            "models": {
                method: {
                    "wape20_mean": float(
                        statistics.fmean(cell["wape"][method]["20"] for cell in subset)
                    ),
                    "wape20_std": float(
                        statistics.stdev(cell["wape"][method]["20"] for cell in subset)
                    ),
                    "cost3_mean": float(statistics.fmean(cell["cost3"][method] for cell in subset)),
                    "cost3_std": float(statistics.stdev(cell["cost3"][method] for cell in subset)),
                    "wape20_wins_lr": sum(
                        cell["wape"][method]["20"] < cell["wape"]["lr"]["20"] for cell in subset
                    )
                    if method != "lr"
                    else None,
                    "cost3_wins_lr": sum(
                        cell["cost3"][method] < cell["cost3"]["lr"] for cell in subset
                    )
                    if method != "lr"
                    else None,
                }
                for method in METHODS
            },
        }
    payload = {
        "schema_version": "1",
        "status": "COMPLETE",
        "config": {
            "seeds": list(SEEDS),
            "sigmas": list(SIGMAS),
            "scenarios": list(SCENARIOS),
            "bootstrap_unit": "seed",
            "bootstrap_iterations": ITERATIONS,
            "sign_test": "exact two-sided binomial; ties excluded",
        },
        "seeds": list(SEEDS),
        "library_versions": library_versions(),
        "git_sha": git_sha(),
        "disclaimer": "Dữ liệu mô phỏng; chỉ áp dụng cho các kịch bản đã tạo. Phân tích mức seed chỉ để báo cáo, không thay quyết định 005/006.",
        "e1_source_git_sha": e1["git_sha"],
        "e4_source_git_sha": e4["git_sha"],
        "e1": e1_result,
        "e4": e4_result,
        "scenario_overview": scenario_overview,
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    return payload


if __name__ == "__main__":
    result = run()
    print(f"P2c seed analysis: {result['status']}; {OUTPUT}")
