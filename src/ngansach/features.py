"""Checkpoint feature table; target columns are never model features."""

import pandas as pd


FEATURES = (
    "mark_day",
    "linear_normalized",
    "previous_normalized",
    "previous_three_normalized",
    "last_five_normalized",
    "cumulative_normalized",
    "month_of_year",
)


def build_mark_table(
    frame: pd.DataFrame, marks: tuple[int, ...] = (10, 15, 20, 25), normalize_by: str = "limit"
) -> pd.DataFrame:
    """BR06, BR09: build features at day d from cumulative amounts no later than d."""
    if normalize_by not in {"limit", "avg3"}:
        raise ValueError("normalize_by must be 'limit' or 'avg3'")
    tables = []
    for day in marks:
        columns = [
            "household_id",
            "month",
            "limit",
            "total",
            "cross_day",
            "previous_month",
            "previous_three_mean",
            "month_of_year",
        ]
        table = frame[columns].copy()
        table["mark_day"] = day
        table["cumulative"] = frame[f"cumulative_{day}"]
        table["linear_extrapolation"] = table.cumulative / day * 30
        table["last_five_rate"] = (
            (frame[f"cumulative_{day}"] - frame[f"cumulative_{day - 5}"]) / 5 * 30
        )
        denominator = table["limit"] if normalize_by == "limit" else table["previous_three_mean"]
        table["linear_normalized"] = table.linear_extrapolation / denominator
        table["previous_normalized"] = table.previous_month / denominator
        table["previous_three_normalized"] = table.previous_three_mean / denominator
        table["last_five_normalized"] = table.last_five_rate / denominator
        table["cumulative_normalized"] = table.cumulative / denominator
        tables.append(table)
    return (
        pd.concat(tables, ignore_index=True)
        .sort_values(["household_id", "month", "mark_day"])
        .reset_index(drop=True)
    )
