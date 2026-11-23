"""Locked P2c diagnostics use seed bootstrap and validation-only interval fitting."""

import json

import numpy as np
import pytest

from experiments import e6_normalized_conformal as e6
from experiments import p2c_seed_analysis as seed_analysis
from experiments.e6_normalized_conformal import EPSILON_VND, normalized_interval
from experiments.p2c_seed_analysis import seed_statistics


def test_seed_sign_test_is_exact_and_repeatable():
    values = [-0.1] * 20
    first = seed_statistics(values, "e1|A1|lr|wape|20")
    second = seed_statistics(values, "e1|A1|lr|wape|20")
    assert first == second
    assert first["seed_wins"] == 20 and first["seed_ties"] == 0
    assert first["sign_test_p_two_sided"] == 2 / (2**20)
    np.testing.assert_allclose(first["ci95_seed_bootstrap"], [-0.1, -0.1])


def test_br06_normalized_interval_uses_validation_and_clamps_scale():
    validation_point = np.array([1_000_000, 2_000_000, 3_000_000, 4_000_000], dtype=float)
    validation_total = validation_point + np.array([1000, -1000, 2000, -2000])
    test_point = np.array([500_000, 5_000_000], dtype=float)
    bounds, fitted = normalized_interval(validation_point, validation_total, test_point, 0.9)
    assert bounds.shape == (2, 2)
    assert np.all(bounds[:, 0] <= test_point)
    assert np.all(bounds[:, 1] >= test_point)
    assert fitted["epsilon_vnd"] == EPSILON_VND
    assert fitted["validation_n"] == 4


def test_p2c_analyses_refuse_incomplete_e4(tmp_path, monkeypatch):
    (tmp_path / "e1_multiseed.json").write_text(
        json.dumps({"grid": "full", "status": "COMPLETE", "completed_seeds": 20}),
        encoding="utf-8",
    )
    quick = {"grid": "quick", "status": "COMPLETE", "completed_cells": 18}
    (tmp_path / "e4_robustness.json").write_text(json.dumps(quick), encoding="utf-8")
    monkeypatch.setattr(seed_analysis, "RESULTS", tmp_path)
    monkeypatch.setattr(e6, "ROBUSTNESS", tmp_path / "e4_robustness.json")
    with pytest.raises(ValueError, match="E4 full"):
        seed_analysis.run()
    with pytest.raises(ValueError, match="full E4"):
        e6.run_seed(200)
