"""Period HTTP adapter."""

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.deps import get_session, get_user_id
from app.schemas.api import PeriodInput
from app.services import period_service


router = APIRouter(prefix="/api/periods", tags=["periods"])


@router.post("", status_code=201)
def create(
    payload: PeriodInput,
    user_id: int = Depends(get_user_id),
    session: Session = Depends(get_session),
):
    """BR01, BR19: create an owned month."""
    return period_service.create_period(session, user_id, payload.year, payload.month)


@router.get("")
def list_all(user_id: int = Depends(get_user_id), session: Session = Depends(get_session)):
    """BR01, BR19: list only owned months."""
    return period_service.list_periods(session, user_id)


@router.get("/{period_id}/overview")
def overview(
    period_id: int,
    request: Request,
    user_id: int = Depends(get_user_id),
    session: Session = Depends(get_session),
):
    """BR06, BR19: show an owner-only period overview."""
    return period_service.overview(
        session,
        user_id,
        period_id,
        demo_mode=request.app.state.demo_mode,
        today_override=request.app.state.today_override,
    )
