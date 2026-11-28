"""Stable schema counts and explicit append-only trigger names for report generation."""

from app.db.base import Base
from scripts.build_schema_reference import EXPECTED_TRIGGERS
from app.db import models  # noqa: F401 - registers mapped tables


def test_p7_business_schema_has_ten_tables_and_six_named_triggers():
    """Counts compare as sets so SQLite catalog ordering cannot affect the result."""
    expected_tables = {
        "user", "budget_period", "category", "budget_limit", "transaction",
        "transaction_revision", "forecast", "alert", "decision", "period_reconciliation",
    }
    assert set(Base.metadata.tables) == expected_tables
    assert EXPECTED_TRIGGERS == {
        "forbid_budget_limit_update", "forbid_budget_limit_delete",
        "forbid_transaction_revision_update", "forbid_transaction_revision_delete",
        "forbid_decision_update", "forbid_decision_delete",
    }
