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

    # Reconciliation settings
    threshold_limit: float = Field(
        default=1.00,
        ge=0.0,
        description="Max INR diff for PARTIAL_MATCH. 0 = only exact amounts match.",
    )
    fuzzy_matching_enabled: bool = Field(
        default=True,
        description="Enable fuzzy invoice-number matching as a second pass after exact matching.",
    )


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

    # Reconciliation settings
    threshold_limit: float | None = Field(
        None,
        ge=0.0,
        description="Max INR diff for PARTIAL_MATCH. Omit to leave unchanged.",
    )
    fuzzy_matching_enabled: bool | None = Field(
        None,
        description="Toggle fuzzy invoice-number matching. Omit to leave unchanged.",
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
    threshold_limit: float
    fuzzy_matching_enabled: bool
    is_active: bool
    created_at: datetime
    updated_at: datetime
