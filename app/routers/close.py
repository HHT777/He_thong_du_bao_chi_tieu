"""Close and reconciliation HTTP adapter."""

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.deps import get_session, get_user_id
from app.services import close_service


router = APIRouter(prefix="/api/periods", tags=["close"])


@router.post("/{period_id}/close")
def close(
    period_id: int,
    request: Request,
    user_id: int = Depends(get_user_id),
    session: Session = Depends(get_session),
):
    """BR17, BR18, BR19: close one owned period."""
    return close_service.close_period(
        session,
        user_id,
        period_id,
        request.app.state.business_config,
        demo_mode=request.app.state.demo_mode,
        today_override=request.app.state.today_override,
    )


@router.get("/{period_id}/reconciliation")
def reconciliation(
    period_id: int, user_id: int = Depends(get_user_id), session: Session = Depends(get_session)
):
    """BR17, BR19: get one owned close report."""
    return close_service.get_reconciliation(session, user_id, period_id)
