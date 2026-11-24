"""Forecast HTTP adapter."""

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.deps import get_session, get_user_id
from app.schemas.api import ForecastInput
from app.services import forecast_service


router = APIRouter(prefix="/api/periods", tags=["forecasts"])


@router.post("/{period_id}/forecasts/run")
def run(
    period_id: int,
    payload: ForecastInput,
    request: Request,
    user_id: int = Depends(get_user_id),
    session: Session = Depends(get_session),
):
    """BR06, BR09, BR19: run or fetch the same forecast snapshot."""
    return forecast_service.run_forecast(
        session,
        user_id,
        period_id,
        payload.mark_day,
        request.app.state.business_config,
        demo_mode=request.app.state.demo_mode,
        today_override=request.app.state.today_override,
        predictor=request.app.state.predictor,
    )


@router.get("/{period_id}/forecasts")
def list_all(
    period_id: int, user_id: int = Depends(get_user_id), session: Session = Depends(get_session)
):
    """BR09, BR19: list forecasts for one owned period."""
    return forecast_service.list_forecasts(session, user_id, period_id)
