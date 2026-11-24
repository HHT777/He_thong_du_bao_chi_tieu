"""D1: compare the P1 port with the source notebook in one Python environment."""

import argparse
import contextlib
import hashlib
import io
import json
import os
import sys
import tempfile
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")

from ngansach.cli import compare, compare_published, git_sha, library_versions  # noqa: E402
from ngansach.config import SimConfig  # noqa: E402
from ngansach.evaluation.alerts import evaluate_alerts, tune_theta  # noqa: E402
from ngansach.experiment import alert_arrays, evaluate_rq2, train_and_predict  # noqa: E402
from ngansach.features import FEATURES, build_mark_table  # noqa: E402
from ngansach.models.baselines import typical_ratio  # noqa: E402
from ngansach.models.registry import make_models  # noqa: E402
from ngansach.sim.generator import generate  # noqa: E402
from ngansach.splits import temporal_split  # noqa: E402


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = ROOT / "legacy" / "thuc_nghiem_du_bao_ngan_sach.ipynb"
OUTPUT = ROOT / "artifacts" / "results" / "p1_drift_diagnosis.json"
MARKS = (10, 15, 20, 25)
METHOD_COLUMNS = {"lr": "lr", "rf": "rf", "xgb": "xgb", "linear": "tuyen_tinh", "ratio": "ty_le"}
FEATURE_COLUMNS = {
    "mark_day": "ngay_moc",
    "linear_normalized": "tuyen_tinh_tren_han_muc",
    "previous_normalized": "thang_truoc_tren_han_muc",
    "previous_three_normalized": "tb3_tren_han_muc",
    "last_five_normalized": "toc_do_5_ngay_tren_han_muc",
    "cumulative_normalized": "luy_ke_tren_han_muc",
    "month_of_year": "thang_trong_nam",
}
DATA_COLUMNS = {
    "household_id": "ma_ho",
    "month": "thang",
    "limit": "han_muc",
    "total": "tong_chi",
    "over_limit": "vuot",
    "cross_day": "ngay_vuot",
    "spike": "dot_bien",
    "streak": "chuoi_cao",
    "previous_month": "chi_thang_truoc",
    "previous_three_mean": "chi_tb_3_thang",
    "month_of_year": "thang_trong_nam",
    **{f"cumulative_{day}": f"luy_ke_{day}" for day in (5, 10, 15, 20, 25, 30)},
}


def notebook_namespace(n_jobs: int) -> dict[str, object]:
    """Execute original code cells in a temporary directory without editing legacy files."""
    cells = json.loads(NOTEBOOK.read_text(encoding="utf-8"))["cells"]
    namespace: dict[str, object] = {"display": lambda *a, **k: None}
    old_cwd = Path.cwd()
    with tempfile.TemporaryDirectory(prefix="p1_notebook_") as temporary:
        try:
            os.chdir(temporary)
            with contextlib.redirect_stdout(io.StringIO()):
                for index in (2, 4, 6, 8, 10, 12, 15):
                    source = "".join(cells[index]["source"])
                    if index == 10 and n_jobs != -1:
                        source = source.replace("n_jobs=-1", f"n_jobs={n_jobs}")
                    exec(compile(source, f"notebook-cell-{index}", "exec"), namespace)
        finally:
            os.chdir(old_cwd)
    return namespace


def array_difference(
    left: np.ndarray, right: np.ndarray, threshold: float = 1e-9
) -> dict[str, object]:
    """Record maximum absolute and relative differences for aligned numeric arrays."""
    if left.shape != right.shape:
        return {
            "shape_left": list(left.shape),
            "shape_right": list(right.shape),
            "shape_equal": False,
        }
    difference = np.abs(left.astype(float) - right.astype(float))
    relative = difference / np.maximum(1, np.abs(right.astype(float)))
    return {
        "shape_equal": True,
        "max_abs_delta": float(difference.max()) if difference.size else 0.0,
        "max_relative_delta": float(relative.max()) if relative.size else 0.0,
        "rows_delta_gt_1e_9": int(np.count_nonzero(difference > threshold)),
        "exact": bool(np.array_equal(left, right)),
    }


