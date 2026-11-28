"""Credential checks and token issuance outside HTTP routers."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import User
from app.errors import ApiError
from app.security import LoginRateLimiter, hash_password, issue_token, verify_password


def register(session: Session, email: str, password: str, secret: str) -> dict[str, object]:
    """BR19: persist only an Argon2id hash for a new owner."""
    if session.scalar(select(User.id).where(User.email == email)):
        raise ApiError(409, "email_exists", "Email đã được đăng ký.")
    row = User(email=email, password_hash=hash_password(password))
    session.add(row)
    session.commit()
    return {
        "user_id": row.id,
        "access_token": issue_token(row.id, secret),
        "token_type": "bearer",
    }


def login(session: Session, email: str, password: str, secret: str) -> dict[str, object]:
    """BR19: verify credentials without revealing which field was wrong."""
    row = session.scalar(select(User).where(User.email == email))
    if row is None or not verify_password(password, row.password_hash):
        raise ApiError(401, "invalid_credentials", "Email hoặc mật khẩu không đúng.")
    return {
        "user_id": row.id,
        "access_token": issue_token(row.id, secret),
        "token_type": "bearer",
    }


def login_limited(
    session: Session,
    email: str,
    password: str,
    secret: str,
    limiter: LoginRateLimiter,
    client_ip: str,
) -> dict[str, object]:
    """BR19: reserve a login attempt and clear its IP window after success."""
    limiter.attempt(client_ip)
    result = login(session, email, password, secret)
    limiter.success(client_ip)
    return result


def me(session: Session, user_id: int) -> dict[str, object]:
    """BR19: expose only public fields for the authenticated owner."""
    row = session.scalar(select(User).where(User.id == user_id))
    return {"id": row.id, "email": row.email}
