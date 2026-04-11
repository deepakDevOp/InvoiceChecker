"""
Auth service layer — all business logic for registration and authentication.

This module is framework-agnostic: it depends only on SQLAlchemy sessions and
the domain model. No FastAPI / HTTP concepts leak in here.
"""

from datetime import datetime, timezone

from jose import JWTError
from loguru import logger
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.auth_exceptions import (
    AccountDeactivatedError,
    InvalidCredentialsError,
    InvalidTokenError,
)
from app.auth.auth_models import CaFirm
from app.auth.auth_schemas import RegisterRequest
from app.auth.utils import handle_integrity_error
from app.core.security import decode_token, hash_password, verify_password


async def register_firm(db: AsyncSession, data: RegisterRequest) -> CaFirm:
    """
    Register a new CA firm.

    1. Hash password
    2. Build CaFirm record from request data
    3. Insert into DB
    4. Handle unique constraint violations with descriptive errors

    Returns the created CaFirm instance.
    Raises EmailAlreadyExistsError or DuplicateFieldError on conflicts.
    """
    firm = CaFirm(
        name=data.name,
        email=data.email,
        hashed_password=hash_password(data.password),
        phone=data.phone,
        firm_registration_number=data.firm_registration_number,
        pan=data.pan,
        address=data.address,
        city=data.city,
        state=data.state,
        pincode=data.pincode,
    )

    logger.debug(f"Attempting to register new CA Firm: {data.email}")

    try:
        async with db.begin():
            db.add(firm)
            await db.flush()
    except IntegrityError as exc:
        logger.warning(
            f"Registration failed for {data.email} due to IntegrityError: {str(exc.orig)}"
        )
        handle_integrity_error(exc)

    logger.info(f"Successfully registered CA Firm: {firm.id} ({firm.email})")

    return firm


async def authenticate_firm(db: AsyncSession, email: str, password: str) -> CaFirm:
    """
    Authenticate a CA firm by email and password.

    1. Look up firm by email
    2. Verify password
    3. Check account is active
    4. Update last_login timestamp

    Returns the authenticated CaFirm instance.
    Raises InvalidCredentialsError or AccountDeactivatedError.
    """
    logger.debug(f"Authentication attempt for email: {email}")

    async with db.begin():
        result = await db.execute(select(CaFirm).where(CaFirm.email == email))
        firm = result.scalar_one_or_none()

        if firm is None or not verify_password(password, firm.hashed_password):
            logger.warning(
                f"Failed authentication attempt for email: {email} (Invalid Credentials)"
            )
            raise InvalidCredentialsError()

        if not firm.is_active:
            logger.warning(
                f"Failed authentication attempt for email: {email} (Account Deactivated)"
            )
            raise AccountDeactivatedError()

        # Update last_login timestamp
        firm.last_login = datetime.now(timezone.utc)

    logger.info(f"Successful authentication for CA Firm: {firm.id} ({firm.email})")
    return firm


async def refresh_access_token(db: AsyncSession, refresh_token: str) -> CaFirm:
    """
    Validate a refresh token and return the assigned CA Firm.

    Token signature and expiry are validated cryptographically via decode_token.
    No server-side blocklist — stateless JWT for this project scale.
    """
    logger.debug("Attempting to refresh access token")

    try:
        payload = decode_token(refresh_token, expected_type="refresh")
        firm_id = payload.get("sub")
    except JWTError as exc:
        logger.warning("Refresh token decode failed (invalid or expired)")
        raise InvalidTokenError() from exc

    async with db.begin():
        firm = await db.get(CaFirm, firm_id)
        if not firm:
            logger.warning(f"Firm ID {firm_id} not found from refresh token.")
            raise InvalidTokenError("Firm no longer exists.")

        if not firm.is_active:
            logger.warning(f"Refresh failed: Firm ID {firm_id} is deactivated.")
            raise AccountDeactivatedError()

        firm.last_login = datetime.now(timezone.utc)

    logger.info(f"Token refresh successful for {firm.id}")
    return firm


def logout_firm(refresh_token: str) -> None:
    """
    Stateless logout — validates the token is well-formed, then returns.

    Token revocation is not enforced server-side at this project scale.
    The client is responsible for discarding both the access and refresh tokens.
    Raises InvalidTokenError if the refresh token is malformed or expired.
    """
    logger.debug("Processing logout request")

    try:
        decode_token(refresh_token, expected_type="refresh")
    except JWTError as exc:
        logger.warning("Logout rejected — invalid or expired refresh token supplied")
        raise InvalidTokenError() from exc

    logger.info("Logout acknowledged — client should discard tokens")
