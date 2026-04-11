from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class ClientCreate(BaseModel):
    """Schema for onboarding a new client."""

    name: str = Field(..., min_length=2, max_length=255)
    email: EmailStr = Field(...)
    firm_name: str | None = Field(None, max_length=255)
    address: str | None = Field(None)
    phone: str | None = Field(None, max_length=20)

    gstin: str | None = Field(
        None, max_length=15, pattern=r"^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}$"
    )
    pan: str | None = Field(None, max_length=10, pattern=r"^[A-Z]{5}[0-9]{4}[A-Z]$")


class ClientUpdate(BaseModel):
    """Schema for partially updating an existing client (PATCH semantics).

    All fields are optional — only provided fields are applied to the record.
    """

    name: str | None = Field(None, min_length=2, max_length=255)
    email: EmailStr | None = Field(None)
    firm_name: str | None = Field(None, max_length=255)
    address: str | None = Field(None)
    phone: str | None = Field(None, max_length=20)

    gstin: str | None = Field(
        None,
        max_length=15,
        pattern=r"^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}$",
    )
    pan: str | None = Field(
        None,
        max_length=10,
        pattern=r"^[A-Z]{5}[0-9]{4}[A-Z]$",
    )


class ClientResponse(BaseModel):
    """Schema for returning client data."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    ca_firm_id: UUID
    name: str
    email: str
    firm_name: str | None
    address: str | None
    phone: str | None
    gstin: str | None
    pan: str | None
    is_active: bool
    created_at: datetime
    updated_at: datetime
