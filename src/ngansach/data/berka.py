"""Offline Berka bank-outflow adapter with explicit debit labels and causal budgets."""

import calendar
import re
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path
from typing import cast

import numpy as np
import pandas as pd


REQUIRED_COLUMNS = frozenset({"account_id", "date", "type", "operation", "amount"})
CHECKPOINT_DAYS = (5, 10, 15, 20, 25, 30)
MARGINS = (0.0, 0.05, 0.10, 0.15)


def _parse_date(value: object) -> pd.Timestamp:
    """Parse original YYMMDD or exported ISO dates without locale inference."""
    if isinstance(value, (date, datetime, pd.Timestamp)):
        return pd.Timestamp(value).normalize()
    text = str(value).strip()
    if re.fullmatch(r"\d{6}", text):
        return pd.Timestamp(datetime.strptime("19" + text, "%Y%m%d"))
    if re.fullmatch(r"\d{8}", text):
        return pd.Timestamp(datetime.strptime(text, "%Y%m%d"))
    return pd.Timestamp(datetime.fromisoformat(text)).normalize()


def load_transactions(path: str | Path) -> pd.DataFrame:
    """Read CTU CSV or original semicolon ASC with explicit date and text parsing."""
    source = Path(path)
    if source.suffix.lower() not in {".csv", ".asc"}:
        raise ValueError("Berka source must be trans.csv or trans.asc")
    delimiter = ";" if source.suffix.lower() == ".asc" else ","
    encodings = ("utf-8-sig", "cp1250") if delimiter == ";" else ("utf-8-sig",)
    for encoding in encodings:
        try:
            frame = pd.read_csv(
                source, sep=delimiter, dtype=str, keep_default_na=False, encoding=encoding
            )
            break
        except UnicodeDecodeError:
            if encoding == encodings[-1]:
                raise
    missing = REQUIRED_COLUMNS.difference(frame.columns)
    if missing:
        raise ValueError(f"Berka source missing columns: {sorted(missing)}")
    frame["date"] = frame["date"].map(_parse_date)
    if "entry_date" in frame:
        frame["entry_date"] = frame["entry_date"].map(_parse_date)
    else:
        frame["entry_date"] = frame["date"]
    frame["account_id"] = pd.to_numeric(frame["account_id"], errors="raise").astype("int64")
    frame["amount"] = pd.to_numeric(frame["amount"], errors="raise").astype(float)
    if not np.isfinite(frame["amount"]).all() or (frame["amount"] < 0).any():
        raise ValueError("Berka amount must be finite and nonnegative")
    frame["type"] = frame["type"].astype(str).str.strip()
    frame["operation"] = frame["operation"].astype(str).str.strip()
    return frame


def source_profile(transactions: pd.DataFrame) -> dict[str, object]:
    """Describe observed columns, debit candidates, operations, and rows by year."""
    return {
        "columns": list(transactions.columns),
        "type_counts": {
            str(key): int(value) for key, value in transactions.type.value_counts().items()
        },
        "operation_counts": {
            str(key): int(value) for key, value in transactions.operation.value_counts().items()
        },
        "rows_by_year": {
            str(key): int(value)
            for key, value in transactions.date.dt.year.value_counts().sort_index().items()
        },
        "months_by_year": {
            str(year): int(group.date.dt.month.nunique())
            for year, group in transactions.groupby(transactions.date.dt.year)
        },
    }


def calendar_year_split(transactions: pd.DataFrame) -> dict[str, object]:
    """Choose early full calendar years for train, penultimate for val, last for test."""
    profile = source_profile(transactions)
    year_months = cast(dict[str, int], profile["months_by_year"])
    years = sorted(int(year) for year, months in year_months.items() if months == 12)
    if len(years) < 3 or years != list(range(years[0], years[-1] + 1)):
        raise ValueError("Need at least three contiguous full calendar years")
    return {"train_years": years[:-2], "validation_year": years[-2], "test_year": years[-1]}


