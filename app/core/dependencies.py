"""
FastAPI dependency injection factories.

Provides reusable dependencies for database sessions and authentication.
"""

from typing import Annotated
from uuid import UUID

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.auth_models import CaFirm
from app.core.database import get_db
from app.core.security import decode_token

# ── Security scheme ──────────────────────────────────────────────────────────

_bearer_scheme = HTTPBearer(auto_error=True)


# ── Current authenticated firm ───────────────────────────────────────────────


async def get_current_firm(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(_bearer_scheme)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> CaFirm:
    """
    Decode the JWT bearer token, load the CaFirm from DB, and return it.

    Raises 401 if the token is invalid, expired, or the firm does not exist.
    Raises 403 if the firm account is deactivated.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired token",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = decode_token(credentials.credentials, expected_type="access")
        firm_id_str: str | None = payload.get("sub")
        if firm_id_str is None:
            raise credentials_exception
        firm_id = UUID(firm_id_str)
    except (JWTError, ValueError) as exc:
        raise credentials_exception from exc

    result = await db.execute(select(CaFirm).where(CaFirm.id == firm_id))
    firm = result.scalar_one_or_none()

    if firm is None:
        raise credentials_exception

    if not firm.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is deactivated",
        )

    return firm


# ── Type aliases for cleaner route signatures ────────────────────────────────

DbSession = Annotated[AsyncSession, Depends(get_db)]
CurrentFirm = Annotated[CaFirm, Depends(get_current_firm)]
