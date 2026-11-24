"""P4 Stage A: pure rules and migrated logic cases from the JS prototype."""

from datetime import date, datetime, timezone

import pytest
from hypothesis import example, given, strategies as st

from app.config import MODEL_TRAINING_MONTH_DAYS, BusinessConfig
from app.domain.alerts import (
    AlertState,
    alert_content,
    can_issue_alert,
    threshold_reached,
    validate_decision,
)
from app.domain.forecasting import checkpoint_features, fallback_forecast, forecast_at
from app.domain.reconciliation import AlertSnapshot, ForecastSnapshot, reconcile_period
from app.domain.rules import (
    LedgerVersion,
    LimitVersion,
    as_of_entries,
    category_limit_warnings,
    cumulative_vnd,
    current_limit,
    duplicate_ids,
    month_bounds,
    next_limit_version,
    next_transaction_revision,
    positive_vnd,
    review_reasons,
    validate_revision,
    validate_transaction,
)


def stamp(year: int, month: int, day: int) -> datetime:
    return datetime(year, month, day, tzinfo=timezone.utc)


def entry(
    transaction_id: int,
    txn_day: int,
    amount: int,
    *,
    entered_day: int | None = None,
    version: int = 1,
    deleted: bool = False,
    category_id: int | None = 1,
) -> LedgerVersion:
    return LedgerVersion(
        transaction_id,
        version,
        date(2026, 5, txn_day),
        stamp(2026, 5, entered_day or txn_day),
        amount,
        category_id,
        deleted,
    )


def test_br01_calendar_month_and_owner_key():
    assert month_bounds(2024, 2) == (date(2024, 2, 1), date(2024, 2, 29))
    assert month_bounds(2025, 2)[1].day == 28
    with pytest.raises(ValueError):
        month_bounds(2026, 13)


def test_br02_total_required_and_category_excess_is_warning():
    assert category_limit_warnings(100, [60, 50])
    assert not category_limit_warnings(100, [60, 40])
    with pytest.raises(ValueError):
        category_limit_warnings(0, [])
    with pytest.raises(ValueError):
        positive_vnd(10.5)


def test_br03_new_limit_version_keeps_prior_and_effective_time():
    prior = [LimitVersion(1, 100, stamp(2026, 5, 1), id=7)]
    later = next_limit_version(prior, 130, stamp(2026, 5, 11), None)
    assert later.version == 2 and later.amount_vnd == 130
    assert prior[0].amount_vnd == 100
    assert current_limit([*prior, later], stamp(2026, 5, 10)) == prior[0]
    assert current_limit([*prior, later], stamp(2026, 5, 12)) == later
    assert current_limit(prior, stamp(2026, 4, 30)) is None
    assert next_limit_version(prior, 50, stamp(2026, 5, 1), 4).version == 1


def test_br04_alert_freezes_limit_version_and_content():
    content = alert_content(
        120, 100, 140, 0.7, 100, 7, ("Ăn uống", 50), "lr", date(2026, 5, 10), {"a": 10}
    )
    assert content["limit_version_id"] == 7
    assert content["difference_vnd"] == 20
    assert content["top_category"] == ("Ăn uống", 50)


def test_br05_reject_nonpositive_money_and_future_transaction():
    with pytest.raises(ValueError, match="lớn hơn 0"):
        validate_transaction(
            -5,
            date(2026, 5, 1),
            stamp(2026, 5, 1),
            date(2026, 5, 4),
            2026,
            5,
            kind="expense",
            method="cash",
        )
    with pytest.raises(ValueError, match="tương lai"):
        validate_transaction(
            100,
            date(2026, 5, 5),
            stamp(2026, 5, 5),
            date(2026, 5, 4),
            2026,
            5,
            kind="expense",
            method="cash",
        )
    with pytest.raises(ValueError, match="thuộc kỳ"):
        validate_transaction(
            100,
            date(2026, 6, 1),
            stamp(2026, 5, 1),
            date(2026, 6, 4),
            2026,
            5,
            kind="expense",
            method="cash",
        )
    with pytest.raises(ValueError, match="phương thức"):
        validate_transaction(
            100,
            date(2026, 5, 1),
            stamp(2026, 5, 1),
            date(2026, 5, 4),
            2026,
            5,
            kind="expense",
            method="",
        )


def test_br06_both_transaction_and_entry_dates_gate_as_of():
    rows = [entry(1, 8, 100), entry(2, 9, 200, entered_day=11), entry(3, 11, 300)]
    assert cumulative_vnd(rows, date(2026, 5, 10)) == 100
    assert cumulative_vnd(rows, date(2026, 5, 11)) == 600
    assert len(as_of_entries(rows, date(2026, 5, 10))) == 1


def test_br06_income_is_visible_but_excluded_from_expense_forecast():
    rows = [
        entry(1, 8, 100),
        LedgerVersion(2, 1, date(2026, 5, 9), stamp(2026, 5, 9), 900, 1, kind="income"),
    ]
    assert len(as_of_entries(rows, date(2026, 5, 10))) == 2
    assert cumulative_vnd(rows, date(2026, 5, 10)) == 100
    assert (
        checkpoint_features(rows, date(2026, 5, 10), 1000, [100, 100, 100])["cumulative_normalized"]
        == 0.1
    )