def monthly_outflow_table(transactions: pd.DataFrame, *, debit_types: set[str]) -> pd.DataFrame:
    """BR06: retain all calendar months and count only explicitly observed debit types."""
    if not debit_types:
        raise ValueError("Observed debit type labels must be supplied explicitly")
    required = REQUIRED_COLUMNS | {"entry_date"}
    if required.difference(transactions.columns):
        raise ValueError("Load transactions before building the monthly table")
    observed = set(transactions.type.astype(str).str.upper().str.strip())
    normalized_debits = {item.upper().strip() for item in debit_types}
    if not normalized_debits.issubset(observed):
        raise ValueError("Debit type label was not observed in the source")
    first_period = transactions.date.min().to_period("M")
    debit = transactions.loc[
        transactions.type.astype(str).str.upper().str.strip().isin(normalized_debits)
    ].copy()
    debit["period"] = debit.date.dt.to_period("M")
    events = defaultdict(list)
    for account, period, transaction_day, entry_day, amount in debit[
        ["account_id", "period", "date", "entry_date", "amount"]
    ].itertuples(index=False, name=None):
        events[(account, period)].append((transaction_day, entry_day, amount))
    rows = []
    for account, group in transactions.groupby("account_id", sort=True):
        periods = pd.period_range(group.date.min(), group.date.max(), freq="M")
        history: list[float] = []
        for period in periods:
            days_in_month = calendar.monthrange(period.year, period.month)[1]
            actual = np.zeros(days_in_month, dtype=float)
            available = np.zeros(days_in_month, dtype=float)
            for transaction_day, entry_day, amount in events.get((account, period), ()):
                actual[transaction_day.day - 1] += amount
                available_day = max(transaction_day, entry_day)
                if available_day.to_period("M") == period:
                    available[available_day.day - 1] += amount
            actual_cumulative = np.cumsum(actual)
            available_cumulative = np.cumsum(available)
            total = float(actual_cumulative[-1])
            rows.append(
                {
                    "household_id": int(account),
                    "period": str(period),
                    "year": period.year,
                    "month": (period.year - first_period.year) * 12
                    + period.month
                    - first_period.month,
                    "month_of_year": period.month,
                    "history_months": len(history),
                    "previous_month": history[-1] if history else 0.0,
                    "previous_three_mean": float(np.mean(history[-3:]))
                    if len(history) >= 3
                    else 0.0,
                    "total": total,
                    "actual_cumulative": tuple(float(value) for value in actual_cumulative),
                    **{
                        f"cumulative_{day}": float(
                            available_cumulative[min(day, days_in_month) - 1]
                        )
                        for day in CHECKPOINT_DAYS
                    },
                }
            )
            history.append(total)
    return pd.DataFrame(rows)


def training_floor(monthly: pd.DataFrame, train_years: list[int]) -> float:
    """Select the tenth percentile using only rows in calendar training years."""
    eligible = monthly.loc[
        monthly.year.isin(train_years) & (monthly.history_months >= 12),
        "previous_three_mean",
    ]
    if eligible.empty:
        raise ValueError("No eligible training history for the floor")
    return float(np.quantile(eligible.to_numpy(dtype=float), 0.10))


def with_proxy_budget(monthly: pd.DataFrame, *, margin: float, floor: float) -> pd.DataFrame:
    """BR06: derive each month's proxy budget solely from previous months."""
    if margin not in MARGINS:
        raise ValueError("Margin must be one of 0, 0.05, 0.10, 0.15")
    rows = monthly.loc[
        (monthly.history_months >= 12) & (monthly.previous_three_mean > floor)
    ].copy()
    rows["limit"] = np.rint(rows.previous_three_mean * (1 + margin)).astype("int64")
    rows = rows.loc[rows["limit"] > 0].copy()
    rows["over_limit"] = (rows.total > rows["limit"]).astype("int64")
    rows["cross_day"] = [
        int(np.flatnonzero(np.asarray(cumulative) > limit)[0]) + 1
        if np.any(np.asarray(cumulative) > limit)
        else 0
        for cumulative, limit in zip(rows.actual_cumulative, rows["limit"])
    ]
    return rows.reset_index(drop=True)
