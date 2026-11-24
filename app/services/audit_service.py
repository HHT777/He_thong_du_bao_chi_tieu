"""Combined owner-filtered version and decision history."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Alert, BudgetLimit, Decision, TransactionRecord, TransactionRevision
from app.services.common import owned_period


def period_audit(session: Session, user_id: int, period_id: int) -> list[dict[str, object]]:
    """BR03, BR07, BR14, BR19: combine immutable events for UC10."""
    owned_period(session, user_id, period_id)
    limits = session.scalars(select(BudgetLimit).where(BudgetLimit.period_id == period_id)).all()
    transactions = session.scalars(
        select(TransactionRecord).where(TransactionRecord.period_id == period_id)
    ).all()
    transaction_ids = [row.id for row in transactions]
    revisions = (
        session.scalars(
            select(TransactionRevision).where(
                TransactionRevision.transaction_id.in_(transaction_ids)
            )
        ).all()
        if transaction_ids
        else []
    )
    alerts = session.scalars(select(Alert).where(Alert.period_id == period_id)).all()
    alert_ids = [row.id for row in alerts]
    decisions = (
        session.scalars(select(Decision).where(Decision.alert_id.in_(alert_ids))).all()
        if alert_ids
        else []
    )
    events = [
        {
            "kind": "budget_limit",
            "id": row.id,
            "at": row.effective_at.isoformat(),
            "version": row.version,
            "amount_vnd": row.amount_vnd,
        }
        for row in limits
    ]
    events.extend(
        {
            "kind": "transaction_revision",
            "id": row.id,
            "at": row.entered_at.isoformat(),
            "transaction_id": row.transaction_id,
            "version": row.version,
            "is_deleted": row.is_deleted,
            "reason": row.reason,
        }
        for row in revisions
    )
    events.extend(
        {
            "kind": "decision",
            "id": row.id,
            "at": row.created_at.isoformat(),
            "alert_id": row.alert_id,
            "choice": row.choice,
            "action": row.action,
        }
        for row in decisions
    )
    return sorted(events, key=lambda event: (event["at"], event["kind"], event["id"]))
