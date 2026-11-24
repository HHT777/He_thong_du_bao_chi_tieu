"""Fast P1 checks for generator fidelity, splits, alerts, and leakage."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from hypothesis import given, strategies as st

from ngansach.config import SimConfig
from ngansach.evaluation.alerts import evaluate_alerts, tune_theta
from ngansach.evaluation.metrics import wape
from ngansach.features import FEATURES, build_mark_table
from ngansach.models.baselines import ratio_forecast, typical_ratio
from ngansach.sim.generator import export_vietnamese_csv, generate_with_daily
from ngansach.splits import temporal_split


ROOT = Path(__file__).resolve().parents[1]
GOLDEN = json.loads((ROOT / "tests/golden/legacy_expected.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def simulated() -> tuple[pd.DataFrame, np.ndarray]:
    """Generate once for independent read-only tests."""
    return generate_with_daily(SimConfig())


def test_generator_matches_legacy_csv(
    simulated: tuple[pd.DataFrame, np.ndarray], tmp_path: Path
) -> None:
    frame, _ = simulated
    path = tmp_path / "simulated.csv"
    export_vietnamese_csv(frame, path)
    assert path.read_bytes() == (ROOT / "legacy/du_lieu_mo_phong_tieng_viet.csv").read_bytes()
    assert path.read_bytes().startswith(b"\xef\xbb\xbf")
    assert list(frame.shape) == GOLDEN["shape"]


def test_split_sizes(simulated: tuple[pd.DataFrame, np.ndarray]) -> None:
    frame, _ = simulated
    train, validation, test = temporal_split(build_mark_table(frame))
    assert [len(part) // 4 for part in (train, validation, test)] == [2600, 800, 800]
    assert (train.month.min(), train.month.max()) == (3, 15)
    assert (validation.month.min(), validation.month.max()) == (16, 19)
    assert (test.month.min(), test.month.max()) == (20, 23)


def test_br09_fixed_marks_use_observed_cumulative(
    simulated: tuple[pd.DataFrame, np.ndarray],
) -> None:
    """BR09: one row per configured mark, with extrapolation from that day's total."""
    frame, _ = simulated
    table = build_mark_table(frame.iloc[:1])
    assert table.mark_day.tolist() == [10, 15, 20, 25]
    for row in table.itertuples(index=False):
        assert row.cumulative == frame.iloc[0][f"cumulative_{row.mark_day}"]
        assert row.linear_extrapolation == row.cumulative / row.mark_day * 30


def test_br10_typical_ratio_learned_from_training_rows() -> None:
    """BR10: the fallback uses the training median at each mark."""
    training = pd.DataFrame(
        {
            "mark_day": [10, 10, 15, 15],
            "cumulative": [20, 40, 30, 60],
            "total": [100, 100, 100, 100],
        }
    )
    ratios = typical_ratio(training, (10, 15))
    assert ratios == pytest.approx({10: 0.3, 15: 0.45})
    validation = pd.DataFrame({"mark_day": [10], "cumulative": [60]})
    assert ratio_forecast(validation, ratios).iloc[0] == pytest.approx(200)


def test_br11_tune_theta_selects_first_zero_cost_threshold() -> None:
    """BR11: use validation outcomes and the notebook grid's first minimum."""
    forecasts = np.asarray([[1.0] * 4, [0.8] * 4])
    theta = tune_theta(forecasts, np.ones(2), np.asarray([20, 0]), 3)
    assert theta == 0.81
    assert evaluate_alerts(forecasts, np.ones(2), np.asarray([20, 0]), theta, 3)["cost"] == 0


def test_alert_counts_never_always(simulated: tuple[pd.DataFrame, np.ndarray]) -> None:
    frame, _ = simulated
    test = frame[frame.month.between(20, 23)]
    forecasts = np.ones((len(test), 4), dtype=float)
    limits = test["limit"].to_numpy()
    cross_day = test.cross_day.to_numpy()
    never = evaluate_alerts(forecasts, limits, cross_day, 99, 3)
    always = evaluate_alerts(forecasts, limits, cross_day, 0, 3)
    assert len(test) == 800
    assert never["false_alarms"] == 0
    assert never["misses"] == 276
    assert never["cost"] == 1.035
    assert always["false_alarms"] == 524
    assert always["misses"] == 0
    assert always["cost"] == 0.655


@pytest.mark.parametrize("day", SimConfig().marks)
def test_br06_future_columns_cannot_change_features(
    simulated: tuple[pd.DataFrame, np.ndarray], day: int
) -> None:
    """BR06, BR09: future cumulative spending and target do not enter day-d features."""
    frame, _ = simulated
    before = build_mark_table(frame, marks=(day,))[list(FEATURES)]
    modified = frame.copy()
    rng = np.random.default_rng(day)
    modified["total"] = rng.integers(0, 10**9, size=len(modified))
    for future_day in (5, 10, 15, 20, 25, 30):
        if future_day > day:
            modified[f"cumulative_{future_day}"] = rng.integers(0, 10**9, size=len(modified))
    after = build_mark_table(modified, marks=(day,))[list(FEATURES)]
    pd.testing.assert_frame_equal(before, after, check_exact=True)


def test_monotonic_cumulative_and_cross_day(simulated: tuple[pd.DataFrame, np.ndarray]) -> None:
    frame, daily = simulated
    assert np.issubdtype(daily.dtype, np.integer)
    assert np.all(daily >= 0)
    cumulative = np.cumsum(daily, axis=2)
    assert np.all(np.diff(cumulative, axis=2) >= 0)
    for row in frame.itertuples(index=False):
        amounts = cumulative[row.household_id, row.month]
        expected_cross = int(np.argmax(amounts > row.limit)) + 1 if amounts[-1] > row.limit else 0
        assert row.cross_day == expected_cross
        assert row.total == amounts[-1]


@given(
    forecasts=st.lists(st.integers(min_value=0, max_value=10**8), min_size=1, max_size=20),
    actuals=st.lists(st.integers(min_value=1, max_value=10**8), min_size=1, max_size=20),
)
def test_wape_nonnegative(forecasts: list[int], actuals: list[int]) -> None:
    size = min(len(forecasts), len(actuals))
    assert wape(np.asarray(forecasts[:size]), np.asarray(actuals[:size])) >= 0


@given(
    crosses=st.lists(
        st.one_of(st.just(0), st.integers(min_value=11, max_value=30)), min_size=1, max_size=20
    ),
    penalty=st.integers(min_value=1, max_value=10),
)
def test_always_alert_cost_is_nonover_rate(crosses: list[int], penalty: int) -> None:
    cross_day = np.asarray(crosses)
    score = evaluate_alerts(
        np.ones((len(crosses), 4)), np.ones(len(crosses)), cross_day, 0, penalty
    )
    assert score["cost"] == sum(day == 0 for day in crosses) / len(crosses)
