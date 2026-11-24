"""Alert HTTP adapter."""

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.deps import get_session, get_user_id
from app.schemas.api import DecisionInput
from app.services import alert_service


router = APIRouter(prefix="/api/alerts", tags=["alerts"])


@router.get("")
def list_all(
    period_id: int | None = None,
    user_id: int = Depends(get_user_id),
    session: Session = Depends(get_session),
):
    """BR13, BR19: list owner-visible alerts."""
    return alert_service.list_alerts(session, user_id, period_id)


@router.post("/{alert_id}/decision")
def decide(
    alert_id: int,
    payload: DecisionInput,
    request: Request,
    user_id: int = Depends(get_user_id),
    session: Session = Depends(get_session),
):
    """BR14, BR15, BR19: append an alert decision."""
    return alert_service.decide_alert(
        session,
        user_id,
        alert_id,
        payload.model_dump(),
        demo_mode=request.app.state.demo_mode,
        today_override=request.app.state.today_override,
    )
