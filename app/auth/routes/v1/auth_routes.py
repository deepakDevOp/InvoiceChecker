"""
Auth router — thin HTTP handlers that delegate to the service layer.

Endpoints:
  POST /auth/register   → Register a new CA firm
  POST /auth/login      → Authenticate and receive JWT
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from loguru import logger

from app.auth import auth_exceptions, auth_service
from app.auth.auth_schemas import (
    LoginRequest,
    MessageResponse,
    RegisterRequest,
    RegisterResponse,
    TokenResponse,
    RefreshTokenRequest,
)
from app.core.config import settings
from app.core.database import get_db
from app.core.security import create_access_token, create_refresh_token

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post(
    "/register",
    response_model=RegisterResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new CA firm",
    responses={
        409: {"model": MessageResponse, "description": "Email or unique field conflict"},
        422: {"description": "Validation error"},
    },
)
async def register(data: RegisterRequest, db: AsyncSession = Depends(get_db)):
    """
    Register a new CA firm account.

    Required: name, email, password.
    Optional: phone, firm_registration_number, pan, address, city, state, pincode.
    """
    logger.info(f"Received registration request for {data.email}")
    try:
        firm = await auth_service.register_firm(db, data)
    except auth_exceptions.EmailAlreadyExistsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=exc.message,
        )
    except auth_exceptions.DuplicateFieldError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=exc.message,
        )

    return firm


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Login and receive JWT access token",
    responses={
        401: {"model": MessageResponse, "description": "Invalid credentials"},
        403: {"model": MessageResponse, "description": "Account deactivated"},
    },
)
async def login(data: LoginRequest, db: AsyncSession = Depends(get_db)):
    """
    Authenticate a CA firm and return a JWT access token.
    """
    logger.info(f"Received login request for {data.email}")
    try:
        firm = await auth_service.authenticate_firm(db, data.email, data.password)
    except auth_exceptions.InvalidCredentialsError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=exc.message,
        )
    except auth_exceptions.AccountDeactivatedError as exc:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=exc.message,
        )

    access_token = create_access_token(
        firm_id=firm.id,
        name=firm.name,
        email=firm.email,
        is_admin=firm.is_admin,
        last_login=firm.last_login
    )
    refresh_token = create_refresh_token(firm.id)

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


@router.post(
    "/refresh",
    response_model=TokenResponse,
    summary="Refresh access token",
    responses={
        401: {"model": MessageResponse, "description": "Invalid token"},
        403: {"model": MessageResponse, "description": "Account deactivated"},
    },
)
async def refresh(data: RefreshTokenRequest, db: AsyncSession = Depends(get_db)):
    """
    Exchange a valid refresh token for a new access token and refresh token.
    """
    logger.info("Received token refresh request")
    try:
        firm = await auth_service.refresh_access_token(db, data.refresh_token)
    except auth_exceptions.InvalidTokenError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=exc.message,
        )
    except auth_exceptions.AccountDeactivatedError as exc:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=exc.message,
        )

    access_token = create_access_token(
        firm_id=firm.id,
        name=firm.name,
        email=firm.email,
        is_admin=firm.is_admin,
        last_login=firm.last_login
    )
    new_refresh_token = create_refresh_token(firm.id)

    return TokenResponse(
        access_token=access_token,
        refresh_token=new_refresh_token,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )
