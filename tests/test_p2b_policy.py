"""P2b policy comparisons preserve validation-only calibration and alert scoring."""

import json

import numpy as np
import pandas as pd

from experiments.select_active import choose_alert_policy
from ngansach.evaluation.alerts import evaluate_alerts
from ngansach.evaluation.policy import period_losses, residual_policy


def test_br06_residual_probability_ignores_test_outcomes():
    validation = pd.DataFrame(
        {
            "mark_day": [10, 10, 20, 20],
            "lr": [80.0, 120.0, 80.0, 120.0],
            "total": [90.0, 110.0, 95.0, 105.0],
            "limit": [100.0] * 4,
        }
    )
    test = validation.copy()
    first = residual_policy(validation, test, "lr", (10, 20))["test_probability"]
    changed = test.assign(total=[1.0, 999.0, 1.0, 999.0])
    second = residual_policy(validation, changed, "lr", (10, 20))["test_probability"]
    np.testing.assert_array_equal(first, second)


def test_br11_period_losses_match_notebook_cost():
    forecasts = np.array([[0.8, 1.1, 1.2, 1.3], [0.9, 0.9, 0.9, 0.9]])
    limits = np.ones(2)
    cross = np.array([22, 0])
    for k in (2, 3, 5):
        losses = period_losses(forecasts, limits, cross, 1.0, k, (10, 15, 20, 25))
        score = evaluate_alerts(forecasts, limits, cross, 1.0, k)
        assert losses.mean() == score["cost"]


def test_br11_policy_selection_requires_all_locked_conditions():
    summary = {}
    for scenario in ("S0", "S1", "S2", "S3"):
        for sigma in (0.08, 0.12, 0.18):
            summary[f"{scenario}|{sigma:.2f}"] = {
                "policy_prob_vs_theta": {
                    "lr": {"3": {"ci95": [-0.03, -0.01], "mean_difference": -0.02, "n_seeds": 20}}
                }
            }
    result = choose_alert_policy({"summary": summary}, "lr")
    assert result["recommended"] == "probability"
    summary["S1|0.08"]["policy_prob_vs_theta"]["lr"]["3"]["ci95"] = [-0.01, 0.01]
    summary["S1|0.12"]["policy_prob_vs_theta"]["lr"]["3"]["ci95"] = [-0.01, 0.01]
    assert choose_alert_policy({"summary": summary}, "lr")["recommended"] == "theta"
    summary["S1|0.08"]["policy_prob_vs_theta"]["lr"]["3"]["ci95"] = [-0.03, -0.01]
    summary["S1|0.12"]["policy_prob_vs_theta"]["lr"]["3"]["ci95"] = [-0.03, -0.01]
    summary["S3|0.18"]["policy_prob_vs_theta"]["lr"]["3"]["ci95"] = [0.01, 0.03]
    assert choose_alert_policy({"summary": summary}, "lr")["recommended"] == "theta"


def test_e1_seed_checkpoint_skips_matching_result(tmp_path, monkeypatch):
    from experiments import e1_multiseed as e1

    monkeypatch.setattr(e1, "CELLS", tmp_path)
    config = e1._config(200)
    saved = {
        "schema_version": e1.SCHEMA_VERSION,
        "status": "COMPLETE",
        "config_hash": e1._hash(config),
        "seconds": 33.0,
        "seed": 200,
    }
    (tmp_path / "seed200.json").write_text(json.dumps(saved), encoding="utf-8")
    result, skipped = e1.run_seed(200)
    assert skipped and result == saved
