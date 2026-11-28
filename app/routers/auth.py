"""Registration and token endpoints."""

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.deps import get_session, get_user_id
from app.schemas.api import LoginInput, RegisterInput
from app.services import auth_service


router = APIRouter(prefix="/api", tags=["auth"])


@router.post("/auth/register", status_code=201)
def register(payload: RegisterInput, request: Request, session: Session = Depends(get_session)):
    """BR19: register a password hash and issue an expiring token."""
    return auth_service.register(
        session, payload.email, payload.password, request.app.state.jwt_secret
    )


@router.post("/auth/login")
def login(payload: LoginInput, request: Request, session: Session = Depends(get_session)):
    """BR19: authenticate without disclosing which credential was wrong."""
    return auth_service.login_limited(
        session,
        payload.email,
        payload.password,
        request.app.state.jwt_secret,
        request.app.state.login_limiter,
        request.client.host if request.client else "unknown",
    )


@router.get("/me")
def me(user_id: int = Depends(get_user_id), session: Session = Depends(get_session)):
    """BR19: return the authenticated user's own public fields."""
    return auth_service.me(session, user_id)
