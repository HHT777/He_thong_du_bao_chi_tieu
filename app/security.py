"""Argon2id passwords and expiring JWT access tokens."""

from datetime import datetime, timedelta, timezone

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError
from starlette.responses import JSONResponse

from app.errors import ApiError


HASHER = PasswordHasher()
ISSUER = "ngansach"
MAX_REQUEST_BODY_BYTES = 1_048_576


class BodySizeLimitMiddleware:
    """Reject oversized HTTP requests before their body reaches API handlers."""

    def __init__(self, app, max_bytes: int = MAX_REQUEST_BODY_BYTES) -> None:
        self.app = app
        self.max_bytes = max_bytes

    async def __call__(self, scope, receive, send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        headers = dict(scope.get("headers", []))
        declared = headers.get(b"content-length")
        if declared is not None:
            try:
                if int(declared) > self.max_bytes:
                    await self._reject(scope, receive, send)
                    return
            except ValueError:
                await self._reject(scope, receive, send)
                return
        buffered = []
        size = 0
        while True:
            message = await receive()
            if message["type"] == "http.disconnect":
                return
            buffered.append(message)
            size += len(message.get("body", b""))
            if size > self.max_bytes:
                await self._reject(scope, receive, send)
                return
            if not message.get("more_body", False):
                break

        async def replay():
            return buffered.pop(0) if buffered else {"type": "http.request", "body": b""}

        await self.app(scope, replay, send)

    @staticmethod
    async def _reject(scope, receive, send) -> None:
        response = JSONResponse(
            status_code=413,
            content={"code": "body_too_large", "message": "Dữ liệu gửi lên quá lớn."},
        )
        await response(scope, receive, send)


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
