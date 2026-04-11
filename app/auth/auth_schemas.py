"""
Pydantic schemas for auth request validation and response serialization.
"""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field

# ── Register ─────────────────────────────────────────────────────────────────


class RegisterRequest(BaseModel):
    """Payload for CA firm registration."""
    
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(
        ...,
        min_length=2,
        max_length=255,
        examples=["CA Associates & Co."],
    )
    email: EmailStr = Field(
        ...,
        examples=["ca@example.com"],
    )
    password: str = Field(
        ...,
        min_length=8,
        max_length=128,
        examples=["SecureP@ss123"],
    )
    phone: str | None = Field(
        None,
        max_length=15,
        examples=["+919876543210"],
    )
    firm_registration_number: str | None = Field(
        None,
        max_length=20,
        examples=["123456W"],
    )
    pan: str | None = Field(
        None,
        max_length=10,
        pattern=r"^[A-Z]{5}[0-9]{4}[A-Z]$",
        examples=["ABCDE1234F"],
    )
    address: str | None = Field(None, max_length=500)
    city: str | None = Field(None, max_length=100)
    state: str | None = Field(None, max_length=100)
    pincode: str | None = Field(
        None,
        max_length=6,
        pattern=r"^\d{6}$",
        examples=["400001"],
    )


class RegisterResponse(BaseModel):
    """Response after successful registration."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    email: str
    phone: str | None = None
    firm_registration_number: str | None = None
    created_at: datetime


# ── Login ────────────────────────────────────────────────────────────────────


class LoginRequest(BaseModel):
    """Payload for CA firm login."""
    
    model_config = ConfigDict(str_strip_whitespace=True)

    email: EmailStr = Field(..., examples=["ca@example.com"])
    password: str = Field(..., examples=["SecureP@ss123"])


class RefreshTokenRequest(BaseModel):
    """Payload for refreshing an access token."""

    refresh_token: str


class TokenResponse(BaseModel):
    """JWT token response."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int = Field(
        description="Token lifetime in seconds",
    )


# ── Shared / Generic ────────────────────────────────────────────────────────


class MessageResponse(BaseModel):
    """Generic message response."""

    detail: str
