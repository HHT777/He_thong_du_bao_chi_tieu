"""Slow parity against executable notebook cells and the pinned-environment baseline."""

import json
from pathlib import Path

import numpy as np
import pytest

from ngansach.config import SimConfig
from ngansach.evaluation.metrics import wape
from ngansach.experiment import evaluate_rq2, run_experiment
from scripts.diagnose_p1_drift import DATA_COLUMNS, METHOD_COLUMNS, notebook_namespace


ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.slow
def test_parity_notebook() -> None:
    namespace = notebook_namespace(1)
    assert callable(namespace["display"])
    frame, train, validation, test = run_experiment(SimConfig())
    for english, vietnamese in DATA_COLUMNS.items():
        np.testing.assert_array_equal(
            frame[english].to_numpy(), namespace["df"][vietnamese].to_numpy()
        )
    for port, original in zip(
        (train, validation, test), (namespace["tr"], namespace["va"], namespace["te"])
    ):
        for english, vietnamese in METHOD_COLUMNS.items():
            np.testing.assert_allclose(
                port[english].to_numpy(), original[vietnamese].to_numpy(), rtol=0, atol=1e-9
            )


@pytest.mark.slow
def test_env_baseline_strict() -> None:
    baseline = json.loads(
        (ROOT / "artifacts/results/reproduction.json").read_text(encoding="utf-8")
    )
    assert baseline["status"] == "PASS_WITH_ENV_DRIFT"
    assert baseline["scope"] == "full"
    expected = baseline["env_baseline"]
    _, _, validation, test = run_experiment(SimConfig())
    alerts = evaluate_rq2(validation, test, 3)
    for method, reference in expected["wape"].items():
        for day, value in zip(SimConfig().marks, reference):
            rows = test[test.mark_day == day]
            assert abs(wape(rows[method], rows.total) - value) <= 1e-6
    for method, reference in expected["k3"].items():
        actual = alerts[method]
        assert actual["false_alarms"] == reference["false_alarms"]
        assert actual["misses"] == reference["misses"]


@pytest.mark.slow
def test_sensitivity_five_seeds_with_locked_tolerances() -> None:
    """Recompute all five source seeds and compare both source and environment baselines."""
    golden = json.loads((ROOT / "tests/golden/legacy_expected.json").read_text(encoding="utf-8"))
    baseline = json.loads(
        (ROOT / "artifacts/results/reproduction.json").read_text(encoding="utf-8")
    )
    expected_rows = baseline["env_baseline"]["sensitivity"]["observations"]
    assert len(expected_rows) == 5
    observed = []
    for seed, expected_row in zip(range(100, 105), expected_rows):
        assert expected_row["seed"] == seed
        _, _, validation, test = run_experiment(SimConfig(seed=seed))
        day20 = test[test.mark_day == 20]
        alerts = evaluate_rq2(validation, test, 3)
        row = {
            "wape20": {method: wape(day20[method], day20.total) for method in ("lr", "rf", "xgb")},
            "cost3": {method: alerts[method]["cost"] for method in ("lr", "rf", "xgb")},
        }
        for metric, methods in row.items():
            for method, value in methods.items():
                assert abs(value - expected_row[metric][method]) <= 1e-6
        observed.append(row)
    for metric, methods in golden["sensitivity_sigma_012_mean"].items():
        for method, source_value in methods.items():
            mean = sum(row[metric][method] for row in observed) / len(observed)
            if method == "lr":
                assert float(np.round(mean, 3)) == source_value
            else:
                tolerance = (
                    golden["tolerance"]["rf_xgb_wape"]
                    if metric == "wape20"
                    else golden["tolerance"]["rf_xgb_cost"]
                )
                assert abs(mean - source_value) <= tolerance
