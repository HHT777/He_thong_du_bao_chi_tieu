"""Notebook temporal train, validation, and test split."""

import pandas as pd


def temporal_split(table: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Return month indices 3–15, 16–19, and 20–23 without cross-period leakage."""
    return tuple(
        table[table.month.between(start, end)].copy()
        for start, end in ((3, 15), (16, 19), (20, 23))
    )