def false_alarm_ids(table: pd.DataFrame, method: str, theta: float) -> list[list[int]]:
    """Return household and month IDs for non-over periods with an alert."""
    ordered = table.sort_values(["household_id", "month", "mark_day"])
    triggered = (
        ordered[method].to_numpy().reshape(-1, len(MARKS))
        >= theta * ordered["limit"].to_numpy()[:: len(MARKS), None]
    )
    periods = ordered.iloc[:: len(MARKS)]
    mask = (periods.cross_day.to_numpy() == 0) & triggered.any(1)
    return periods.loc[mask, ["household_id", "month"]].astype(int).values.tolist()


def predict_with_threads(
    train: pd.DataFrame, validation: pd.DataFrame, test: pd.DataFrame, threads: int, seed: int
) -> dict[str, object]:
    """Refit only XGBoost with a computational thread count, keeping model settings."""
    model = make_models(seed)["xgb"]
    model.set_params(n_jobs=threads)
    model.fit(train[list(FEATURES)], train.total / train["limit"])
    val_forecasts = model.predict(validation[list(FEATURES)]) * validation["limit"]
    test_forecasts = model.predict(test[list(FEATURES)]) * test["limit"]
    val_copy = validation.assign(xgb=val_forecasts)
    test_copy = test.assign(xgb=test_forecasts)
    val_array, val_limits, val_cross = alert_arrays(val_copy, "xgb")
    test_array, test_limits, test_cross = alert_arrays(test_copy, "xgb")
    theta = tune_theta(val_array, val_limits, val_cross, 3)
    score = evaluate_alerts(test_array, test_limits, test_cross, theta, 3)
    return {"n_jobs": threads, "theta": theta, **score}


def noise_sensitivity(validation: pd.DataFrame, test: pd.DataFrame) -> dict[str, object]:
    """Perturb validation and test forecasts by relative Gaussian noise 20 times."""
    val_forecasts, val_limits, val_cross = alert_arrays(validation, "xgb")
    test_forecasts, test_limits, test_cross = alert_arrays(test, "xgb")
    rng = np.random.default_rng(1)
    observations = []
    for _ in range(20):
        noisy_val = val_forecasts * (1 + rng.normal(0, 1e-6, val_forecasts.shape))
        noisy_test = test_forecasts * (1 + rng.normal(0, 1e-6, test_forecasts.shape))
        theta = tune_theta(noisy_val, val_limits, val_cross, 3)
        score = evaluate_alerts(noisy_test, test_limits, test_cross, theta, 3)
        observations.append(
            {"theta": theta, "false_alarms": score["false_alarms"], "misses": score["misses"]}
        )
    return {
        "relative_noise_std": 1e-6,
        "seed": 1,
        "runs": observations,
        "range": {
            key: [min(row[key] for row in observations), max(row[key] for row in observations)]
            for key in ("theta", "false_alarms", "misses")
        },
    }