@example(future_txn_day=8, future_entry_day=11, amount=123_000)
@given(
    future_txn_day=st.integers(min_value=1, max_value=31),
    future_entry_day=st.integers(min_value=11, max_value=31),
    amount=st.integers(min_value=1, max_value=100_000_000),
)
def test_br06_hypothesis_future_entry_never_changes_day10_forecast(
    future_txn_day: int, future_entry_day: int, amount: int
):
    base = [entry(1, 8, 100)]
    future = LedgerVersion(
        2,
        1,
        date(2026, 5, future_txn_day),
        stamp(2026, 5, future_entry_day),
        amount,
        1,
    )
    config = BusinessConfig()
    first = forecast_at(base, date(2026, 5, 10), 1000, [], config)
    second = forecast_at([*base, future], date(2026, 5, 10), 1000, [], config)
    assert first == second


def test_br07_revision_and_soft_delete_change_current_but_not_past():
    original = entry(1, 8, 100)
    revised = next_transaction_revision(
        [original],
        1,
        date(2026, 5, 8),
        stamp(2026, 5, 12),
        150,
        1,
        "expense",
        reason="sửa số tiền",
        period_closed=False,
    )
    deleted = next_transaction_revision(
        [original, revised],
        1,
        date(2026, 5, 8),
        stamp(2026, 5, 15),
        150,
        1,
        "expense",
        is_deleted=True,
        reason="xóa nhầm",
        period_closed=True,
    )
    assert revised.version == 2 and deleted.version == 3
    assert original.amount_vnd == 100 and deleted.reason == "xóa nhầm"
    assert cumulative_vnd([original, revised, deleted], date(2026, 5, 10)) == 100
    assert cumulative_vnd([original, revised, deleted], date(2026, 5, 13)) == 150
    assert cumulative_vnd([original, revised, deleted], date(2026, 5, 16)) == 0
    assert validate_revision("  ghi nhầm  ", period_closed=True) == "ghi nhầm"
    with pytest.raises(ValueError, match="lý do"):
        validate_revision("", period_closed=True)


def test_br08_suspected_duplicate_requires_explicit_force_later():
    rows = [entry(1, 8, 123_000)]
    assert duplicate_ids(rows, date(2026, 5, 8), 123_000, 1, date(2026, 5, 10)) == [1]
    assert duplicate_ids(rows, date(2026, 5, 8), 123_001, 1, date(2026, 5, 10)) == []
    assert duplicate_ids(rows, date(2026, 5, 8), 123_000, 2, date(2026, 5, 10)) == []
    assert len(rows) == 1


def test_br09_only_configured_marks_and_active_features():
    assert MODEL_TRAINING_MONTH_DAYS == 30
    rows = [entry(1, 8, 100)]
    features = checkpoint_features(rows, date(2026, 5, 10), 1000, [400, 500, 600])
    assert features["cumulative_normalized"] == 0.1
    assert features["linear_normalized"] == 0.3
    assert features["previous_three_normalized"] == 0.5
    with pytest.raises(ValueError, match="mốc"):
        forecast_at(rows, date(2026, 5, 9), 1000, [], BusinessConfig())


def test_br10_fallback_uses_calendar_length_and_low_confidence():
    assert fallback_forecast(100, date(2026, 4, 10)) == 300
    assert fallback_forecast(100, date(2025, 2, 10)) == 280
    assert fallback_forecast(100, date(2024, 2, 10)) == 290
    assert fallback_forecast(100, date(2026, 5, 10)) == 310
    result = forecast_at([entry(1, 8, 100)], date(2026, 5, 10), 1000, [], BusinessConfig())
    assert result.point_vnd == 310 and result.confidence == "thấp"
    assert "30 ngày" in result.limitations[0]


def test_br10_active_predictor_called_with_day_d_features():
    calls = []

    def predict(features, day):
        calls.append((features, day))
        return {"point": 900, "lo80": 700, "hi80": 1100, "p_exceed": 0.2, "method": "lr"}

    result = forecast_at(
        [entry(1, 8, 100)], date(2026, 5, 10), 1000, [400, 500, 600], BusinessConfig(), predict
    )
    assert result.method == "lr" and result.point_vnd == 900
    assert calls[0][1] == 10 and calls[0][0]["cumulative_normalized"] == 0.1
    assert calls[0][0]["limit"] == 1000
    assert calls[0][0]["last_transaction_day"] == 8
    assert calls[0][0]["last_entry_day"] == 8
    assert "mark_day" not in calls[0][0]


