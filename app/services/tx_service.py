"""Transactions, append-only revisions, duplicate confirmation, and review."""

from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.clock import current_day
from app.config import BusinessConfig
from app.db.models import TransactionRecord, TransactionRevision
from app.domain.rules import (
    as_of_entries,
    duplicate_ids,
    next_transaction_revision,
    review_reasons,
    validate_transaction,
)
from app.errors import ApiError
from app.services.common import (
    entry_time,
    ledger_versions,
    owned_category,
    owned_period,
    owned_transaction,
    total_limit_on,
)


def serialize_transaction(row: TransactionRecord) -> dict[str, object]:
    """BR05, BR06: expose original transaction fields without hidden data."""
    return {
        "id": row.id,
        "period_id": row.period_id,
        "txn_date": row.txn_date,
        "entered_at": row.entered_at,
        "amount_vnd": row.amount_vnd,
        "category_id": row.category_id,
        "kind": row.kind,
        "method": row.method,
        "review_status": row.review_status,
    }


def create_transaction(
    session: Session,
    user_id: int,
    period_id: int,
    payload: dict[str, object],
    config: BusinessConfig,
    *,
    demo_mode: bool,
    today_override: date | None,
) -> dict[str, object]:
    """BR05, BR06, BR08, BR16, BR19: validate and insert an owned transaction."""
    period = owned_period(session, user_id, period_id)
    if period.status != "open":
        raise ApiError(409, "period_closed", "Kỳ đã đóng; chỉ có thể sửa qua phiên bản mới.")
    day = current_day(period, demo_mode=demo_mode, override=today_override)
    entered_at = entry_time(period, day, demo_mode=demo_mode, override=today_override)
    validate_transaction(
        payload["amount_vnd"],
        payload["txn_date"],
        entered_at,
        day,
        period.year,
        period.month,
        kind=payload["kind"],
        method=payload["method"],
    )
    category_id = payload.get("category_id")
    if category_id is not None:
        owned_category(session, user_id, category_id)
    limit = total_limit_on(session, period, day)
    versions = ledger_versions(session, period)
    matches = (
        duplicate_ids(versions, payload["txn_date"], payload["amount_vnd"], category_id, day)
        if payload["kind"] == "expense"
        else []
    )
    if matches and not payload.get("force", False):
        raise ApiError(
            409,
            "needs_confirmation",
            "Giao dịch có thể bị trùng; xác nhận để vẫn ghi.",
            duplicate_ids=matches,
        )
    review = (
        review_reasons(
            payload["amount_vnd"],
            category_id,
            as_of_entries(versions, day),
            limit.amount_vnd,
            config,
        )
        if payload["kind"] == "expense"
        else []
    )
    row = TransactionRecord(
        period_id=period_id,
        category_id=category_id,
        txn_date=payload["txn_date"],
        entered_at=entered_at,
        amount_vnd=payload["amount_vnd"],
        kind=payload["kind"],
        method=payload["method"],
        review_status="pending" if review else "none",
    )
    session.add(row)
    session.commit()
    return {**serialize_transaction(row), "review_reasons": review}


def list_transactions(session: Session, user_id: int, period_id: int) -> list[dict[str, object]]:
    """BR06, BR07, BR19: show latest nondeleted versions in an owned period."""
    period = owned_period(session, user_id, period_id)
    versions = ledger_versions(session, period)
    visible = as_of_entries(versions, date.max)
    originals = {
        row.id: row
        for row in session.scalars(
            select(TransactionRecord).where(TransactionRecord.period_id == period_id)
        ).all()
    }
    return [
        {
            **serialize_transaction(originals[item.transaction_id]),
            "txn_date": item.txn_date,
            "entered_at": item.entered_at,
            "amount_vnd": item.amount_vnd,
            "category_id": item.category_id,
            "kind": item.kind,
            "version": item.version,
        }
        for item in sorted(visible, key=lambda item: item.transaction_id)
    ]


def revise_transaction(
    session: Session,
    user_id: int,
    transaction_id: int,
    changes: dict[str, object],
    *,
    delete: bool,
    demo_mode: bool,
    today_override: date | None,
) -> dict[str, object]:
    """BR07, BR17, BR19: append one correction or soft-delete; require closed-period reason."""
    original = owned_transaction(session, user_id, transaction_id)
    period = owned_period(session, user_id, original.period_id)
    day = current_day(period, demo_mode=demo_mode, override=today_override)
    versions = [
        item for item in ledger_versions(session, period) if item.transaction_id == transaction_id
    ]
    current = max(versions, key=lambda item: item.version)
    if current.is_deleted:
        raise ApiError(409, "transaction_deleted", "Giao dịch đã được xóa mềm.")
    txn_date = changes.get("txn_date", current.txn_date)
    amount = changes.get("amount_vnd", current.amount_vnd)
    category_id = changes.get("category_id", current.category_id)
    kind = changes.get("kind", current.kind)
    if category_id is not None:
        owned_category(session, user_id, category_id)
    entered_at = entry_time(period, day, demo_mode=demo_mode, override=today_override)
    validate_transaction(
        amount,
        txn_date,
        entered_at,
        day,
        period.year,
        period.month,
        kind=kind,
        method=original.method,
    )
    new = next_transaction_revision(
        versions,
        transaction_id,
        txn_date,
        entered_at,
        amount,
        category_id,
        kind,
        is_deleted=delete,
        reason=changes.get("reason"),
        period_closed=period.status == "closed",
    )
    row = TransactionRevision(
        transaction_id=transaction_id,
        version=new.version,
        txn_date=new.txn_date,
        entered_at=new.entered_at,
        amount_vnd=new.amount_vnd,
        category_id=new.category_id,
        kind=new.kind,
        is_deleted=new.is_deleted,
        reason=new.reason or "",
    )
    session.add(row)
    session.commit()
    return {"transaction_id": transaction_id, "version": new.version, "is_deleted": delete}


def list_review(session: Session, user_id: int, period_id: int) -> list[dict[str, object]]:
    """BR16, BR19: list only pending review items in an owned period."""
    owned_period(session, user_id, period_id)
    rows = session.scalars(
        select(TransactionRecord).where(
            TransactionRecord.period_id == period_id, TransactionRecord.review_status == "pending"
        )
    ).all()
    return [serialize_transaction(row) for row in rows]


def mark_reviewed(session: Session, user_id: int, transaction_id: int) -> dict[str, object]:
    """BR16, BR19: mark a suggestion reviewed without removing the transaction."""
    row = owned_transaction(session, user_id, transaction_id)
    row.review_status = "reviewed"
    session.commit()
    return serialize_transaction(row)
