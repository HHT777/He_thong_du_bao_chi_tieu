"""P3 offline transfer audit on public bank outflows; never used by the product app."""

import argparse
import hashlib
import json
import sys
from dataclasses import replace
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from ngansach.cli import git_sha, library_versions
from ngansach.config import SimConfig
from ngansach.data.berka import (
    MARGINS,
    calendar_year_split,
    load_transactions,
    monthly_outflow_table,
    source_profile,
    training_floor,
    with_proxy_budget,
)
from ngansach.evaluation.alerts import evaluate_alerts, tune_theta
from ngansach.evaluation.metrics import wape
from ngansach.evaluation.paired import paired_cost, paired_wape
from ngansach.experiment import alert_arrays
from ngansach.features import FEATURES, build_mark_table
from ngansach.models.baselines import linear_extrapolation, ratio_forecast, typical_ratio
from ngansach.models.probabilistic import conformal_quantile, probability_metrics
from ngansach.models.registry import make_models
from ngansach.sim.generator import generate
from ngansach.splits import temporal_split


ROOT = Path(__file__).resolve().parents[1]
RESULT = ROOT / "artifacts/results/external_berka.json"
INPUTS = (
    ROOT / "data/external/berka/trans.csv",
    ROOT / "data/external/berka/trans.asc",
)
ACTIVE_MODEL = ROOT / "artifacts/models/active.joblib"
MARKS = (10, 15, 20, 25)
METHODS = ("lr", "rf", "xgb", "linear", "ratio")
SEED = SimConfig().seed


def _write(payload: dict[str, object]) -> None:
    RESULT.parent.mkdir(parents=True, exist_ok=True)
    RESULT.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )


