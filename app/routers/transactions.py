"""Transaction HTTP adapter."""

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.deps import get_session, get_user_id
from app.schemas.api import DeleteInput, TransactionInput, TransactionPatch
from app.services import tx_service


router = APIRouter(prefix="/api", tags=["transactions"])


@router.post("/periods/{period_id}/transactions", status_code=201)
def create(
    period_id: int,
    payload: TransactionInput,
    request: Request,
    user_id: int = Depends(get_user_id),
    session: Session = Depends(get_session),
):
    """BR05, BR06, BR08, BR16, BR19: create an owned transaction."""
    return tx_service.create_transaction(
        session,
        user_id,
        period_id,
        payload.model_dump(),
        request.app.state.business_config,
        demo_mode=request.app.state.demo_mode,
        today_override=request.app.state.today_override,
    )


@router.get("/periods/{period_id}/transactions")
def list_all(
    period_id: int, user_id: int = Depends(get_user_id), session: Session = Depends(get_session)
):
    """BR06, BR07, BR19: list the current owned transaction versions."""
    return tx_service.list_transactions(session, user_id, period_id)


@router.patch("/transactions/{transaction_id}")
def revise(
    transaction_id: int,
    payload: TransactionPatch,
    request: Request,
    user_id: int = Depends(get_user_id),
    session: Session = Depends(get_session),
):
    """BR07, BR17, BR19: append a correction version."""
    return tx_service.revise_transaction(
        session,
        user_id,
        transaction_id,
        payload.model_dump(exclude_unset=True, exclude_none=True),
        delete=False,
        demo_mode=request.app.state.demo_mode,
        today_override=request.app.state.today_override,
    )


@router.delete("/transactions/{transaction_id}")
def remove(
    transaction_id: int,
    request: Request,
    payload: DeleteInput | None = None,
    user_id: int = Depends(get_user_id),
    session: Session = Depends(get_session),
):
    """BR07, BR17, BR19: append a soft-delete version."""
    return tx_service.revise_transaction(
        session,
        user_id,
        transaction_id,
        payload.model_dump() if payload else {},
        delete=True,
        demo_mode=request.app.state.demo_mode,
        today_override=request.app.state.today_override,
    )


@router.get("/periods/{period_id}/review")
def review(
    period_id: int, user_id: int = Depends(get_user_id), session: Session = Depends(get_session)
):
    """BR16, BR19: show suggestions for one owned period."""
    return tx_service.list_review(session, user_id, period_id)


@router.post("/transactions/{transaction_id}/review")
def reviewed(
    transaction_id: int,
    user_id: int = Depends(get_user_id),
    session: Session = Depends(get_session),
):
    """BR16, BR19: mark a suggestion reviewed."""
    return tx_service.mark_reviewed(session, user_id, transaction_id)
