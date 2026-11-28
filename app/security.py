"""Argon2id passwords, expiring tokens, and transport security policy."""

import os
import time
from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone
from pathlib import Path
from threading import Lock
from typing import Callable
from urllib.parse import urlsplit

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError
from starlette.responses import JSONResponse

from app.errors import ApiError


HASHER = PasswordHasher()
ISSUER = "ngansach"
MAX_REQUEST_BODY_BYTES = 1_048_576
DOTENV_PATH = Path(__file__).resolve().parents[1] / ".env"
SECURITY_HEADERS = (
    (
        b"content-security-policy",
        b"default-src 'self'; base-uri 'none'; object-src 'none'; frame-ancestors 'none'; "
        b"script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; "
        b"font-src 'self'; form-action 'self'; worker-src 'none'",
    ),
    (b"x-content-type-options", b"nosniff"),
    (b"referrer-policy", b"no-referrer"),
)


def jwt_secret_from_dotenv(path: Path | None = None) -> str | None:
    """Read only JWT_SECRET from a local .env without exposing other values."""
    source = path or DOTENV_PATH
    if not source.is_file():
        return None
    for line in source.read_text(encoding="utf-8").splitlines():
        text = line.strip()
        if not text or text.startswith("#"):
            continue
        key, separator, value = text.partition("=")
        if separator and key.strip() == "JWT_SECRET":
            value = value.strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
                value = value[1:-1]
            return value or None
    return None


def cors_origins(raw: str | None = None) -> list[str]:
    """Accept only explicit HTTP(S) origins for CORS."""
    value = os.getenv("CORS_ALLOWED_ORIGINS", "") if raw is None else raw
    origins = []
    for item in value.split(","):
        origin = item.strip()
        if not origin:
            continue
        parsed = urlsplit(origin)
        if (
            "*" in origin
            or parsed.scheme not in {"http", "https"}
            or not parsed.hostname
            or parsed.username is not None
            or parsed.password is not None
            or origin != f"{parsed.scheme}://{parsed.netloc}"
        ):
            raise ValueError("CORS_ALLOWED_ORIGINS phải gồm các origin HTTP(S) tường minh.")
        try:
            _ = parsed.port
        except ValueError as error:
            raise ValueError("CORS_ALLOWED_ORIGINS có cổng không hợp lệ.") from error
        if origin not in origins:
            origins.append(origin)
    return origins


class LoginRateLimiter:
    """Reserve failed-login slots per connection IP in one process."""

    def __init__(
        self,
        max_attempts: int = 5,
        window_seconds: int = 60,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self.max_attempts = max_attempts
        self.window_seconds = window_seconds
        self.clock = clock
        self._attempts: dict[str, deque[float]] = defaultdict(deque)
        self._lock = Lock()

    def attempt(self, ip: str) -> None:
        """BR19: block the sixth unfinished login attempt in one window."""
        now = self.clock()
        with self._lock:
            attempts = self._attempts[ip]
            while attempts and now - attempts[0] >= self.window_seconds:
                attempts.popleft()
            if len(attempts) >= self.max_attempts:
                raise ApiError(
                    429, "login_rate_limited", "Đăng nhập quá nhiều lần. Vui lòng thử lại sau."
                )
            attempts.append(now)

    def success(self, ip: str) -> None:
        """BR19: clear reservations after a valid login."""
        with self._lock:
            self._attempts.pop(ip, None)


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
