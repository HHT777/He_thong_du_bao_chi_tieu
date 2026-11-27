"""Opt-in demo HTTP adapter."""

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.deps import get_session, get_user_id
from app.schemas.api import AdvanceInput, DemoSeedInput
from app.services import demo_service


router = APIRouter(prefix="/api/demo", tags=["demo"])


@router.post("/seed", status_code=201)
def seed(
    request: Request,
    payload: DemoSeedInput | None = None,
    session: Session = Depends(get_session),
):
    """Create an isolated demo owner and six history months."""
    return demo_service.seed_demo(
        session,
        request.app.state.jwt_secret,
        request.app.state.today_override,
        email=payload.email if payload else None,
        password=payload.password if payload else None,
    )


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


@router.post("/reset", status_code=201)
def reset(
    request: Request,
    user_id: int = Depends(get_user_id),
    session: Session = Depends(get_session),
):
    """BR19: restore a fresh demo data copy for an authenticated demo owner."""
    return demo_service.reset_demo(session, user_id, request.app.state.jwt_secret)
