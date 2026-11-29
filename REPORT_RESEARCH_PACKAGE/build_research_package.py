"""Build a read-only research audit and supplementary train-only EDA package."""

from __future__ import annotations

import csv
import hashlib
import json
import shutil
import subprocess
import sys
from dataclasses import asdict
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ngansach.config import SimConfig  # noqa: E402
from ngansach.features import FEATURES, build_mark_table  # noqa: E402
from ngansach.sim.scenarios import ASSUMPTIONS, SCENARIOS, generate_scenario  # noqa: E402
from ngansach.splits import temporal_split  # noqa: E402

OUT = ROOT / "REPORT_RESEARCH_PACKAGE"
TABLES = OUT / "tables"
FIGURES = OUT / "figures"
SAMPLES = OUT / "samples"
RESULT = ROOT / "artifacts/results/research_audit_eda.json"
CFG = SimConfig()
EDA_SEED = CFG.seed


def write_csv(path: Path, rows: list[dict[str, object]], columns: list[str]) -> None:
    """Write a small auditable table with Excel-compatible UTF-8."""
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def describe(values: pd.Series | np.ndarray, name: str, unit: str, scenario: str) -> dict:
    """Return eight descriptive statistics without changing any input."""
    numbers = pd.Series(values, dtype=float).dropna()
    return {
        "scenario": scenario,
        "variable": name,
        "unit": unit,
        "count": int(len(numbers)),
        "mean": float(numbers.mean()),
        "sd": float(numbers.std(ddof=1)),
        "min": float(numbers.min()),
        "q1": float(numbers.quantile(0.25)),
        "median": float(numbers.median()),
        "q3": float(numbers.quantile(0.75)),
        "max": float(numbers.max()),
    }


def save_figure(name: str) -> None:
    """Save a publication-size white PNG and close the figure."""
    plt.tight_layout()
    plt.savefig(FIGURES / name, dpi=300, facecolor="white", bbox_inches="tight")
    plt.close()


def box_diagram(name: str, title: str, labels: list[str]) -> None:
    """Draw a reproducible audit schematic from verified implementation stages."""
    fig, ax = plt.subplots(figsize=(11, 1.35 + len(labels) * 0.78))
    fig.patch.set_facecolor("white")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, len(labels) + 0.6)
    ax.axis("off")
    ax.set_title(title, fontsize=13, weight="bold")
    for index, label in enumerate(labels):
        y = len(labels) - index - 0.05
        ax.text(
            0.5,
            y,
            label,
            ha="center",
            va="center",
            fontsize=11,
            bbox={"boxstyle": "round,pad=0.45", "facecolor": "#e9f2fa", "edgecolor": "#35658d"},
        )
        if index < len(labels) - 1:
            ax.annotate(
                "",
                xy=(0.5, y - 0.52),
                xytext=(0.5, y - 0.18),
                arrowprops={"arrowstyle": "->", "lw": 1.5},
            )
    save_figure(name)


