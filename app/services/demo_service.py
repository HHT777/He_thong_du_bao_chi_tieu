"""Deterministic demo seed and simulated-day progression."""

import calendar
import hashlib
import json
import secrets
from dataclasses import replace
from datetime import date, datetime, time, timedelta, timezone

import numpy as np
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import BusinessConfig
from app.db.models import BudgetLimit, BudgetPeriod, Category, TransactionRecord, User
from app.errors import ApiError
from app.security import hash_password, issue_token
from app.services.common import owned_period
from app.services.forecast_service import run_forecast
from ngansach.config import SimConfig
from ngansach.sim.generator import generate_with_daily


CATEGORY_NAMES = ("Ăn uống", "Nhà ở", "Đi lại", "Y tế", "Giải trí", "Khác")
CATEGORY_WEIGHTS = (0.38, 0.20, 0.14, 0.12, 0.06, 0.10)


def demo_data_fingerprint(session: Session, user_id: int) -> str:
    """Hash canonical demo rows without account IDs, tokens or password hashes."""
    periods = session.scalars(
        select(BudgetPeriod)
        .where(BudgetPeriod.user_id == user_id)
        .order_by(BudgetPeriod.year, BudgetPeriod.month)
    ).all()
    categories = session.scalars(select(Category).where(Category.user_id == user_id)).all()
    names = {row.id: row.name for row in categories}
    rows = []
    for period in periods:
        limits = session.scalars(
            select(BudgetLimit)
            .where(BudgetLimit.period_id == period.id)
            .order_by(BudgetLimit.version)
        ).all()
        transactions = session.scalars(
            select(TransactionRecord)
            .where(TransactionRecord.period_id == period.id)
            .order_by(TransactionRecord.id)
        ).all()
        rows.append(
            {
                "month": [period.year, period.month],
                "status": period.status,
                "simulated_today": period.simulated_today.isoformat()
                if period.simulated_today
                else None,
                "limits": [
                    [row.amount_vnd, row.effective_at.isoformat(), row.note] for row in limits
                ],
                "transactions": [
                    [
                        row.txn_date.isoformat(),
                        row.entered_at.isoformat(),
                        row.amount_vnd,
                        names.get(row.category_id),
                        row.kind,
                        row.method,
                    ]
                    for row in transactions
                ],
            }
        )
    encoded = json.dumps(rows, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode(
        "utf-8"
    )
    return hashlib.sha256(encoded).hexdigest()


def shifted_month(day: date, offset: int) -> tuple[int, int]:
    """BR01: move across calendar months without assuming a fixed month length."""
    absolute = day.year * 12 + day.month - 1 + offset
    return absolute // 12, absolute % 12 + 1


def seed_demo(
    session: Session,
    secret: str,
    today: date | None,
    *,
    seed: int = 20261116,
    email: str | None = None,
    password: str | None = None,
) -> dict[str, object]:
    """BR01, BR05, BR06: seed one isolated user with six simulated history months."""
    today = today or datetime.now(timezone.utc).date()
    cfg = replace(SimConfig(), seed=seed, n_households=1, n_months=6)
    _, daily = generate_with_daily(cfg)
    rng = np.random.default_rng(seed + 1)
    user = User(
        email=email or f"demo-{secrets.token_hex(8)}@example.local",
        password_hash=hash_password(password or secrets.token_urlsafe(32)),
    )
    session.add(user)
    session.flush()
    categories = [Category(user_id=user.id, name=name) for name in CATEGORY_NAMES]
    session.add_all(categories)
    session.flush()
    history_totals = []
    for month_index in range(6):
        year, month = shifted_month(today, month_index - 6)
        period = BudgetPeriod(user_id=user.id, year=year, month=month, status="closed")
        session.add(period)
        session.flush()
        days_in_month = calendar.monthrange(year, month)[1]
        daily_amounts = [int(value) for value in daily[0, month_index, :days_in_month]]
        if days_in_month < 30:
            daily_amounts[-1] += int(daily[0, month_index, days_in_month:].sum())
        month_total = sum(daily_amounts)
        history_totals.append(month_total)
        limit_vnd = max(1, int(round(month_total / cfg.round_limit)) * cfg.round_limit)
        session.add(
            BudgetLimit(
                period_id=period.id,
                scope_key=0,
                version=1,
                amount_vnd=limit_vnd,
                effective_at=datetime.combine(
                    date(year, month, 1), time(hour=12), tzinfo=timezone.utc
                ),
                note="Hạn mức demo từ dữ liệu mô phỏng",
            )
        )
        for day_number, amount in enumerate(daily_amounts, start=1):
            if amount <= 0:
                continue
            count = min(amount, int(rng.integers(1, 4)))
            weights = rng.integers(1, 100, size=count)
            pieces = (amount * weights // weights.sum()).tolist()
            pieces[-1] += amount - sum(pieces)
            for piece in pieces:
                if piece <= 0:
                    continue
                txn_date = date(year, month, day_number)
                entered_day = txn_date + timedelta(days=int(rng.integers(0, 3)))
                category_index = int(rng.choice(len(categories), p=CATEGORY_WEIGHTS))
                session.add(
                    TransactionRecord(
                        period_id=period.id,
                        category_id=categories[category_index].id,
                        txn_date=txn_date,
                        entered_at=datetime.combine(
                            entered_day, time(hour=12), tzinfo=timezone.utc
                        ),
                        amount_vnd=piece,
                        kind="expense",
                        method="demo",
                        review_status="none",
                    )
                )
    current_year, current_month = shifted_month(today, 0)
    current = BudgetPeriod(
        user_id=user.id,
        year=current_year,
        month=current_month,
        simulated_today=date(current_year, current_month, 1),
    )
    session.add(current)
    session.flush()
    current_limit = max(
        1, int(round(sum(history_totals[-3:]) / 3 / cfg.round_limit)) * cfg.round_limit
    )
    session.add(
        BudgetLimit(
            period_id=current.id,
            scope_key=0,
            version=1,
            amount_vnd=current_limit,
            effective_at=datetime.combine(
                current.simulated_today, time(hour=12), tzinfo=timezone.utc
            ),
            note="Hạn mức demo đại diện",
        )
    )
    # Decision 016: reuse the highest-spend simulated month for the current demo.
    chosen_month = max(range(len(history_totals)), key=lambda index: history_totals[index])
    current_days = calendar.monthrange(current_year, current_month)[1]
    current_daily = [int(value) for value in daily[0, chosen_month, :current_days]]
    if current_days < 30:
        current_daily[-1] += int(daily[0, chosen_month, current_days:].sum())
    for day_number, amount in enumerate(current_daily, start=1):
        if amount <= 0:
            continue
        count = min(amount, int(rng.integers(1, 4)))
        weights = rng.integers(1, 100, size=count)
        pieces = (amount * weights // weights.sum()).tolist()
        pieces[-1] += amount - sum(pieces)
        for piece in pieces:
            if piece <= 0:
                continue
            txn_date = date(current_year, current_month, day_number)
            entered_day = txn_date + timedelta(days=int(rng.integers(0, 3)))
            category_index = int(rng.choice(len(categories), p=CATEGORY_WEIGHTS))
            session.add(
                TransactionRecord(
                    period_id=current.id,
                    category_id=categories[category_index].id,
                    txn_date=txn_date,
                    entered_at=datetime.combine(entered_day, time(hour=12), tzinfo=timezone.utc),
                    amount_vnd=piece,
                    kind="expense",
                    method="demo",
                    review_status="none",
                )
            )
    session.flush()
    fingerprint = demo_data_fingerprint(session, user.id)
    session.commit()
    return {
        "user_id": user.id,
        "period_id": current.id,
        "simulated_today": current.simulated_today,
        "history_months": 6,
        "seed": seed,
        "seed_fingerprint": fingerprint,
        "access_token": issue_token(user.id, secret),
        "token_type": "bearer",
        "disclaimer": "Dữ liệu mô phỏng chỉ áp dụng cho các kịch bản đã tạo.",
    }


def reset_demo(session: Session, user_id: int, secret: str) -> dict[str, object]:
    """BR19: create a fresh isolated copy of this owner's fixed demo data."""
    period = session.scalar(
        select(BudgetPeriod).where(
            BudgetPeriod.user_id == user_id, BudgetPeriod.simulated_today.is_not(None)
        )
    )
    if period is None:
        raise ApiError(404, "not_found", "Không tìm thấy tài khoản demo.")
    today = date(period.year, period.month, 1)
    return seed_demo(session, secret, today)


def advance_demo(
    session: Session,
    user_id: int,
    period_id: int | None,
    days: int | None,
    to_mark: bool,
    config: BusinessConfig,
    *,
    predictor=None,
) -> dict[str, object]:
    """BR09, BR19: advance a demo clock and run every checkpoint crossed."""
    if (days is None) == (not to_mark):
        raise ApiError(422, "invalid_advance", "Chọn số ngày hoặc mốc kế tiếp.")
    if period_id is None:
        period = session.scalar(
            select(BudgetPeriod)
            .where(BudgetPeriod.user_id == user_id, BudgetPeriod.simulated_today.is_not(None))
            .order_by(BudgetPeriod.year.desc(), BudgetPeriod.month.desc())
        )
        if period is None:
            raise ApiError(404, "not_found", "Không tìm thấy kỳ demo.")
    else:
        period = owned_period(session, user_id, period_id)
    if period.simulated_today is None:
        raise ApiError(404, "not_found", "Không tìm thấy kỳ demo.")
    if period.status != "open":
        raise ApiError(409, "period_closed", "Kỳ demo đã đóng.")
    last_day = calendar.monthrange(period.year, period.month)[1]
    start = period.simulated_today.day
    if to_mark:
        target = next(
            (mark for mark in (*config.forecast_marks, last_day) if mark > start), last_day
        )
    else:
        target = min(start + days, last_day)
    forecasts = []
    for number in range(start + 1, target + 1):
        period.simulated_today = date(period.year, period.month, number)
        session.flush()
        if number in config.forecast_marks:
            forecasts.append(
                run_forecast(
                    session,
                    user_id,
                    period.id,
                    number,
                    config,
                    demo_mode=True,
                    today_override=None,
                    predictor=predictor,
                )
            )
    session.commit()
    return {
        "period_id": period.id,
        "simulated_today": period.simulated_today,
        "forecasts": forecasts,
    }
