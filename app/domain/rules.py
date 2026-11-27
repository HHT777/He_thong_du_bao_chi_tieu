"""Pure calendar, limit, transaction, and review rules."""

import calendar
from dataclasses import dataclass
from datetime import date, datetime
from statistics import median
from typing import Iterable

from app.config import BusinessConfig


@dataclass(frozen=True)
class LedgerVersion:
    """BR06, BR07: one as-entered version of a transaction."""

    transaction_id: int
    version: int
    txn_date: date
    entered_at: datetime
    amount_vnd: int
    category_id: int | None
    is_deleted: bool = False
    kind: str = "expense"
    reason: str | None = None


@dataclass(frozen=True)
class LimitVersion:
    """BR03: one immutable limit version."""

    version: int
    amount_vnd: int
    effective_at: datetime
    category_id: int | None = None
    id: int | None = None


def positive_vnd(amount: int) -> int:
    """BR02, BR05: accept only positive integer đồng."""
    if isinstance(amount, bool) or not isinstance(amount, int) or amount <= 0:
        raise ValueError("Số tiền phải là số nguyên đồng lớn hơn 0.")
    return amount


def month_bounds(year: int, month: int) -> tuple[date, date]:
    """BR01: define a budget period by one calendar month."""
    if not 1900 <= year <= 9999 or not 1 <= month <= 12:
        raise ValueError("Kỳ ngân sách phải là một tháng dương lịch hợp lệ.")
    return date(year, month, 1), date(year, month, calendar.monthrange(year, month)[1])


def validate_transaction(
    amount_vnd: int,
    txn_date: date,
    entered_at: datetime,
    today: date,
    year: int,
    month: int,
    *,
    kind: str,
    method: str,
) -> None:
    """BR05, BR06: validate money, calendar date, and actual entry time."""
    positive_vnd(amount_vnd)
    if kind not in {"expense", "income"} or not method.strip():
        raise ValueError("Loại hoặc phương thức giao dịch không hợp lệ.")
    first, last = month_bounds(year, month)
    if not first <= txn_date <= last:
        raise ValueError("Ngày giao dịch phải thuộc kỳ ngân sách.")
    if txn_date > today or entered_at.date() > today:
        raise ValueError("Ngày giao dịch hoặc ngày nhập không được ở tương lai.")


def validate_revision(reason: str | None, *, period_closed: bool) -> str:
    """BR07, BR17: revisions are new records; closed periods need a reason."""
    cleaned = (reason or "").strip()
    if period_closed and not cleaned:
        raise ValueError("Sửa dữ liệu sau đóng kỳ phải ghi lý do.")
    return cleaned


def next_transaction_revision(
    prior: Iterable[LedgerVersion],
    transaction_id: int,
    txn_date: date,
    entered_at: datetime,
    amount_vnd: int,
    category_id: int | None,
    kind: str,
    *,
    is_deleted: bool = False,
    reason: str | None = None,
    period_closed: bool = False,
) -> LedgerVersion:
    """BR07, BR17: append a version instead of changing or deleting the old row."""
    positive_vnd(amount_vnd)
    if kind not in {"expense", "income"}:
        raise ValueError("Loại giao dịch không hợp lệ.")
    existing = [item for item in prior if item.transaction_id == transaction_id]
    if not existing:
        raise ValueError("Không tìm thấy giao dịch để sửa.")
    if entered_at < max(item.entered_at for item in existing):
        raise ValueError("Ngày nhập phiên bản mới không được trước phiên bản cũ.")
    cleaned = validate_revision(reason, period_closed=period_closed)
    return LedgerVersion(
        transaction_id=transaction_id,
        version=max(item.version for item in existing) + 1,
        txn_date=txn_date,
        entered_at=entered_at,
        amount_vnd=amount_vnd,
        category_id=category_id,
        is_deleted=is_deleted,
        kind=kind,
        reason=cleaned,
    )


def next_limit_version(
    prior: Iterable[LimitVersion], amount_vnd: int, effective_at: datetime, category_id: int | None
) -> LimitVersion:
    """BR03: create a new limit version without changing any prior version."""
    positive_vnd(amount_vnd)
    same_scope = [item for item in prior if item.category_id == category_id]
    version = max((item.version for item in same_scope), default=0) + 1
    return LimitVersion(version, amount_vnd, effective_at, category_id)


def current_limit(versions: Iterable[LimitVersion], as_of: datetime) -> LimitVersion | None:
    """BR03: return the last total-limit version effective at a timestamp."""
    available = [
        item for item in versions if item.category_id is None and item.effective_at <= as_of
    ]
    return max(available, key=lambda item: (item.effective_at, item.version)) if available else None


def category_limit_warnings(total_vnd: int, category_limits_vnd: Iterable[int]) -> list[str]:
    """BR02: warn without blocking when category limits exceed the total."""
    positive_vnd(total_vnd)
    amounts = list(category_limits_vnd)
    for amount in amounts:
        positive_vnd(amount)
    if sum(amounts) > total_vnd:
        return ["Tổng hạn mức nhóm vượt hạn mức tổng; bạn vẫn có thể tiếp tục."]
    return []


def as_of_entries(versions: Iterable[LedgerVersion], day: date) -> list[LedgerVersion]:
    """BR06, BR07: use the latest entered version visible on day d, then txn_date ≤ d."""
    latest: dict[int, LedgerVersion] = {}
    for item in versions:
        if item.entered_at.date() > day:
            continue
        previous = latest.get(item.transaction_id)
        if previous is None or (item.entered_at, item.version) > (
            previous.entered_at,
            previous.version,
        ):
            latest[item.transaction_id] = item
    return [item for item in latest.values() if not item.is_deleted and item.txn_date <= day]


def cumulative_vnd(versions: Iterable[LedgerVersion], day: date) -> int:
    """BR06, BR07: sum visible expense versions by day d."""
    return sum(item.amount_vnd for item in as_of_entries(versions, day) if item.kind == "expense")


def duplicate_ids(
    versions: Iterable[LedgerVersion],
    day: date,
    amount_vnd: int,
    category_id: int | None,
    as_of: date,
) -> list[int]:
    """BR08: identify suspected duplicates without silently removing them."""
    positive_vnd(amount_vnd)
    return [
        item.transaction_id
        for item in as_of_entries(versions, as_of)
        if item.txn_date == day
        and item.amount_vnd == amount_vnd
        and item.category_id == category_id
        and item.kind == "expense"
    ]


def review_reasons(
    amount_vnd: int,
    category_id: int | None,
    prior: Iterable[LedgerVersion],
    limit_vnd: int,
    config: BusinessConfig,
) -> list[str]:
    """BR16: suggest review for an outlier; never reject the transaction."""
    positive_vnd(amount_vnd)
    positive_vnd(limit_vnd)
    same = [
        item.amount_vnd
        for item in prior
        if item.category_id == category_id and item.kind == "expense"
    ]
    reasons = []
    if len(same) >= config.review_min_samples and amount_vnd > (
        config.review_median_multiplier * median(same)
    ):
        reasons.append("Số tiền vượt ngưỡng trung vị của nhóm.")
    if amount_vnd > config.review_limit_fraction * limit_vnd:
        reasons.append("Số tiền vượt ngưỡng tỷ lệ hạn mức tổng.")
    return reasons
