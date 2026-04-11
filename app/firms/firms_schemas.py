"""
Pydantic V2 schemas for the Firms module.
"""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class FirmResponse(BaseModel):
    """Schema returned for CA Firm profile reads."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    email: str
    phone: str | None
    website: str | None
    firm_registration_number: str | None
    pan: str | None
    gstin: str | None
    address: str | None
    city: str | None
    state: str | None
    pincode: str | None
    is_active: bool
    is_admin: bool
    last_login: datetime | None
    created_at: datetime
    updated_at: datetime


class FirmUpdate(BaseModel):
    """
    Partial update schema for PATCH /firms/me.

    All fields are optional — only provided fields are applied.
    """

    name: str | None = Field(None, min_length=2, max_length=255)
    email: EmailStr | None = Field(None)
    phone: str | None = Field(None, max_length=15)
    website: str | None = Field(None, max_length=255)

    firm_registration_number: str | None = Field(
        None,
        max_length=20,
        description="ICAI Firm Registration Number (e.g., 123456W)",
    )
    pan: str | None = Field(
        None,
        max_length=10,
        pattern=r"^[A-Z]{5}[0-9]{4}[A-Z]$",
        description="PAN of the firm (ABCDE1234F format)",
    )
    gstin: str | None = Field(
        None,
        max_length=15,
        pattern=r"^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}$",
        description="Firm's own GSTIN, if registered under GST",
    )

    address: str | None = Field(None)
    city: str | None = Field(None, max_length=100)
    state: str | None = Field(None, max_length=100)
    pincode: str | None = Field(
        None,
        max_length=6,
        pattern=r"^[1-9][0-9]{5}$",
        description="Indian PIN code (6 digits, non-zero leading digit)",
    )