def diagnose(requested_n_jobs: int) -> dict[str, object]:
    """Complete D1, including intermediate arrays, score parity, and sensitivity."""
    used_n_jobs = requested_n_jobs
    fallback_reason = None
    try:
        notebook = notebook_namespace(used_n_jobs)
    except PermissionError as error:
        if used_n_jobs == 1:
            raise
        used_n_jobs = 1
        fallback_reason = f"PermissionError: {error}; notebook source string used n_jobs=1 on retry"
        notebook = notebook_namespace(used_n_jobs)

    cfg = SimConfig()
    golden = json.loads((ROOT / "tests/golden/legacy_expected.json").read_text(encoding="utf-8"))
    port_frame = generate(cfg)
    port_table = build_mark_table(port_frame)
    port_train, port_validation, port_test = temporal_split(port_table)
    notebook_data = notebook["df"]
    notebook_table = notebook["T"]
    notebook_partitions = (notebook["tr"], notebook["va"], notebook["te"])
    data_columns = {
        left: array_difference(port_frame[left].to_numpy(), notebook_data[right].to_numpy())
        for left, right in DATA_COLUMNS.items()
    }
    table_features = {
        left: array_difference(port_table[left].to_numpy(), notebook_table[right].to_numpy())
        for left, right in FEATURE_COLUMNS.items()
    }
    feature_partitions = {}
    split_ids = {}
    for name, port, source in zip(
        ("train", "validation", "test"),
        (port_train, port_validation, port_test),
        notebook_partitions,
    ):
        feature_partitions[name] = {
            left: array_difference(port[left].to_numpy(), source[right].to_numpy())
            for left, right in FEATURE_COLUMNS.items()
        }
        split_ids[name] = {
            "rows_port": len(port),
            "rows_notebook": len(source),
            "same_ids": bool(
                np.array_equal(
                    port[["household_id", "month", "mark_day"]].to_numpy(),
                    source[["ma_ho", "thang", "ngay_moc"]].to_numpy(),
                )
            ),
        }
    notebook_ratios = {
        day: float(
            np.median(
                notebook["tr"][notebook["tr"].ngay_moc == day].luy_ke
                / notebook["tr"][notebook["tr"].ngay_moc == day].tong_chi
            )
        )
        for day in MARKS
    }
    ratios = typical_ratio(port_train, MARKS)
    ratio_diff = {
        str(day): array_difference(np.asarray([ratios[day]]), np.asarray([notebook_ratios[day]]))
        for day in MARKS
    }
    trained_port, val_port, test_port, _ = train_and_predict(port_frame, cfg)
    prediction_diff = {
        name: {
            method: array_difference(port[method].to_numpy(), source[source_method].to_numpy())
            for method, source_method in METHOD_COLUMNS.items()
        }
        for name, port, source in zip(
            ("train", "validation", "test"),
            (trained_port, val_port, test_port),
            notebook_partitions,
        )
    }
    port_scores = evaluate_rq2(val_port, test_port, 3)
    notebook_scores = notebook["kq_rq2"][3]
    source_names = notebook["TEN"]
    score_diff = {
        method: {
            "theta": array_difference(
                np.asarray([port_scores[method]["theta"]]),
                np.asarray([notebook_scores.loc[source_names[METHOD_COLUMNS[method]], "theta"]]),
            ),
            "false_alarms": [
                port_scores[method]["false_alarms"],
                int(notebook_scores.loc[source_names[METHOD_COLUMNS[method]], "bao_sai"]),
            ],
            "misses": [
                port_scores[method]["misses"],
                int(notebook_scores.loc[source_names[METHOD_COLUMNS[method]], "bo_sot"]),
            ],
            "cost": array_difference(
                np.asarray([port_scores[method]["cost"]]),
                np.asarray([notebook_scores.loc[source_names[METHOD_COLUMNS[method]], "chi_phi"]]),
            ),
        }
        for method in ("lr", "rf", "xgb", "linear", "ratio")
    }
    notebook_vs_legacy = {}
    for method, source_method in METHOD_COLUMNS.items():
        source_column = source_names[source_method]
        for index, day in enumerate(MARKS):
            rows = notebook["te"][notebook["te"].ngay_moc == day]
            actual = float(np.abs(rows[source_method] - rows.tong_chi).sum() / rows.tong_chi.sum())
            expected = golden["wape_percent"][method][index]
            notebook_vs_legacy[f"wape_{method}_{day}"] = (
                compare(expected / 100, actual, golden["tolerance"]["rf_xgb_wape"])
                if method in ("rf", "xgb")
                else compare_published(expected, actual * 100, 1)
            )
        for index, k in enumerate((2, 3, 5)):
            actual = float(notebook["kq_rq2"][k].loc[source_column, "chi_phi"])
            expected = golden["cost"][method][index]
            notebook_vs_legacy[f"cost_{method}_{k}"] = (
                compare(expected, actual, golden["tolerance"]["rf_xgb_cost"])
                if method in ("rf", "xgb")
                else compare_published(expected, actual, 3)
            )
    for method, reference in golden["k3"].items():
        label = (
            "Không bao giờ cảnh báo"
            if method == "never"
            else "Luôn cảnh báo ở ngày 10"
            if method == "always"
            else source_names[METHOD_COLUMNS[method]]
        )
        source_row = notebook_scores.loc[label]
        source_fields = {
            "theta": "theta",
            "recall": "bat_dung",
            "false_alarm_rate": "ty_le_bao_sai",
            "lead_days": "do_som",
            "false_alarms": "bao_sai",
            "misses": "bo_sot",
        }
        for field, expected in reference.items():
            value = source_row[source_fields[field]]
            actual = (
                None
                if pd.isna(value)
                else int(value)
                if field in ("false_alarms", "misses")
                else float(value)
            )
            if method in ("rf", "xgb"):
                tolerance = (
                    golden["tolerance"]["rf_xgb_theta"]
                    if field == "theta"
                    else golden["tolerance"]["rf_xgb_counts"]
                )
                comparison = compare(expected, actual, tolerance)
            elif field in ("recall", "false_alarm_rate", "lead_days") and expected is not None:
                comparison = compare_published(expected, actual, 3)
            else:
                comparison = compare(expected, actual)
            notebook_vs_legacy[f"k3_{method}_{field}"] = comparison
    threaded = []
    for threads in (1, 2, 4):
        try:
            threaded.append(
                predict_with_threads(trained_port, val_port, test_port, threads, cfg.seed)
            )
        except (OSError, PermissionError) as error:
            threaded.append({"n_jobs": threads, "error": str(error)})
    noise = noise_sensitivity(val_port, test_port)
    xgb_ids = false_alarm_ids(test_port, "xgb", port_scores["xgb"]["theta"])
    ratio_ids = false_alarm_ids(test_port, "ratio", port_scores["ratio"]["theta"])
    xgb_set = {tuple(value) for value in xgb_ids}
    ratio_set = {tuple(value) for value in ratio_ids}
    source_xgb = notebook_scores.loc[source_names["xgb"]]
    source_ratio = notebook_scores.loc[source_names[METHOD_COLUMNS["ratio"]]]
    result = {
        "git_sha": git_sha(),
        "python_version": sys.version.split()[0],
        "library_versions": library_versions(),
        "notebook_sha256": hashlib.sha256(NOTEBOOK.read_bytes()).hexdigest(),
        "requested_n_jobs": requested_n_jobs,
        "used_n_jobs": used_n_jobs,
        "fallback_reason": fallback_reason,
        "notebook_execution": {
            "cells": [2, 4, 6, 8, 10, 12, 15],
            "display_stub": True,
            "temporary_directory": True,
            "matplotlib_backend": "Agg",
            "legacy_opened_read_only": True,
        },
        "data_columns": data_columns,
        "table_features": table_features,
        "split_ids": split_ids,
        "feature_columns": feature_partitions,
        "typical_ratios": ratio_diff,
        "prediction_delta": prediction_diff,
        "score_delta": score_diff,
        "notebook_vs_legacy": notebook_vs_legacy,
        "threads_k3_xgb": threaded,
        "noise_k3_xgb": noise,
        "false_alarm_sets_k3": {
            "legacy_reference": {
                "xgb_count": golden["k3"]["xgb"]["false_alarms"],
                "ratio_count": golden["k3"]["ratio"]["false_alarms"],
                "row_ids_available": False,
                "conclusion": "Only counts are preserved; exact set equality cannot be determined",
            },
            "notebook_same_venv": {
                "xgb_count": int(source_xgb["bao_sai"]),
                "ratio_count": int(source_ratio["bao_sai"]),
            },
            "port": {
                "xgb_count": len(xgb_set),
                "ratio_count": len(ratio_set),
                "intersection": len(xgb_set & ratio_set),
                "same_ids": xgb_set == ratio_set,
                "xgb_ids": xgb_ids,
                "ratio_ids": ratio_ids,
            },
        },
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(
        json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    return result


def main() -> int:
    """Parse the resource setting, run D1, and print a compact comparison."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Chẩn đoán trôi kết quả P1")
    parser.add_argument("--n-jobs", type=int, default=1)
    arguments = parser.parse_args()
    result = diagnose(arguments.n_jobs)
    print(f"Notebook n_jobs={result['used_n_jobs']}; fallback={result['fallback_reason']}")
    for name, methods in result["prediction_delta"].items():
        for method, delta in methods.items():
            print(
                f"{name} {method}: max|Δ|={delta['max_abs_delta']:.12g}, rows>1e-9={delta['rows_delta_gt_1e_9']}"
            )
    print(f"D1 JSON: {OUTPUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
