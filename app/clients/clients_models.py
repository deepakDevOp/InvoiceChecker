import uuid
from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Index, String, Text, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.core.database import Base


class Client(Base):
    __tablename__ = "clients"

    __table_args__ = (
        Index("idx_clients_ca_firm_id", "ca_firm_id"),
        Index("idx_clients_name", "name"),
        Index("idx_clients_email", "email"),
        Index("idx_clients_gstin", "gstin"),
    )

    __mapper_args__ = {"eager_defaults": True}

    # ── Primary key ──────────────────────────────────────────────────────────
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        server_default=text("gen_random_uuid()"),
    )

    # ── Relations ────────────────────────────────────────────────────────────
    ca_firm_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("ca_firms.id"),
        nullable=False,
        comment="The CA Firm that manages this client",
    )

    # ── Client identity ──────────────────────────────────────────────────────
    name: Mapped[str] = mapped_column(
        String(255), nullable=False, comment="Client name (Entity or Individual)"
    )
    email: Mapped[str] = mapped_column(
        String(255), unique=True, nullable=False, comment="Client contact email"
    )
    firm_name: Mapped[str | None] = mapped_column(
        String(255), nullable=True, comment="Business name, if different from name"
    )

    # ── Compliance identifiers ───────────────────────────────────────────────
    gstin: Mapped[str | None] = mapped_column(
        String(15), unique=True, nullable=True, comment="GSTIN of the client"
    )
    pan: Mapped[str | None] = mapped_column(String(10), nullable=True, comment="PAN of the client")

    # ── Reconciliation settings ───────────────────────────────────────────────
    threshold_limit: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        default=1.00,
        server_default=text("1.00"),
        comment=(
            "Maximum INR difference allowed between Books and Portal invoice amounts "
            "for a match to be classified as PARTIAL_MATCH instead of MISMATCHED. "
            "Diff == 0 → FULLY_MATCHED. Diff <= threshold → PARTIAL_MATCH. "
            "Diff > threshold → MISMATCHED."
        ),
    )
    fuzzy_matching_enabled: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default=text("true"),
        comment=(
            "When true, the reconciliation engine runs a second fuzzy-match pass "
            "(string similarity) on invoice numbers that failed exact normalized matching. "
            "Disable for audit-sensitive clients where only exact matches are acceptable."
        ),
    )

    # ── Contact details ──────────────────────────────────────────────────────
    address: Mapped[str | None] = mapped_column(Text, nullable=True)
    phone: Mapped[str | None] = mapped_column(String(20), nullable=True)

    # ── Status & Timestamps ──────────────────────────────────────────────────
    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, comment="Soft-delete flag"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        server_default=func.now(),
        nullable=False,
    )
    created_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), nullable=True, comment="ID of the entity that created this record"
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        server_default=func.now(),
        nullable=False,
    )
    updated_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), nullable=True, comment="ID of the entity that last updated this record"
    )
    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        comment="Timestamp when this record was soft-deleted",
    )
    deleted_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        nullable=True,
        comment="ID of the entity that performed the soft-deletion",
    )

    # ── Relationships ────────────────────────────────────────────────────────
    # Binding back to the CaFirm table dynamically via string reference
    ca_firm = relationship("CaFirm")