def _finite(value: object) -> object:
    if isinstance(value, dict):
        return {key: _finite(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_finite(item) for item in value]
    if isinstance(value, (float, np.floating)) and not np.isfinite(value):
        return None
    return value


def data_not_available() -> dict[str, object]:
    """Write metadata only, never fixture metrics under the real-data result key."""
    payload = {
        "schema_version": "1",
        "data_source": "real_public_bank_outflow_proxy_budget",
        "status": "data_not_available",
        "seed": SEED,
        "library_versions": library_versions(),
        "git_sha": git_sha(),
        "expected_paths": [str(path.relative_to(ROOT)).replace("\\", "/") for path in INPUTS],
        "source_background": "Prompts/P3 mô tả khoảng 52 giao dịch/tài khoản/năm; chưa đo từ file thật.",
        "disclaimer": "Chưa có dữ liệu Berka thật. Fixture tự sinh mang nhãn SYNTHETIC_FIXTURE; không có kết quả kiểm chứng ngoài mô phỏng.",
    }
    _write(payload)
    return payload


def _forecast(
    validation: pd.DataFrame,
    test: pd.DataFrame,
    models: dict[str, object],
    ratios: dict[int, float],
) -> tuple[pd.DataFrame, pd.DataFrame, list[str]]:
    """BR06, BR09: reuse P1 features, point models, and two rule baselines."""
    available = list(METHODS)
    if any(not np.isfinite(value) or value <= 0 for value in ratios.values()):
        available.remove("ratio")
    for table in (validation, test):
        for name, model in models.items():
            table[name] = model.predict(table[list(FEATURES)]) * table["limit"]
        table["linear"] = linear_extrapolation(table)
        if "ratio" in available:
            table["ratio"] = ratio_forecast(table, ratios)
    return validation, test, available


def _fit_berka(train: pd.DataFrame) -> dict[str, object]:
    models = make_models(SEED)
    target = train.total / train["limit"]
    for model in models.values():
        model.fit(train[list(FEATURES)], target)
    return models


def _fit_simulation() -> tuple[dict[str, object], dict[int, float]]:
    cfg = replace(SimConfig(), seed=SEED)
    frame = generate(cfg)
    train, validation, _ = temporal_split(build_mark_table(frame, MARKS))
    combined = pd.concat((train, validation), ignore_index=True)
    models = make_models(SEED)
    target = combined.total / combined["limit"]
    for model in models.values():
        model.fit(combined[list(FEATURES)], target)
    if ACTIVE_MODEL.is_file():
        models["lr"] = joblib.load(ACTIVE_MODEL)
    return models, typical_ratio(train, MARKS)


def _probability_scores(
    validation: pd.DataFrame, test: pd.DataFrame, method: str
) -> dict[str, dict[str, object]]:
    """BR06: score validation-residual CDF with the existing probability metrics."""
    result = {}
    for day in MARKS:
        val = validation.loc[validation.mark_day == day]
        tested = test.loc[test.mark_day == day]
        residuals = np.sort((val.total - val[method]).to_numpy(dtype=float))
        cutoff = (tested["limit"] - tested[method]).to_numpy(dtype=float)
        probability = (len(residuals) - np.searchsorted(residuals, cutoff, side="right")) / len(
            residuals
        )
        labels = (tested.total > tested["limit"]).astype(int).to_numpy()
        metrics = probability_metrics(labels, probability)
        result[str(day)] = {key: metrics[key] for key in ("brier", "ece10")}
    return result


def _interval_coverage(validation: pd.DataFrame, test: pd.DataFrame) -> dict[str, object]:
    """BR06: calibrate LR conformal intervals only on validation residuals."""
    result = {}
    for day in MARKS:
        val = validation.loc[validation.mark_day == day]
        tested = test.loc[test.mark_day == day]
        residuals = (val.total - val.lr).to_numpy(dtype=float)
        error = np.abs((tested.total - tested.lr).to_numpy(dtype=float))
        result[str(day)] = {
            str(level): float((error <= conformal_quantile(residuals, level / 100)).mean())
            for level in (80, 90)
        }
    return result


def _score(
    validation: pd.DataFrame, test: pd.DataFrame, available: list[str], seed_offset: int
) -> dict[str, object]:
    """BR11: tune theta on validation and reuse the existing alert and paired metrics."""
    wapes = {
        method: {
            str(day): wape(
                test.loc[test.mark_day == day, method], test.loc[test.mark_day == day, "total"]
            )
            for day in MARKS
        }
        for method in available
    }
    thresholds = {}
    alerts = {}
    for k in (2, 3, 5):
        thresholds[str(k)] = {}
        alerts[str(k)] = {}
        for method in available:
            val_forecasts, val_limits, val_cross = alert_arrays(validation, method)
            forecasts, limits, cross = alert_arrays(test, method)
            theta = tune_theta(val_forecasts, val_limits, val_cross, k, MARKS)
            thresholds[str(k)][method] = theta
            alerts[str(k)][method] = evaluate_alerts(forecasts, limits, cross, theta, k, MARKS)
        forecasts, limits, cross = alert_arrays(test, "lr")
        alerts[str(k)]["never"] = evaluate_alerts(
            np.zeros_like(forecasts), limits, cross, 1.0, k, MARKS
        )
        alerts[str(k)]["always"] = evaluate_alerts(
            np.ones_like(forecasts), limits, cross, 0.0, k, MARKS
        )
    paired = {}
    for method in ("rf", "xgb"):
        paired[method] = {
            "wape_vs_lr": {
                str(day): paired_wape(
                    test, method, "lr", day, seed_offset + 100 * (method == "xgb") + day
                )
                for day in MARKS
            },
            "cost_vs_lr": {
                str(k): paired_cost(
                    test,
                    method,
                    "lr",
                    thresholds[str(k)][method],
                    thresholds[str(k)]["lr"],
                    k,
                    MARKS,
                    seed_offset + 1000 + 100 * (method == "xgb") + k,
                )
                for k in (2, 3, 5)
            },
        }
    return _finite(
        {
            "wape": wapes,
            "theta": thresholds,
            "alerts": alerts,
            "paired_vs_lr": paired,
            "probability_metrics": _probability_scores(validation, test, "lr"),
            "lr_interval_coverage": _interval_coverage(validation, test),
            "unavailable_baselines": sorted(set(METHODS).difference(available)),
        }
    )


def _source_findings(transactions: pd.DataFrame, debit_types: set[str]) -> dict[str, object]:
    """Describe debit mix and temporal density without changing experiment inputs."""
    debit = transactions.loc[transactions.type.isin(debit_types)].copy()
    total_amount = float(debit.amount.sum())
    mix = {}
    for column in ("operation", "k_symbol"):
        mix[column] = {
            str(value): {"amount": float(amount), "share": float(amount / total_amount)}
            for value, amount in debit.groupby(column, dropna=False).amount.sum().items()
        }
    debit["period"] = debit.date.dt.to_period("M")
    # One exact amount, operation, and symbol in at least three consecutive months.
    distinct = debit[["account_id", "period", "operation", "k_symbol", "amount"]].drop_duplicates()
    distinct = distinct.sort_values(["account_id", "operation", "k_symbol", "amount", "period"])
    group = distinct.groupby(["account_id", "operation", "k_symbol", "amount"], sort=False)
    previous = group.period.shift(1)
    consecutive = (
        (distinct.period - previous).map(lambda value: value.n if pd.notna(value) else -1).eq(1)
    )
    run = (
        (~consecutive)
        .groupby([distinct.account_id, distinct.operation, distinct.k_symbol, distinct.amount])
        .cumsum()
    )
    repeated = (
        distinct.assign(run=run)
        .groupby(["account_id", "operation", "k_symbol", "amount", "run"], sort=False)
        .size()
    )
    recurring_accounts = repeated.loc[repeated >= 3].index.get_level_values("account_id").nunique()
    annual = {}
    for year, rows in transactions.groupby(transactions.date.dt.year):
        monthly_counts = rows.groupby(["account_id", rows.date.dt.to_period("M")]).size()
        annual[str(year)] = {
            "transactions": len(rows),
            "accounts": int(rows.account_id.nunique()),
            "median_transactions_per_observed_account_month": float(monthly_counts.median()),
        }
    return {
        "debit_amount_total": total_amount,
        "debit_amount_mix": mix,
        "fixed_monthly_payment_definition": "same account, operation, k_symbol and exact amount in at least 3 consecutive months",
        "accounts_with_fixed_monthly_payment": int(recurring_accounts),
        "annual": annual,
    }


def run_with_transactions(
    transactions: pd.DataFrame,
    *,
    debit_types: set[str],
    split: dict[str, object],
    label: str,
) -> dict[str, object]:
    """Run T1/T2 and all fixed margins; fixture results stay in memory only."""
    monthly = monthly_outflow_table(transactions, debit_types=debit_types)
    floor = training_floor(monthly, split["train_years"])
    findings = (
        _source_findings(transactions, debit_types)
        if label == "real_public_bank_outflow_proxy_budget"
        else None
    )
    sim_models, sim_ratios = _fit_simulation()
    margins = {}
    for margin_index, margin in enumerate(MARGINS):
        budgeted = with_proxy_budget(monthly, margin=margin, floor=floor)
        table = build_mark_table(budgeted, MARKS)
        table["year"] = table.month.map(budgeted.groupby("month").year.first())
        train = table.loc[table.year.isin(split["train_years"])].copy()
        validation = table.loc[table.year == split["validation_year"]].copy()
        test = table.loc[table.year == split["test_year"]].copy()
        if train.empty or validation.empty or test.empty:
            raise ValueError("Calendar split has no eligible rows after history/floor filter")
        t1_models = _fit_berka(train)
        positive_train = train.loc[train.total > 0]
        if positive_train.empty:
            raise ValueError("No positive training outflow for the ratio baseline")
        t1_ratios = typical_ratio(positive_train, MARKS)
        t1_val, t1_test, t1_available = _forecast(
            validation.copy(), test.copy(), t1_models, t1_ratios
        )
        t2_val, t2_test, t2_available = _forecast(
            validation.copy(), test.copy(), sim_models, sim_ratios
        )
        t1 = _score(t1_val, t1_test, t1_available, SEED + margin_index * 10_000)
        t2 = _score(t2_val, t2_test, t2_available, SEED + margin_index * 10_000 + 5000)
        combined = t1_test.assign(t1_lr=t1_test.lr, t2_lr=t2_test.lr)
        transfer_wape = paired_wape(
            combined, "t2_lr", "t1_lr", 20, SEED + margin_index * 10_000 + 8000
        )
        transfer_cost = paired_cost(
            combined,
            "t2_lr",
            "t1_lr",
            t2["theta"]["3"]["lr"],
            t1["theta"]["3"]["lr"],
            3,
            MARKS,
            SEED + margin_index * 10_000 + 9000,
        )
        t1_wape20 = t1["wape"]["lr"]["20"]
        t1_cost3 = t1["alerts"]["3"]["lr"]["cost"]
        transfer_by_model = {}
        for method in ("lr", "rf", "xgb"):
            ratio = t2["wape"][method]["20"] / t1_wape20
            gap = t2["alerts"]["3"][method]["cost"] - t1_cost3
            transfer_by_model[method] = {
                "wape20_ratio_vs_t1_lr": ratio,
                "cost3_difference_vs_t1_lr": gap,
                "status": "đạt" if ratio <= 1.20 and gap <= 0.03 else "không chuyển giao được",
            }
        periods = test.loc[test.mark_day == MARKS[0]]
        margins[f"{margin:.2f}"] = {
            "counts": {
                "train_rows": len(train),
                "validation_rows": len(validation),
                "test_rows": len(test),
                "train_accounts": int(train.household_id.nunique()),
                "validation_accounts": int(validation.household_id.nunique()),
                "test_accounts": int(test.household_id.nunique()),
                "test_periods": len(periods),
                "test_over_periods": int((periods.cross_day > 0).sum()),
                "test_over_rate": float((periods.cross_day > 0).mean()),
                "test_over_rate_by_year": {
                    str(year): float((rows.cross_day > 0).mean())
                    for year, rows in table.loc[table.mark_day == MARKS[0]].groupby("year")
                },
            },
            "T1": t1,
            "T2": t2,
            "transfer_vs_t1_lr": {"wape20": transfer_wape, "cost3": transfer_cost},
            "transfer_by_model": transfer_by_model,
            "transfer_rule": {
                "wape20_relative_max": 1.20,
                "cost3_absolute_gap_max": 0.03,
                "status": transfer_by_model["lr"]["status"],
            },
        }
    return {
        "schema_version": "1",
        "data_source": label,
        "status": "ok" if label == "real_public_bank_outflow_proxy_budget" else "SYNTHETIC_FIXTURE",
        "seed": SEED,
        "config": {
            "margins": list(MARGINS),
            "default_margin": 0.05,
            "floor_quantile": 0.10,
            "training_floor": floor,
            "debit_types": sorted(debit_types),
            "calendar_split": split,
            "marks": list(MARKS),
            "n_jobs": 1,
        },
        "library_versions": library_versions(),
        "git_sha": git_sha(),
        "disclaimer": "Dòng tiền ra tài khoản ngân hàng, không phải chi tiêu hộ gia đình có phân loại; hạn mức chỉ là đại diện.",
        "margins": margins,
        "source_findings": findings,
    }


def main() -> int:
    """Inspect real source first; run only with explicit observed debit label and locked years."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="P3: kiểm chứng ngoài mô phỏng với Berka")
    parser.add_argument("--inspect", action="store_true")
    parser.add_argument("--debit-type", action="append")
    parser.add_argument("--train-years")
    parser.add_argument("--validation-year", type=int)
    parser.add_argument("--test-year", type=int)
    args = parser.parse_args()
    source = next((path for path in INPUTS if path.is_file()), None)
    if source is None:
        data_not_available()
        print(
            "data_not_available: thêm data/external/berka/trans.csv hoặc trans.asc rồi kiểm tra nguồn."
        )
        return 0
    transactions = load_transactions(source)
    profile = source_profile(transactions)
    proposed = calendar_year_split(transactions)
    if args.inspect or not args.debit_type:
        print(
            json.dumps({"source_profile": profile, "proposed_years": proposed}, ensure_ascii=False)
        )
        print("Chọn nhãn ghi nợ từ type_counts và khóa năm cụ thể trước khi chạy T1/T2.")
        return 0
    if not args.train_years or args.validation_year is None or args.test_year is None:
        parser.error("Cần --train-years, --validation-year và --test-year sau khi khóa năm")
    split = {
        "train_years": [int(part) for part in args.train_years.split(",")],
        "validation_year": args.validation_year,
        "test_year": args.test_year,
    }
    if split != proposed:
        parser.error("Năm được khai báo không khớp quy tắc năm lịch đã khóa")
    payload = run_with_transactions(
        transactions,
        debit_types=set(args.debit_type),
        split=split,
        label="real_public_bank_outflow_proxy_budget",
    )
    payload["source_profile"] = profile
    payload["source_sha256"] = hashlib.sha256(source.read_bytes()).hexdigest()
    payload["source_path"] = str(source.relative_to(ROOT)).replace("\\", "/")
    _write(payload)
    print("P3 Berka: status=ok; đã ghi artifacts/results/external_berka.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
