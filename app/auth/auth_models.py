import uuid
from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, Index, String, Text, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func

from app.core.database import Base


class CaFirm(Base):
    __tablename__ = "ca_firms"

    __table_args__ = (
        # ── Indexes on searchable / filterable fields ────────────────────────
        # UNIQUE columns (email, firm_registration_number, pan, gstin) already
        # have implicit B-tree indexes via their UNIQUE constraints.

        # Firm name — searched/filtered in admin panels and listings
        Index("idx_ca_firms_name", "name"),

        # Email — login lookups and search
        Index("idx_ca_firms_email", "email"),

        # Location filters — admin may filter firms by city or state
        Index("idx_ca_firms_city", "city"),
        Index("idx_ca_firms_state", "state"),

        # Active firms listing — filters active firms sorted by creation date
        Index("idx_ca_firms_active_created", "is_active", "created_at"),

        # Phone lookup
        Index("idx_ca_firms_phone", "phone"),
    )

    __mapper_args__ = {"eager_defaults": True}

    # ── Primary key ──────────────────────────────────────────────────────────
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        server_default=text("gen_random_uuid()"),
    )

    # ── Firm identity ────────────────────────────────────────────────────────
    name: Mapped[str] = mapped_column(
        String(255), nullable=False, comment="Firm display name"
    )
    firm_registration_number: Mapped[str | None] = mapped_column(
        String(20), unique=True, nullable=True,
        comment="ICAI Firm Registration Number (e.g., 123456W)"
    )
    pan: Mapped[str | None] = mapped_column(
        String(10), unique=True, nullable=True,
        comment="PAN of the firm (ABCDE1234F format)"
    )
    gstin: Mapped[str | None] = mapped_column(
        String(15), unique=True, nullable=True,
        comment="Firm's own GSTIN, if registered under GST"
    )

    # ── Contact details ──────────────────────────────────────────────────────
    email: Mapped[str] = mapped_column(
        String(255), unique=True, nullable=False, comment="Login email"
    )
    phone: Mapped[str | None] = mapped_column(
        String(15), nullable=True, comment="Primary contact number"
    )
    website: Mapped[str | None] = mapped_column(
        String(255), nullable=True, comment="Firm website URL"
    )

    # ── Address ──────────────────────────────────────────────────────────────
    address: Mapped[str | None] = mapped_column(
        Text, nullable=True, comment="Full office address"
    )
    city: Mapped[str | None] = mapped_column(
        String(100), nullable=True
    )
    state: Mapped[str | None] = mapped_column(
        String(100), nullable=True
    )
    pincode: Mapped[str | None] = mapped_column(
        String(6), nullable=True, comment="Indian PIN code"
    )

    # ── Auth ─────────────────────────────────────────────────────────────────
    hashed_password: Mapped[str] = mapped_column(
        String, nullable=False
    )

    # ── Account status ───────────────────────────────────────────────────────
    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True,
        comment="Soft-deactivation flag"
    )
    is_admin: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False,
        comment="Platform admin flag"
    )

    # ── Timestamps ───────────────────────────────────────────────────────────
    last_login: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True,
        comment="Timestamp of last successful login"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        server_default=func.now(),
        nullable=False,
    )
