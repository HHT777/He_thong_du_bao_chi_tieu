"""SYNTHETIC_FIXTURE tests for the offline bank-outflow adapter."""

import csv
from datetime import date

import numpy as np
import pandas as pd
import pytest

from experiments.external_berka import run_with_transactions
from ngansach.data.berka import (
    calendar_year_split,
    load_transactions,
    monthly_outflow_table,
    training_floor,
    with_proxy_budget,
)
from ngansach.features import FEATURES, build_mark_table


def _write_source(path, rows, *, delimiter):
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=(
                "trans_id",
                "account_id",
                "date",
                "entry_date",
                "type",
                "operation",
                "amount",
            ),
            delimiter=delimiter,
        )
        writer.writeheader()
        writer.writerows(rows)


def test_synthetic_fixture_loads_original_and_exported_dates(tmp_path):
    rows = [
        {
            "trans_id": "1",
            "account_id": "7",
            "date": "930131",
            "entry_date": "930131",
            "type": "DEBIT",
            "operation": "PAY",
            "amount": "12",
        },
        {
            "trans_id": "2",
            "account_id": "7",
            "date": "930228",
            "entry_date": "930228",
            "type": "CREDIT",
            "operation": "IN",
            "amount": "4",
        },
    ]
    original = tmp_path / "trans.asc"
    exported = tmp_path / "trans.csv"
    _write_source(original, rows, delimiter=";")
    for row in rows:
        for key in ("date", "entry_date"):
            row[key] = date(1993, int(row[key][2:4]), int(row[key][4:6])).isoformat()
    _write_source(exported, rows, delimiter=",")
    original_frame = load_transactions(original)
    exported_frame = load_transactions(exported)
    pd.testing.assert_frame_equal(original_frame, exported_frame)
    assert original_frame.date.iloc[0] == pd.Timestamp("1993-01-31")


def test_synthetic_fixture_calendar_split_excludes_partial_year():
    dates = list(pd.date_range("1993-07-01", "1993-12-01", freq="MS"))
    dates += list(pd.date_range("1994-01-01", "1996-12-01", freq="MS"))
    fixture = pd.DataFrame(
        {
            "account_id": [7] * len(dates),
            "date": dates,
            "entry_date": dates,
            "type": ["DEBIT"] * len(dates),
            "operation": ["PAY"] * len(dates),
            "amount": [100.0] * len(dates),
        }
    )
    assert calendar_year_split(fixture) == {
        "train_years": [1994],
        "validation_year": 1995,
        "test_year": 1996,
    }


def test_br06_synthetic_fixture_clips_month_end_and_late_entry(tmp_path):
    rows = [
        {
            "trans_id": "1",
            "account_id": "7",
            "date": "1993-01-10",
            "entry_date": "1993-01-22",
            "type": "DEBIT",
            "operation": "PAY",
            "amount": "100",
        },
        {
            "trans_id": "2",
            "account_id": "7",
            "date": "1993-01-31",
            "entry_date": "1993-01-31",
            "type": "DEBIT",
            "operation": "PAY",
            "amount": "50",
        },
        {
            "trans_id": "3",
            "account_id": "7",
            "date": "1993-03-01",
            "entry_date": "1993-03-01",
            "type": "CREDIT",
            "operation": "IN",
            "amount": "10",
        },
        {
            "trans_id": "4",
            "account_id": "7",
            "date": "1993-03-31",
            "entry_date": "1993-03-31",
            "type": "DEBIT",
            "operation": "PAY",
            "amount": "30",
        },
    ]
    source = tmp_path / "trans.csv"
    _write_source(source, rows, delimiter=",")
    monthly = monthly_outflow_table(load_transactions(source), debit_types={"DEBIT"})
    january = monthly.loc[monthly.period == "1993-01"].iloc[0]
    february = monthly.loc[monthly.period == "1993-02"].iloc[0]
    march = monthly.loc[monthly.period == "1993-03"].iloc[0]
    assert january.cumulative_10 == 0  # transaction date alone is insufficient
    assert january.cumulative_20 == 0
    assert january.cumulative_25 == 100
    assert january.cumulative_30 == 100  # day 31 is future at checkpoint 30
    assert january.total == 150
    assert february.total == 0 and february.cumulative_30 == 0
    assert march.cumulative_30 == 0 and march.total == 30