def test_br10_active_joblib_contract_is_usable_without_retraining():
    from ngansach.forecast_service import predict

    result = forecast_at(
        [entry(1, 8, 100_000)],
        date(2026, 5, 10),
        10_000_000,
        [8_000_000, 9_000_000, 10_000_000],
        BusinessConfig(),
        predict,
    )
    assert result.method == "lr"
    assert isinstance(result.point_vnd, int) and result.point_vnd >= 0
    assert result.lo80_vnd is not None and result.hi80_vnd is not None


def test_br11_theta_and_probability_policies():
    theta = BusinessConfig()
    assert threshold_reached(1010, 1000, None, theta)
    assert not threshold_reached(1009, 1000, 1.0, theta)
    probability = BusinessConfig(alert_policy="probability")
    assert threshold_reached(0, 1000, 0.41, probability)
    with pytest.raises(ValueError):
        threshold_reached(0, 1000, None, probability)


def test_br12_alert_content_contains_explanation_and_as_of():
    content = alert_content(120, 90, 150, 0.6, 100, 2, None, "fallback", date(2026, 5, 10))
    assert content["data_as_of"] == "2026-05-10"
    assert content["lo80_vnd"] == 90 and content["contributions"] == {}


def test_br13_at_most_one_open_and_reissue_conditions():
    config = BusinessConfig(alert_theta=1.0)
    old = AlertState(100, 1, "open", date(2026, 5, 10), 100)
    assert can_issue_alert(100, 100, None, 1, [], config)
    assert not can_issue_alert(200, 100, None, 1, [old], config)
    dismissed = AlertState(100, 1, "dismissed", date(2026, 5, 10), 100)
    assert not can_issue_alert(104, 100, None, 1, [dismissed], config)
    assert can_issue_alert(105, 100, None, 1, [dismissed], config)
    assert can_issue_alert(100, 100, None, 2, [dismissed], config)
    resolved = AlertState(100, 1, "resolved", date(2026, 5, 10), 100)
    assert can_issue_alert(100, 100, None, 1, [resolved], config)


def test_br14_reject_reason_and_adjusted_limit_required():
    with pytest.raises(ValueError, match="lý do"):
        validate_decision("reject", "keep", "", None)
    assert validate_decision("reject", "keep", " chi đột xuất ", None) == "chi đột xuất"
    with pytest.raises(ValueError, match="lớn hơn 0"):
        validate_decision("confirm", "adjust_limit", None, 0)
    assert validate_decision("confirm", "adjust_limit", None, 13_000_000) == ""


def test_br15_rejection_does_not_remove_alert_from_reconciliation():
    alert = AlertSnapshot(1, date(2026, 5, 10), 100, 1, "keep")
    result = reconcile_period([], 2026, 5, date(2026, 5, 31), 100, [alert], [], BusinessConfig())
    assert len(result["alerts"]) == 1
    assert result["alerts"][0]["outcome"] == "false_alarm"


def test_br16_review_is_advisory_and_needs_three_category_samples():
    config = BusinessConfig()
    prior = [entry(1, 2, 10), entry(2, 3, 10), entry(3, 4, 10)]
    assert len(review_reasons(40, 1, prior, 100, config)) == 2
    assert not review_reasons(20, 1, prior, 100, config)
    assert len(review_reasons(40, 1, prior[:2], 100, config)) == 1


def test_br17_closed_period_requires_reason_and_reconciliation_has_forecast_error():
    with pytest.raises(ValueError, match="lý do"):
        validate_revision(None, period_closed=True)
    result = reconcile_period(
        [entry(1, 8, 120)],
        2026,
        5,
        date(2026, 5, 31),
        100,
        [],
        [ForecastSnapshot(10, 110)],
        BusinessConfig(),
    )
    assert result["total_vnd"] == 120
    assert result["forecasts"][0]["error_vnd"] == -10
    assert result["missed"]


def test_br18_both_exceed_definitions_and_timely_alert():
    entries = [entry(1, 8, 60), entry(2, 20, 60)]
    alert = AlertSnapshot(1, date(2026, 5, 10), 110, 1)
    result = reconcile_period(
        entries, 2026, 5, date(2026, 5, 31), 130, [alert], [], BusinessConfig()
    )
    assert result["exceed_close"] is False and result["exceed_alert"] is True
    assert result["selected_exceed"] is False
    alternate = reconcile_period(
        entries,
        2026,
        5,
        date(2026, 5, 31),
        130,
        [alert],
        [],
        BusinessConfig(exceed_definition="limit_at_alert"),
    )
    assert alternate["selected_exceed"] is True
    assert alternate["alerts"][0]["outcome"] == "timely"
    assert alternate["lead_days"] == 10 and not alternate["missed"]


def test_br09_configuration_defaults_are_replaceable(monkeypatch):
    monkeypatch.setenv("FORECAST_MARKS", "10,20")
    monkeypatch.setenv("ALERT_POLICY", "probability")
    monkeypatch.setenv("EXCEED_DEFINITION", "limit_at_alert")
    chosen = BusinessConfig.from_environment()
    assert chosen.forecast_marks == (10, 20)
    assert chosen.alert_policy == "probability"
    assert chosen.exceed_definition == "limit_at_alert"
