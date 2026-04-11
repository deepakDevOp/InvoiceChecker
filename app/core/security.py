"""
Password hashing and JWT token utilities.

Uses bcrypt for password hashing and HS256 JWT for access tokens.
All functions are pure / stateless — no DB or HTTP dependencies.
"""

from datetime import datetime, timedelta, timezone
from typing import Any
from uuid import UUID, uuid4

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import settings

# ── Password hashing ────────────────────────────────────────────────────────

_pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(plain: str) -> str:
    """Hash a plain-text password with bcrypt (cost factor 12)."""
    return _pwd_context.hash(plain)


def verify_password(plain: str, hashed: str) -> bool:
    """Verify a plain-text password against a bcrypt hash."""
    return _pwd_context.verify(plain, hashed)


# ── JWT tokens ───────────────────────────────────────────────────────────────


def create_access_token(
    firm_id: UUID | str,
    name: str,
    email: str,
    is_admin: bool,
    last_login: datetime | None,
    *,
    expires_delta: timedelta | None = None,
) -> str:
    """
    Create a signed JWT access token.

    Payload includes:
      - sub: firm_id (string)
      - id: firm_id (string)
      - name: firm name
      - email: login email
      - is_admin: platform admin bool
      - last_login: timestamp of successful login
      - jti: unique token ID (for future blocklisting)
      - exp: expiration timestamp
      - iat: issued-at timestamp
    """
    now = datetime.now(timezone.utc)
    expire = now + (expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES))
    payload = {
        "sub": str(firm_id),
        "id": str(firm_id),
        "name": name,
        "email": email,
        "is_admin": is_admin,
        "last_login": last_login.isoformat() if last_login else None,
        "jti": str(uuid4()),
        "type": "access",
        "exp": expire,
        "iat": now,
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def create_refresh_token(firm_id: UUID | str) -> str:
    """
    Create a signed JWT refresh token (long-lived).
    """
    now = datetime.now(timezone.utc)
    expire = now + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    payload = {
        "sub": str(firm_id),
        "jti": str(uuid4()),
        "type": "refresh",
        "exp": expire,
        "iat": now,
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_token(token: str, expected_type: str = "access") -> dict[str, Any]:
    """
    Decode and validate a JWT token matching expected type.
    Raises JWTError if invalid.
    """
    payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    if payload.get("type") != expected_type:
        raise JWTError("Invalid token type")
    return payload
