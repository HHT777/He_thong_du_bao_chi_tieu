"""Audit HTTP adapter."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.deps import get_session, get_user_id
from app.services import audit_service


router = APIRouter(prefix="/api/periods", tags=["audit"])


@router.get("/{period_id}/audit")
def audit(
    period_id: int, user_id: int = Depends(get_user_id), session: Session = Depends(get_session)
):
    """BR03, BR07, BR14, BR19: show immutable owner-only events."""
    return audit_service.period_audit(session, user_id, period_id)