def test_br06_synthetic_fixture_proxy_budget_ignores_current_and_future_months(tmp_path):
    rows = []
    for month in pd.period_range("1993-01", "1995-08", freq="M"):
        rows.append(
            {
                "trans_id": str(len(rows) + 1),
                "account_id": "7",
                "date": str(month.start_time.date()),
                "entry_date": str(month.start_time.date()),
                "type": "DEBIT",
                "operation": "PAY",
                "amount": str(100 + month.month),
            }
        )
    source = tmp_path / "trans.csv"
    _write_source(source, rows, delimiter=",")
    original = load_transactions(source)
    monthly = monthly_outflow_table(original, debit_types={"DEBIT"})
    floor = training_floor(monthly, [1994])
    future_changed = original.copy()
    future_changed.loc[future_changed.date >= pd.Timestamp("1995-01-01"), "amount"] *= 100
    future_monthly = monthly_outflow_table(future_changed, debit_types={"DEBIT"})
    assert floor == training_floor(future_monthly, [1994])
    first = with_proxy_budget(monthly, margin=0.05, floor=-1)
    changed = original.copy()
    changed.loc[changed.date >= pd.Timestamp("1994-05-01"), "amount"] *= 100
    changed_monthly = monthly_outflow_table(changed, debit_types={"DEBIT"})
    second = with_proxy_budget(changed_monthly, margin=0.05, floor=-1)
    before = first.loc[first.period == "1994-05", "limit"].iloc[0]
    after = second.loc[second.period == "1994-05", "limit"].iloc[0]
    assert before == after
    assert (
        first.loc[first.period == "1994-06", "limit"].iloc[0]
        != second.loc[second.period == "1994-06", "limit"].iloc[0]
    )


def test_br06_synthetic_fixture_random_future_edits_preserve_checkpoint_features(tmp_path):
    rng = np.random.default_rng(9301)
    rows = []
    for month in pd.period_range("1993-01", "1994-12", freq="M"):
        for day in (3, 8, 12, 18, 24, 27):
            stamp = month.start_time + pd.Timedelta(days=day - 1)
            rows.append(
                {
                    "trans_id": str(len(rows) + 1),
                    "account_id": "7",
                    "date": stamp.date().isoformat(),
                    "entry_date": stamp.date().isoformat(),
                    "type": "DEBIT",
                    "operation": "PAY",
                    "amount": str(int(rng.integers(10, 200))),
                }
            )
    source = tmp_path / "trans.csv"
    _write_source(source, rows, delimiter=",")
    original = load_transactions(source)
    target_month = pd.Period("1994-06", freq="M")
    for day in (10, 15, 20, 25):
        changed = original.copy()
        future = (changed.date.dt.to_period("M") == target_month) & (changed.date.dt.day > day)
        changed.loc[future, "amount"] = rng.integers(500, 5000, size=int(future.sum()))
        base_monthly = monthly_outflow_table(original, debit_types={"DEBIT"})
        changed_monthly = monthly_outflow_table(changed, debit_types={"DEBIT"})
        base_budget = with_proxy_budget(base_monthly, margin=0.05, floor=-1)
        changed_budget = with_proxy_budget(changed_monthly, margin=0.05, floor=-1)
        base_row = base_budget.loc[base_budget.period == str(target_month)]
        changed_row = changed_budget.loc[changed_budget.period == str(target_month)]
        assert base_row["limit"].iloc[0] == changed_row["limit"].iloc[0]
        base_features = build_mark_table(base_row, (day,)).loc[:, FEATURES]
        changed_features = build_mark_table(changed_row, (day,)).loc[:, FEATURES]
        pd.testing.assert_frame_equal(base_features, changed_features)
        assert base_row.total.iloc[0] != changed_row.total.iloc[0]
    changed = original.copy()
    later = changed.date >= target_month.start_time
    changed.loc[later, "amount"] = rng.integers(500, 5000, size=int(later.sum()))
    later_monthly = monthly_outflow_table(changed, debit_types={"DEBIT"})
    base_budget = with_proxy_budget(base_monthly, margin=0.05, floor=-1)
    later_budget = with_proxy_budget(later_monthly, margin=0.05, floor=-1)
    assert (
        base_budget.loc[base_budget.period == str(target_month), "limit"].iloc[0]
        == later_budget.loc[later_budget.period == str(target_month), "limit"].iloc[0]
    )


@pytest.mark.slow
def test_synthetic_fixture_t1_t2_pipeline_keeps_all_fixed_margins():
    rows = []
    for account in range(1, 7):
        for month in pd.period_range("1993-01", "1996-12", freq="M"):
            for day, base in ((5, 100), (20, 80)):
                stamp = month.start_time + pd.Timedelta(days=day - 1)
                amount = base + account * 7 + month.month * 3
                if (month.month + account) % 5 == 0:
                    amount += 120
                rows.append(
                    {
                        "account_id": account,
                        "date": stamp,
                        "entry_date": stamp,
                        "type": "DEBIT",
                        "operation": "PAY",
                        "amount": float(amount),
                    }
                )
    fixture = pd.DataFrame(rows)
    result = run_with_transactions(
        fixture,
        debit_types={"DEBIT"},
        split={"train_years": [1993, 1994], "validation_year": 1995, "test_year": 1996},
        label="SYNTHETIC_FIXTURE",
    )
    assert result["status"] == "SYNTHETIC_FIXTURE"
    assert set(result["margins"]) == {"0.00", "0.05", "0.10", "0.15"}
