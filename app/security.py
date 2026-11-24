"""Argon2id passwords and expiring JWT access tokens."""

from datetime import datetime, timedelta, timezone

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

from app.errors import ApiError


HASHER = PasswordHasher()
ISSUER = "ngansach"


def hash_password(password: str) -> str:
    """BR19: hash a password with Argon2id before persistence."""
    return HASHER.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    """BR19: reject mismatches without revealing stored material."""
    try:
        return HASHER.verify(password_hash, password)
    except (VerificationError, InvalidHashError):
        return False


def issue_token(user_id: int, secret: str, *, minutes: int = 60) -> str:
    """BR19: issue an expiring access token for one owner."""
    now = datetime.now(timezone.utc)
    return jwt.encode(
        {"sub": str(user_id), "iat": now, "exp": now + timedelta(minutes=minutes), "iss": ISSUER},
        secret,
        algorithm="HS256",
    )


def token_user_id(token: str, secret: str) -> int:
    """BR19: require a valid signature, expiry, issuer, and owner id."""
    try:
        payload = jwt.decode(
            token,
            secret,
            algorithms=["HS256"],
            issuer=ISSUER,
            options={"require": ["sub", "iat", "exp", "iss"]},
        )
        user_id = int(payload["sub"])
        if user_id <= 0:
            raise ValueError("invalid owner")
        return user_id
    except (jwt.PyJWTError, ValueError, TypeError) as error:
        raise ApiError(
            401, "invalid_token", "Phiên đăng nhập không hợp lệ hoặc đã hết hạn."
        ) from error
