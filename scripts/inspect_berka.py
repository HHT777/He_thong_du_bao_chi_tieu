"""Inspect the local Berka source and training-only floor without fitting models."""

import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from ngansach.cli import git_sha, library_versions
from ngansach.data.berka import (
    calendar_year_split,
    load_transactions,
    monthly_outflow_table,
    source_profile,
    training_floor,
)


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "artifacts/results/berka_source_inspection.json"


def _source_columns(path: Path) -> list[str]:
    delimiter = ";" if path.suffix.lower() == ".asc" else ","
    encodings = ("utf-8-sig", "cp1250") if delimiter == ";" else ("utf-8-sig",)
    for encoding in encodings:
        try:
            with path.open("r", encoding=encoding, newline="") as handle:
                return next(csv.reader(handle, delimiter=delimiter))
        except UnicodeDecodeError:
            if encoding == encodings[-1]:
                raise
    raise ValueError("Cannot read source header")


def _balance_evidence(transactions: pd.DataFrame) -> dict[str, object]:
    if not {"trans_id", "balance"}.issubset(transactions.columns):
        return {"status": "unavailable_without_trans_id_and_balance"}
    rows = transactions.assign(
        balance=pd.to_numeric(transactions.balance, errors="raise"),
        trans_id=pd.to_numeric(transactions.trans_id, errors="raise"),
    ).sort_values(["account_id", "date", "trans_id"], kind="stable")
    same_day = rows.duplicated(["account_id", "date"], keep=False)
    previous_balance = rows.groupby("account_id").balance.shift(1)
    previous_same_day = same_day.groupby(rows.account_id).shift(1).eq(True)
    isolated = previous_balance.notna() & ~same_day & ~previous_same_day & (rows.amount > 0)
    delta = rows.balance - previous_balance
    plus = pd.Series(np.isclose(delta, rows.amount, atol=0.011, rtol=0), index=rows.index)
    minus = pd.Series(np.isclose(delta, -rows.amount, atol=0.011, rtol=0), index=rows.index)
    evidence = {}
    for label, group in rows.loc[isolated].groupby("type"):
        index = group.index
        evidence[str(label)] = {
            "isolated_rows": len(group),
            "balance_plus_amount": int(plus.loc[index].sum()),
            "balance_minus_amount": int(minus.loc[index].sum()),
            "other": int((~(plus | minus)).loc[index].sum()),
        }
    return {
        "status": "checked_isolated_account_dates",
        "method": "sort by account_id/date/trans_id; exclude dates with multiple transactions and their immediate predecessor; compare balance delta with ±amount (absolute tolerance 0.011)",
        "by_type": evidence,
    }


def inspect(path: Path, debit_types: set[str]) -> dict[str, object]:
    """Report only source distribution and a train-only floor, never model scores."""
    transactions = load_transactions(path)
    profile = source_profile(transactions)
    split = calendar_year_split(transactions)
    annual = transactions.groupby(["account_id", transactions.date.dt.year]).size()
    monthly_counts = transactions.groupby(
        ["account_id", transactions.date.dt.to_period("M")]
    ).size()
    monthly = monthly_outflow_table(transactions, debit_types=debit_types)
    floor = training_floor(monthly, split["train_years"])
    return {
        "schema_version": "1",
        "data_source": "real_public_bank_outflow_proxy_budget",
        "status": "source_inspected_no_model",
        "source_path": str(path.relative_to(ROOT)).replace("\\", "/"),
        "source_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "source_columns": _source_columns(path),
        "row_count": len(transactions),
        "account_count": int(transactions.account_id.nunique()),
        "date_min": transactions.date.min().date().isoformat(),
        "date_max": transactions.date.max().date().isoformat(),
        "profile": profile,
        "median_transactions_per_observed_account_year": float(annual.median()),
        "median_transactions_per_observed_account_month": float(monthly_counts.median()),
        "balance_evidence": _balance_evidence(transactions),
        "chosen_debit_types": sorted(debit_types),
        "calendar_split": split,
        "training_floor_quantile": 0.10,
        "training_floor": floor,
        "training_floor_candidate_months": int(
            (monthly.year.isin(split["train_years"]) & (monthly.history_months >= 12)).sum()
        ),
        "library_versions": library_versions(),
        "git_sha": git_sha(),
        "note": "Chỉ kiểm tra nguồn, nhãn ghi nợ và sàn từ train; chưa fit/chấm bất kỳ mô hình nào.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Kiểm tra dữ liệu Berka trước thực nghiệm")
    parser.add_argument("--source", default="data/external/berka/trans.csv")
    parser.add_argument("--debit-type", action="append", required=True)
    args = parser.parse_args()
    path = ROOT / args.source
    result = inspect(path, set(args.debit_type))
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(
        json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    print(f"Đã kiểm tra nguồn, chưa chạy mô hình: {OUTPUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
