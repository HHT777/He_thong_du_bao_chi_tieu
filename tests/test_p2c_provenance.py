"""E4 must reject checkpoints from different computational versions."""

import json

import pytest

from experiments import e4_robustness as e4


def test_e4_rejects_mixed_cell_git_sha(tmp_path, monkeypatch):
    monkeypatch.setattr(e4, "CELLS", tmp_path)
    for scenario, sha in (("S0", "first"), ("S1", "second")):
        config = e4._cell_config(200, 0.08, scenario)
        cell = {
            "status": "COMPLETE",
            "schema_version": e4.SCHEMA_VERSION,
            "seed": 200,
            "sigma": 0.08,
            "scenario": scenario,
            "config_hash": e4._config_hash(config),
            "git_sha": sha,
        }
        e4._cell_path(200, 0.08, scenario).write_text(json.dumps(cell), encoding="utf-8")
    with pytest.raises(RuntimeError, match="mixed git_sha"):
        e4._reference_git_sha()
    with pytest.raises(RuntimeError, match="mixed git_sha"):
        e4.aggregate(quick=True)