def main() -> int:
    """Generate supplemental EDA and selected tables without fitting any model."""
    for directory in (OUT, TABLES, FIGURES, SAMPLES):
        directory.mkdir(parents=True, exist_ok=True)
    data = {scenario: generate_scenario(CFG, scenario) for scenario in SCENARIOS}
    frames = {scenario: item.frame for scenario, item in data.items()}
    mark_tables = {scenario: build_mark_table(frame) for scenario, frame in frames.items()}
    train_tables = {scenario: temporal_split(table)[0] for scenario, table in mark_tables.items()}
    overview = []
    quality = []
    stats = []
    for scenario in SCENARIOS:
        frame = frames[scenario]
        daily = data[scenario].daily
        train = train_tables[scenario]
        train_period = frame[frame.month.between(3, 15)]
        train_daily = daily[:, 3:16, :]
        overview.append(
            {
                "dataset": f"{scenario} full simulated, 30-day daily aggregates",
                "seed": EDA_SEED,
                "households": CFG.n_households,
                "generated_months": CFG.n_households * CFG.n_months,
                "eligible_periods": len(frame),
                "positive_daily_amounts_all_months": int((daily > 0).sum()),
                "forecast_rows": len(mark_tables[scenario]),
                "feature_count": len(FEATURES),
                "training_periods": len(train_period),
                "training_forecast_rows": len(train),
                "note": "Một giá trị ngày là tổng hợp ngày, không phải giao dịch nguyên thủy.",
            }
        )
        quality.append(
            {
                "scenario": scenario,
                "stage": "training months 3–15",
                "rows": len(train_period),
                "columns": len(train_period.columns),
                "missing_cells": int(train_period.isna().sum().sum()),
                "duplicate_period_keys": int(
                    train_period.duplicated(["household_id", "month"]).sum()
                ),
                "negative_daily_amounts": int((train_daily < 0).sum()),
                "zero_daily_amounts": int((train_daily == 0).sum()),
                "nonpositive_limits": int((train_period["limit"] <= 0).sum()),
                "nonpositive_totals": int((train_period.total <= 0).sum()),
                "invalid_cross_day": int((~train_period.cross_day.between(0, 30)).sum()),
                "over_limit_periods": int(train_period.over_limit.sum()),
                "spike_flag_periods": int(train_period.spike.sum()),
                "streak_flag_periods": int(train_period.streak.sum()),
                "daily_amount_p99": float(np.quantile(train_daily, 0.99)),
                "daily_amount_above_p99": int((train_daily > np.quantile(train_daily, 0.99)).sum()),
            }
        )
        observed_days = (train_daily > 0).sum(axis=2).reshape(-1)
        for name, values, unit in (
            ("daily_positive_amount", train_daily[train_daily > 0], "VND/day aggregate"),
            ("limit", train_period["limit"], "VND"),
            ("total", train_period.total, "VND"),
            ("positive_days_per_period", observed_days, "days"),
            ("total_to_limit", train_period.total / train_period["limit"], "ratio"),
            *[(f"cumulative_{day}", train_period[f"cumulative_{day}"], "VND") for day in CFG.marks],
        ):
            stats.append(describe(values, name, unit, scenario))
    write_csv(TABLES / "dataset_overview.csv", overview, list(overview[0]))
    write_csv(TABLES / "data_quality.csv", quality, list(quality[0]))
    write_csv(TABLES / "descriptive_statistics.csv", stats, list(stats[0]))
    split_rows = []
    for label, first, last, purpose in (
        ("train", 3, 15, "fit models and typical-ratio baseline"),
        ("validation", 16, 19, "select theta and calibrate intervals/probabilities"),
        ("test", 20, 23, "evaluate fixed candidates"),
    ):
        part = mark_tables["S0"].loc[mark_tables["S0"].month.between(first, last)]
        split_rows.append(
            {
                "split": label,
                "month_indices": f"{first}–{last}",
                "households": int(part.household_id.nunique()),
                "periods": int(part[["household_id", "month"]].drop_duplicates().shape[0]),
                "forecast_rows": len(part),
                "share_of_forecast_rows": len(part) / len(mark_tables["S0"]),
                "purpose": purpose,
            }
        )
    write_csv(TABLES / "data_split.csv", split_rows, list(split_rows[0]))
    scenario_rows = [
        {
            "scenario": name,
            "mechanism": ASSUMPTIONS[name],
            "sigma_values_in_E4": "0.08;0.12;0.18",
            "seed_range_in_E4": "200–219",
        }
        for name in SCENARIOS
    ]
    write_csv(TABLES / "scenario_configuration.csv", scenario_rows, list(scenario_rows[0]))
    feature_formulas = {
        "mark_day": "d",
        "linear_normalized": "(cumulative_d / d * 30) / limit",
        "previous_normalized": "previous_month / limit",
        "previous_three_normalized": "previous_three_mean / limit",
        "last_five_normalized": "((cumulative_d - cumulative_(d-5)) / 5 * 30) / limit",
        "cumulative_normalized": "cumulative_d / limit",
        "month_of_year": "month % 12 + 1",
    }
    feature_rows = [
        {
            "feature": name,
            "formula": feature_formulas[name],
            "type": "numeric",
            "unit": "day"
            if name == "mark_day"
            else "month index"
            if name == "month_of_year"
            else "ratio",
            "training_and_inference": "yes",
            "source": "src/ngansach/features.py:build_mark_table; app/domain/forecasting.py:checkpoint_features",
        }
        for name in FEATURES
    ]
    write_csv(TABLES / "feature_dictionary.csv", feature_rows, list(feature_rows[0]))
    model_rows = [
        {
            "model": "LR",
            "library": "scikit-learn",
            "parameters": "LinearRegression()",
            "source": "src/ngansach/models/registry.py:make_models",
        },
        {
            "model": "RF",
            "library": "scikit-learn",
            "parameters": "n_estimators=300; min_samples_leaf=5; random_state=seed; n_jobs=1",
            "source": "src/ngansach/models/registry.py:make_models",
        },
        {
            "model": "XGB",
            "library": "xgboost",
            "parameters": "n_estimators=500; max_depth=4; learning_rate=0.05; subsample=0.8; tree_method=hist; random_state=seed; n_jobs=1",
            "source": "src/ngansach/models/registry.py:make_models",
        },
        {
            "model": "linear",
            "library": "numpy/pandas",
            "parameters": "cumulative_d / d * 30",
            "source": "src/ngansach/models/baselines.py:linear_extrapolation",
        },
        {
            "model": "ratio",
            "library": "numpy/pandas",
            "parameters": "median cumulative/total fitted on train by checkpoint",
            "source": "src/ngansach/models/baselines.py:typical_ratio",
        },
    ]
    write_csv(TABLES / "model_configuration.csv", model_rows, list(model_rows[0]))

    def load(name: str) -> dict:
        return json.loads((ROOT / "artifacts/results" / name).read_text(encoding="utf-8"))

    e4 = load("e4_robustness.json")
    metrics = []
    for key, group in e4["summary"].items():
        scenario, sigma = key.split("|")
        for model in ("lr", "rf", "xgb"):
            for day in CFG.marks:
                value = group["wape"][model][str(day)]
                metrics.append(
                    {
                        "scenario": scenario,
                        "sigma": sigma,
                        "model": model,
                        "mark_day": day,
                        "wape_mean": value["mean"],
                        "wape_sd": value["std"],
                        "cost3_mean": group["cost3"][model]["mean"],
                        "cost3_sd": group["cost3"][model]["std"],
                        "source": "artifacts/results/e4_robustness.json:summary",
                    }
                )
    write_csv(TABLES / "model_metrics.csv", metrics, list(metrics[0]))
    seed_metrics = []
    policy_metrics = []
    for cell_path in e4["cells"]:
        cell = json.loads((ROOT / cell_path).read_text(encoding="utf-8"))
        if cell.get("status") != "COMPLETE":
            raise ValueError(f"E4 checkpoint is not complete: {cell_path}")
        for model in ("lr", "rf", "xgb"):
            for day in CFG.marks:
                seed_metrics.append(
                    {
                        "scenario": cell["scenario"],
                        "sigma": cell["sigma"],
                        "seed": cell["seed"],
                        "model": model,
                        "mark_day": day,
                        "wape": cell["wape"][model][str(day)],
                        "cost3": cell["cost3"][model],
                        "theta3": cell["theta3"][model],
                        "source": cell_path,
                    }
                )
            for k in (2, 3, 5):
                comparison = cell["policy_prob_vs_theta"][model][str(k)]
                policy_metrics.append(
                    {
                        "scenario": cell["scenario"],
                        "sigma": cell["sigma"],
                        "seed": cell["seed"],
                        "model": model,
                        "k": k,
                        "theta": comparison["theta"],
                        "p_star": comparison["p_star"],
                        "theta_cost": comparison["theta_cost"],
                        "probability_cost": comparison["probability_cost"],
                        "probability_minus_theta": comparison["difference"],
                        "ci95_household_low": comparison["ci95"][0],
                        "ci95_household_high": comparison["ci95"][1],
                        "source": cell_path,
                    }
                )
    write_csv(TABLES / "model_metrics_by_seed.csv", seed_metrics, list(seed_metrics[0]))
    write_csv(TABLES / "alert_policy_by_seed.csv", policy_metrics, list(policy_metrics[0]))
    berka = load("external_berka.json")
    berka_rows = []
    for margin, result in berka["margins"].items():
        for trial in ("T1", "T2"):
            for model in ("lr", "rf", "xgb"):
                berka_rows.append(
                    {
                        "margin": margin,
                        "trial": trial,
                        "model": model,
                        "test_periods": result["counts"]["test_periods"],
                        "test_accounts": result["counts"]["test_accounts"],
                        "wape10": result[trial]["wape"][model]["10"],
                        "wape20": result[trial]["wape"][model]["20"],
                        "cost3": result[trial]["alerts"]["3"][model]["cost"],
                        "source": f"artifacts/results/external_berka.json:margins.{margin}.{trial}",
                    }
                )
    write_csv(TABLES / "berka_results.csv", berka_rows, list(berka_rows[0]))
    experiment_rows = [
        {
            "id": "E1",
            "question": "A0/A1/A2 feature ablation",
            "status": "completed",
            "source": "e1_ablation.json; e1_multiseed.json",
        },
        {
            "id": "E2",
            "question": "S0–S3 scenario effects",
            "status": "completed",
            "source": "e2_scenarios.json",
        },
        {
            "id": "E3",
            "question": "probabilities and conformal coverage",
            "status": "completed",
            "source": "e3_probabilistic.json",
        },
        {
            "id": "E4",
            "question": "20 seeds × 3 sigmas × 4 scenarios",
            "status": f"{e4['status']} {e4['completed_cells']}/{e4['expected_cells']}",
            "source": "e4_robustness.json; p2c_seed_analysis.json",
        },
        {
            "id": "E5",
            "question": "active model and policy selection",
            "status": load("select_active.json")["status"],
            "source": "select_active.json",
        },
        {
            "id": "E6",
            "question": "normalized conformal on S0",
            "status": load("e6_normalized_conformal.json")["status"],
            "source": "e6_normalized_conformal.json",
        },
        {
            "id": "E7",
            "question": "coverage outside S0",
            "status": load("e7_outside_s0_coverage.json")["status"],
            "source": "e7_outside_s0_coverage.json",
        },
    ]
    write_csv(TABLES / "experiment_summary.csv", experiment_rows, list(experiment_rows[0]))
    frame_sample = frames["S0"].head(12).to_dict(orient="records")
    mark_sample = (
        mark_tables["S0"]
        .head(12)[["household_id", "month", "limit", "cumulative", *FEATURES, "total"]]
        .to_dict(orient="records")
    )
    write_csv(SAMPLES / "synthetic_periods_12.csv", frame_sample, list(frame_sample[0]))
    write_csv(SAMPLES / "synthetic_features_12.csv", mark_sample, list(mark_sample[0]))
    days_sample = [
        {
            "synthetic_household": 0,
            "month_index": 3,
            "day": day + 1,
            "daily_aggregate_vnd": int(data["S0"].daily[0, 3, day]),
        }
        for day in range(15)
    ]
    write_csv(SAMPLES / "synthetic_daily_15.csv", days_sample, list(days_sample[0]))
    draw_figures(data, frames, train_tables)
    draw_diagrams()
    hashes = {
        str(path.relative_to(ROOT)).replace("\\", "/"): hashlib.sha256(
            path.read_bytes()
        ).hexdigest()
        for path in (
            ROOT / "src/ngansach/config.py",
            ROOT / "src/ngansach/sim/generator.py",
            ROOT / "src/ngansach/sim/scenarios.py",
            ROOT / "src/ngansach/features.py",
        )
    }
    audit = {
        "schema_version": 1,
        "kind": "supplementary_post_hoc_eda_not_used_for_model_selection",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "seed": EDA_SEED,
        "config": asdict(CFG),
        "scope": "S0–S3; sigma=0.12; train months 3–15 unless explicitly labeled split comparison",
        "git_sha": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "source_sha256": hashes,
        "library_versions": {
            name: version(name)
            for name in ("numpy", "pandas", "matplotlib", "scikit-learn", "xgboost")
        },
        "overview": overview,
        "quality": quality,
        "descriptive_statistics": stats,
        "split": split_rows,
        "scenario_configuration": scenario_rows,
        "figure_scope": {
            "eda_01": "train",
            "eda_02": "train",
            "eda_03": "train",
            "eda_04": "train",
            "eda_05": "train",
            "eda_06": "train",
            "eda_07": "train",
            "eda_08": "train",
            "eda_09": "train",
            "eda_12": "post-hoc split description; no model changes",
        },
        "sources": {
            "e4": "artifacts/results/e4_robustness.json",
            "berka": "artifacts/results/external_berka.json",
        },
    }
    RESULT.write_text(json.dumps(audit, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    shutil.copyfile(RESULT, OUT / "EDA_AUDIT.json")
    shutil.copyfile(Path(__file__), OUT / "build_research_package.py")
    print(
        f"EDA_CREATED {RESULT.relative_to(ROOT)} scenarios={len(overview)} figures={len(list(FIGURES.glob('*.png')))} tables={len(list(TABLES.glob('*.csv')))}"
    )
    return 0


def draw_figures(data: dict, frames: dict, train_tables: dict) -> None:
    """Create train-only EDA plots and one explicitly retrospective split plot."""
    s0 = data["S0"]
    train_daily = s0.daily[:, 3:16, :]
    train_periods = {s: frames[s].loc[frames[s].month.between(3, 15)] for s in SCENARIOS}
    plt.figure(figsize=(8, 4.5))
    plt.hist(train_daily[train_daily > 0] / 1e6, bins=35, color="#3572a5")
    plt.xlabel("Tổng hợp chi theo ngày (triệu VND)")
    plt.ylabel("Số ngày có chi")
    plt.title("EDA-01 · S0 train · tổng hợp chi ngày")
    save_figure("eda_01_daily_amount.png")
    plt.figure(figsize=(8, 4.5))
    plt.boxplot(
        [train_periods[s].total / 1e6 for s in SCENARIOS], tick_labels=SCENARIOS, showfliers=False
    )
    plt.ylabel("Tổng chi tháng (triệu VND)")
    plt.title("EDA-02 · train · phân phối tổng chi theo kịch bản")
    save_figure("eda_02_total_by_scenario.png")
    plt.figure(figsize=(8, 4.5))
    plt.hist(train_periods["S0"]["limit"] / 1e6, bins=30, color="#539d78")
    plt.xlabel("Hạn mức (triệu VND)")
    plt.ylabel("Số kỳ")
    plt.title("EDA-03 · S0 train · hạn mức")
    save_figure("eda_03_limits.png")
    plt.figure(figsize=(8, 4.5))
    for scenario in SCENARIOS:
        values = data[scenario].daily[:, 3:16, :].cumsum(axis=2).mean(axis=(0, 1)) / 1e6
        plt.plot(np.arange(1, 31), values, label=scenario)
    plt.xlabel("Ngày trong tháng mô phỏng")
    plt.ylabel("Chi lũy kế trung bình (triệu VND)")
    plt.title("EDA-04 · train · nhịp chi lũy kế")
    plt.legend()
    save_figure("eda_04_cumulative.png")
    plt.figure(figsize=(8, 4.5))
    rates = [train_periods[s].over_limit.mean() for s in SCENARIOS]
    plt.bar(SCENARIOS, rates, color="#8b70ac")
    plt.ylabel("Tỷ lệ kỳ vượt")
    plt.ylim(0, max(rates) * 1.2)
    plt.title("EDA-05 · train · mục tiêu cảnh báo")
    save_figure("eda_05_over_rate.png")
    selected = train_tables["S0"].loc[train_tables["S0"].mark_day == 20]
    corr = selected[[*(name for name in FEATURES if name != "mark_day"), "total"]].corr(
        numeric_only=True
    )
    fig, ax = plt.subplots(figsize=(8, 6))
    image = ax.imshow(corr, cmap="coolwarm", vmin=-1, vmax=1)
    ax.set_xticks(range(len(corr)), labels=corr.columns, rotation=45, ha="right", fontsize=8)
    ax.set_yticks(range(len(corr)), labels=corr.index, fontsize=8)
    ax.set_title("EDA-06 · S0 train, ngày 20 · tương quan mô tả")
    fig.colorbar(image, ax=ax)
    save_figure("eda_06_feature_correlation.png")
    plt.figure(figsize=(8, 4.5))
    for scenario in SCENARIOS:
        daily_mean = data[scenario].daily[:, 3:16, :].mean(axis=(0, 1)) / 1e6
        plt.plot(np.arange(1, 31), daily_mean, label=scenario)
    plt.xlabel("Ngày trong tháng mô phỏng")
    plt.ylabel("Tổng hợp chi ngày trung bình (triệu VND)")
    plt.title("EDA-07 · train · nhịp chi theo ngày")
    plt.legend()
    save_figure("eda_07_day_pattern.png")
    plt.figure(figsize=(8, 4.5))
    plt.hist((train_daily > 0).sum(axis=2).ravel(), bins=np.arange(0, 32), color="#b08045")
    plt.xlabel("Số ngày có chi/kỳ (không phải số giao dịch)")
    plt.ylabel("Số kỳ")
    plt.title("EDA-08 · S0 train · mật độ ngày có chi")
    save_figure("eda_08_positive_days.png")
    plt.figure(figsize=(7, 5))
    x = train_periods["S0"]["limit"] / 1e6
    y = train_periods["S0"].total / 1e6
    plt.scatter(x, y, s=7, alpha=0.28)
    maximum = max(float(x.max()), float(y.max()))
    plt.plot([0, maximum], [0, maximum], "r--", label="Tổng chi = hạn mức")
    plt.xlabel("Hạn mức (triệu VND)")
    plt.ylabel("Tổng chi (triệu VND)")
    plt.title("EDA-09 · S0 train · hạn mức và tổng chi")
    plt.legend()
    save_figure("eda_09_limit_total.png")
    plt.figure(figsize=(8, 4.5))
    frame = frames["S0"]
    for label, start, end in (("train", 3, 15), ("validation", 16, 19), ("test", 20, 23)):
        series = frame.loc[frame.month.between(start, end), "total"] / 1e6
        plt.hist(series, bins=30, density=True, histtype="step", linewidth=1.8, label=label)
    plt.xlabel("Tổng chi tháng (triệu VND)")
    plt.ylabel("Mật độ")
    plt.title("EDA-12 · hậu nghiệm · so sánh tập; không dùng để chọn mô hình")
    plt.legend()
    save_figure("eda_12_split_posthoc.png")


def draw_diagrams() -> None:
    """Draw five technical process diagrams whose labels map to code modules."""
    diagrams = {
        "diagram_01_synthetic_generation.png": (
            "Bộ sinh dữ liệu mô phỏng",
            [
                "SimConfig + seed",
                "Lognormal cơ sở, mùa vụ, xu hướng, nhiễu",
                "30 tổng hợp chi ngày; spike/streak; làm tròn",
                "S0 giữ nguyên; S1–S3 tác động dòng ngày",
                "Tổng chi, hạn mức, lịch sử, mốc 5/10/15/20/25/30",
            ],
        ),
        "diagram_02_preprocessing_features.png": (
            "Tổng hợp và xây dựng đặc trưng",
            [
                "Bảng kỳ: hộ × tháng, daily/cumulative",
                "Chọn mốc d = 10/15/20/25",
                "Cộng dồn đến d; 5 ngày cuối; lịch sử tháng trước",
                "Chuẩn hóa theo hạn mức hoặc trung bình 3 tháng",
                "7 đặc trưng; đích = tổng chi / mẫu số",
            ],
        ),
        "diagram_03_temporal_split.png": (
            "Chia dữ liệu theo thời gian",
            [
                "24 tháng sinh; 3 tháng đầu chỉ tạo lịch sử",
                "Train: tháng 3–15; 13 tháng/hộ",
                "Validation: tháng 16–19; 4 tháng/hộ",
                "Test: tháng 20–23; 4 tháng/hộ",
            ],
        ),
        "diagram_04_model_evaluation.png": (
            "Huấn luyện và đánh giá mô hình",
            [
                "Train: fit LR, RF, XGB; hệ số quy tắc tỷ lệ",
                "Validation: chọn θ, hiệu chuẩn xác suất/khoảng",
                "Test: WAPE, MAE, chi phí, CI theo hộ",
                "E4: 20 seed × 3 σ × S0–S3",
                "Chọn LR theo quyết định 005; θ theo 006",
            ],
        ),
        "diagram_05_forecast_warning.png": (
            "Từ dự báo đến quyết định",
            [
                "Giao dịch hiển thị tại mốc (txn_date, entered_day ≤ d)",
                "7 đặc trưng → mô hình LR đã lưu",
                "Dự báo điểm + khoảng 80/90% + xác suất vượt",
                "Dự báo ≥ θ × hạn mức → cảnh báo có giải thích",
                "Người dùng quyết định; đóng kỳ; đối chiếu",
            ],
        ),
    }
    for filename, (title, labels) in diagrams.items():
        box_diagram(filename, title, labels)


if __name__ == "__main__":
    raise SystemExit(main())
