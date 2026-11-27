"""Pre-commit rejects raw data, DB files, and secrets even if force-staged."""

from scripts.pre_commit import violations


def test_forbidden_artifacts_cannot_be_staged():
    """Path checks do not rely on .gitignore or file existence."""
    errors = violations(["data/external/trans.csv", ".env", "budget.db"])
    assert len(errors) == 3
    assert violations(["data/external/.gitkeep"]) == []
