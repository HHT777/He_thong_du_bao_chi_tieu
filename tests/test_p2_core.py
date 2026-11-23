"""Fast invariants for P2 scenarios, checkpoints, and forecast contract."""

import json

import joblib
import numpy as np
import pandas as pd
import pytest
from sklearn.linear_model import LinearRegression

from ngansach.config import SimConfig
from ngansach.features import FEATURES, build_mark_table
from ngansach.forecast_service import predict
from ngansach.sim.generator import generate_with_daily
from ngansach.sim.scenarios import generate_scenario


def test_s0_matches_p1_exactly():
    cfg = SimConfig(n_households=8, n_months=24)
    frame, daily = generate_with_daily(cfg)
    scenario = generate_scenario(cfg, "S0")
    pd.testing.assert_frame_equal(scenario.frame, frame, check_exact=True)
    np.testing.assert_array_equal(scenario.daily, daily)


def test_s1_preserves_monthly_totals_and_changes_timing():
    cfg = SimConfig(n_households=8, n_months=24)
    original = generate_scenario(cfg, "S0")
    changed = generate_scenario(cfg, "S1")
    np.testing.assert_array_equal(original.daily.sum(axis=2), changed.daily.sum(axis=2))
    assert np.any(original.daily != changed.daily)


def test_s2_preserves_old_limits_and_prechange_months():
    cfg = SimConfig(n_households=8, n_months=24)
    original = generate_scenario(cfg, "S0")
    changed = generate_scenario(cfg, "S2")
    np.testing.assert_array_equal(original.daily[:, :18], changed.daily[:, :18])
    pd.testing.assert_series_equal(original.frame["limit"], changed.frame["limit"])
    assert np.any(original.daily[:, 18:] != changed.daily[:, 18:])


def test_s3_adds_shocks_without_reducing_daily_amounts():
    cfg = SimConfig(n_households=30, n_months=24)
    original = generate_scenario(cfg, "S0")
    changed = generate_scenario(cfg, "S3")
    assert np.all(changed.daily >= original.daily)
    assert np.any(changed.daily > original.daily)


def test_avg3_features_do_not_depend_on_limit():
    cfg = SimConfig(n_households=8, n_months=24)
    frame = generate_scenario(cfg, "S0").frame
    changed = frame.copy()
    changed["limit"] *= 2
    first = build_mark_table(frame, normalize_by="avg3")
    second = build_mark_table(changed, normalize_by="avg3")
    pd.testing.assert_frame_equal(first[list(FEATURES)], second[list(FEATURES)])


def test_br12_forecast_contract_rejects_future_entries(tmp_path):
    x = pd.DataFrame(np.zeros((2, len(FEATURES))), columns=FEATURES)
    model = LinearRegression().fit(x.assign(mark_day=[10, 20]), [1.0, 1.1])
    model_path = tmp_path / "active.joblib"
    metadata_path = tmp_path / "active.json"
    joblib.dump(model, model_path)
    metadata_path.write_text(
        json.dumps(
            {
                "method": "lr",
                "marks": [10, 20],
                "residuals_vnd": {"10": [-1000, 1000], "20": [-1000, 1000]},
                "quantiles_vnd": {"10": {"80": 1000, "90": 1000}, "20": {"80": 1000, "90": 1000}},
            }
        ),
        encoding="utf-8",
    )
    values = {name: 0.0 for name in FEATURES if name != "mark_day"}
    values.update({"limit": 10_000_000, "last_transaction_day": 10, "last_entry_day": 10})
    result = predict(values, 10, model_path=model_path, metadata_path=metadata_path)
    assert set(result) == {
        "point",
        "lo80",
        "hi80",
        "lo90",
        "hi90",
        "p_exceed",
        "method",
        "confidence",
        "contributions",
    }
    assert isinstance(result["point"], int)
    assert result["method"] == "lr" and result["contributions"]
    assert 0 <= result["p_exceed"] <= 1
    with pytest.raises(ValueError):
        predict(
            values | {"last_entry_day": 11}, 10, model_path=model_path, metadata_path=metadata_path
        )
    calibrated = json.loads(metadata_path.read_text(encoding="utf-8"))
    calibrated["interval_method"] = "normalized"
    calibrated["normalized_intervals"] = {
        "10": {
            "scale_intercept_vnd": 2000,
            "scale_slope": 0,
            "epsilon_vnd": 50_000,
            "quantiles": {"80": 0.1, "90": 0.2},
        }
    }
    metadata_path.write_text(json.dumps(calibrated), encoding="utf-8")
    normalized_result = predict(values, 10, model_path=model_path, metadata_path=metadata_path)
    assert normalized_result["hi80"] - normalized_result["point"] == 5000
    assert normalized_result["hi90"] - normalized_result["point"] == 10_000


def test_e4_checkpoint_skips_completed_matching_cell(tmp_path, monkeypatch):
    from experiments import e4_robustness as e4

    monkeypatch.setattr(e4, "CELLS", tmp_path)
    config = e4._cell_config(200, 0.12, "S0")
    saved = {
        "schema_version": e4.SCHEMA_VERSION,
        "status": "COMPLETE",
        "config_hash": e4._config_hash(config),
        "seconds": 15.0,
        "seed": 200,
        "sigma": 0.12,
        "scenario": "S0",
    }
    e4._cell_path(200, 0.12, "S0").write_text(json.dumps(saved), encoding="utf-8")
    returned, skipped = e4.run_cell(200, 0.12, "S0")
    assert skipped and returned == saved
    assert len(e4.grid(False)) == 240 and len(e4.grid(True)) == 18


def test_e5_selector_prefers_simpler_within_paired_se():
    from experiments.select_active import choose_model

    cells = [
        {"cost3": {"lr": 0.20, "rf": 0.18, "xgb": 0.23}},
        {"cost3": {"lr": 0.20, "rf": 0.21, "xgb": 0.23}},
        {"cost3": {"lr": 0.20, "rf": 0.19, "xgb": 0.23}},
    ]
    choice = choose_model(cells)
    assert choice["minimum_mean"] == "rf"
    assert choice["selected"] == "lr"


def test_e5_refuses_quick_grid(tmp_path, monkeypatch):
    from experiments import select_active as e5

    robustness = tmp_path / "e4_robustness.json"
    result_path = tmp_path / "select_active.json"
    robustness.write_text(
        json.dumps({"grid": "quick", "status": "COMPLETE", "completed_cells": 18}),
        encoding="utf-8",
    )
    monkeypatch.setattr(e5, "ROBUSTNESS", robustness)
    monkeypatch.setattr(e5, "RESULT", result_path)
    result = e5.select()
    assert result["status"] == "WAITING_FULL_E4"
    assert result["recommended_alert_policy"] == "theta"
    assert json.loads(result_path.read_text(encoding="utf-8"))["status"] == "WAITING_FULL_E4"
