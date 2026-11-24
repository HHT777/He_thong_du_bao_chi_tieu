"""Limit version HTTP adapter."""

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.deps import get_session, get_user_id
from app.schemas.api import LimitInput
from app.services import limit_service


router = APIRouter(prefix="/api/periods", tags=["limits"])


@router.post("/{period_id}/limits", status_code=201)
def add(
    period_id: int,
    payload: LimitInput,
    request: Request,
    user_id: int = Depends(get_user_id),
    session: Session = Depends(get_session),
):
    """BR02, BR03, BR19: append one owned limit version."""
    return limit_service.add_limit(
        session,
        user_id,
        period_id,
        payload.amount_vnd,
        payload.category_id,
        payload.note,
        demo_mode=request.app.state.demo_mode,
        today_override=request.app.state.today_override,
    )


@router.get("/{period_id}/limits")
def list_all(
    period_id: int, user_id: int = Depends(get_user_id), session: Session = Depends(get_session)
):
    """BR03, BR19: list immutable versions for one owned period."""
    return limit_service.list_limits(session, user_id, period_id)
