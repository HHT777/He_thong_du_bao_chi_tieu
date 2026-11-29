"""Generated traceability must follow real docstrings and tests."""

import pytest

from scripts import check_traceability


def test_br01_traceability_is_generated_from_code_and_tests():
    """A rendered BR row points to a function docstring and pytest function."""
    rendered = check_traceability.render(check_traceability.ROOT)
    assert "| BR01 | app/" in rendered
    assert "test_br01_" in rendered
    assert "| UC10 | /api/periods/{period_id}/audit |" in rendered


def test_traceability_rejects_missing_br_docstring(monkeypatch):
    """The checker cannot silently label an implemented BR as N/A."""
    original = check_traceability.definitions

    def missing(root):
        result = original(root)
        result["BR01"] = []
        return result

    monkeypatch.setattr(check_traceability, "definitions", missing)
    with pytest.raises(AssertionError, match="BR01: thiếu docstring"):
        check_traceability.render(check_traceability.ROOT)


def test_traceability_rejects_missing_br_test(monkeypatch):
    """The checker requires a BR-specific test name."""
    original = check_traceability.tests

    def missing(root):
        result = original(root)
        result["BR19"] = []
        return result

    monkeypatch.setattr(check_traceability, "tests", missing)
    with pytest.raises(AssertionError, match="BR19: thiếu test"):
        check_traceability.render(check_traceability.ROOT)
