"""Small, deterministic research pipeline contracts for CI line coverage."""

import numpy as np

from ngansach import cli
from ngansach.cli import compare, compare_published, library_versions, safe_number
from ngansach.config import SimConfig
from ngansach.evaluation.metrics import bootstrap_diff_by_household
from ngansach.evaluation.paired import paired_cost, paired_wape
from ngansach.evaluation.policy import compare_policies, residual_policy, stratified_seed_interval
from ngansach.experiment import evaluate_rq2, run_experiment
from ngansach.models.probabilistic import fit_probabilistic, probability_metrics


def test_br11_small_research_pipeline_is_deterministic(monkeypatch):
    """BR11: exercise forecast, calibration and paired bootstrap with real small partitions."""
    monkeypatch.setenv("LOKY_MAX_CPU_COUNT", "1")
    cfg = SimConfig(seed=43, n_households=30, n_months=24)
    frame, train, validation, test = run_experiment(cfg)
    assert len(frame) > 0 and len(train) > 0 and len(validation) > 0 and len(test) > 0
    for table in (train, validation, test):
        assert np.isfinite(table[["lr", "rf", "xgb"]].to_numpy()).all()
    alerts = evaluate_rq2(validation, test, 3, cfg.marks)
    assert 0 <= alerts["lr"]["cost"] <= 3
    wape_ci = paired_wape(test, "lr", "lr", 20, seed=2, iterations=100)
    cost_ci = paired_cost(test, "lr", "lr", 1.0, 1.0, 3, cfg.marks, seed=2, iterations=100)
    assert wape_ci["difference"] == 0 and wape_ci["ci95"] == [0.0, 0.0]
    assert cost_ci["difference"] == 0 and cost_ci["ci95"] == [0.0, 0.0]
    intervals = bootstrap_diff_by_household(test, "rf", marks=cfg.marks, iterations=100, seed=2)
    assert set(intervals) == set(cfg.marks)
    calibrated = residual_policy(validation, test, "lr", cfg.marks)
    assert len(calibrated["test_probability"]) == len(test)
    comparison = compare_policies(
        validation,
        test,
        "lr",
        calibrated["validation_probability"],
        calibrated["test_probability"],
        3,
        cfg.marks,
        bootstrap_seed=2,
        iterations=100,
    )
    assert len(comparison["household_ids"]) > 0
    summary = stratified_seed_interval([comparison], seed=3)
    assert summary["n_seeds"] == 1
    probabilistic = fit_probabilistic(train, validation, test, cfg.marks, seed=43)
    assert set(probabilistic.test_probabilities) == {"conformal_lr", "logistic", "histgb_cal"}
    assert len(probabilistic.intervals["80"]) == len(cfg.marks)
    score = probability_metrics(np.array([0, 1]), np.array([0.2, 0.8]))
    assert score["brier"] < 0.1 and score["roc_auc"] == 1.0


def test_reproduction_helpers_keep_explicit_comparisons(monkeypatch, tmp_path):
    """Comparison helpers preserve exact, tolerance and published-rounding semantics."""
    assert compare(1, 1)["pass"]
    assert compare(1, 1.002, 0.001)["pass"] is False
    assert compare_published(1.2, 1.24, 1)["pass"]
    assert compare("same", "same")["pass"]
    assert safe_number(None) is None
    assert safe_number(float("nan")) is None
    assert library_versions()["numpy"]
    assert cli.git_sha()
    monkeypatch.setattr(cli, "DIAGNOSIS", tmp_path / "missing.json")
    assert cli.diagnosis_proof()["pass"] is False
