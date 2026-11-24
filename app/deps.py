"""FastAPI dependencies for sessions and authenticated ownership."""

from collections.abc import Iterator

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import User
from app.errors import ApiError
from app.security import token_user_id


bearer = HTTPBearer(auto_error=False)


def get_session(request: Request) -> Iterator[Session]:
    """BR19: provide a request-scoped database session."""
    with request.app.state.session_factory() as session:
        try:
            yield session
        except Exception:
            session.rollback()
            raise


def get_user_id(
    request: Request,
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    session: Session = Depends(get_session),
) -> int:
    """BR19: authenticate a current user before any private query."""
    if credentials is None:
        raise ApiError(401, "authentication_required", "Bạn cần đăng nhập.")
    user_id = token_user_id(credentials.credentials, request.app.state.jwt_secret)
    if session.scalar(select(User.id).where(User.id == user_id)) is None:
        raise ApiError(401, "invalid_token", "Phiên đăng nhập không hợp lệ hoặc đã hết hạn.")
    return user_id
