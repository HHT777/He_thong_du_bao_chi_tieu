"""Stable schema counts and explicit append-only trigger names for report generation."""

from app.db.base import Base
from scripts.build_schema_reference import EXPECTED_TRIGGERS
from app.db import models  # noqa: F401 - registers mapped tables
from pathlib import Path
import yaml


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


def test_p7_column_descriptions_cover_exactly_all_metadata_columns():
    """Descriptions must cover every real column and contain an explicit source."""
    source = yaml.safe_load(
        Path("docs/report/column_descriptions.yaml").read_text(encoding="utf-8")
    )
    expected = {table: {column.name for column in model.columns} for table, model in Base.metadata.tables.items()}
    assert set(source) == set(expected)
    assert {table: set(columns) for table, columns in source.items()} == expected
    for columns in source.values():
        for item in columns.values():
            assert item["description"] == "cần xác nhận" or len(item["description"].split()) >= 3
            assert item["source"]
