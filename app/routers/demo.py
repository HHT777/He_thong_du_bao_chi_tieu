"""Opt-in demo HTTP adapter."""

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.deps import get_session, get_user_id
from app.schemas.api import AdvanceInput
from app.services import demo_service


router = APIRouter(prefix="/api/demo", tags=["demo"])


@router.post("/seed", status_code=201)
def seed(request: Request, session: Session = Depends(get_session)):
    """Create an isolated demo owner and six history months."""
    day = request.app.state.today_override or datetime.now(timezone.utc).date()
    return demo_service.seed_demo(session, request.app.state.jwt_secret, day)


@router.post("/advance")
def advance(
    payload: AdvanceInput,
    request: Request,
    user_id: int = Depends(get_user_id),
    session: Session = Depends(get_session),
):
    """BR09, BR19: step a demo month through all crossed marks."""
    return demo_service.advance_demo(
        session,
        user_id,
        payload.period_id,
        payload.days,
        payload.to_mark,
        request.app.state.business_config,
        predictor=request.app.state.predictor,
    )
