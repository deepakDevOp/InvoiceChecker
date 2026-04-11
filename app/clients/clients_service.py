from collections.abc import Sequence
from datetime import datetime, timezone
from uuid import UUID

from loguru import logger
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.clients import clients_exceptions
from app.clients.clients_models import Client
from app.clients.clients_schemas import ClientCreate, ClientUpdate
from app.clients.utils import handle_client_integrity_error


async def create_client(db: AsyncSession, ca_firm_id: UUID, data: ClientCreate) -> Client:
    """
    Onboard a new Client strictly under the context of the requesting CA Firm.
    """
    logger.debug(f"Firm '{ca_firm_id}' attempting to onboard client '{data.email}'")

    client = Client(
        ca_firm_id=ca_firm_id,
        name=data.name,
        email=data.email,
        firm_name=data.firm_name,
        address=data.address,
        phone=data.phone,
        gstin=data.gstin,
        pan=data.pan,
        created_by=ca_firm_id,
        updated_by=ca_firm_id,
    )

    try:
        async with db.begin():
            db.add(client)
            await db.flush()
    except IntegrityError as exc:
        logger.warning(
            f"Failed to onboard client {data.email} due to DB Constraint: {str(exc.orig)}"
        )
        handle_client_integrity_error(exc)

    logger.info(f"Successfully onboarded Client {client.id} exclusively to CA Firm {ca_firm_id}")
    return client


async def get_firm_clients(
    db: AsyncSession, ca_firm_id: UUID, skip: int = 0, limit: int = 100
) -> Sequence[Client]:
    """
    Retrieve all active clients owned squarely by the CA Firm.
    """
    logger.debug(f"Executing database fetch over clients for secure firm boundary: {ca_firm_id}")
    stmt = (
        select(Client)
        .where(Client.ca_firm_id == ca_firm_id)
        .where(Client.is_active)
        .order_by(Client.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    result = await db.execute(stmt)
    return result.scalars().all()


async def get_client_by_id(db: AsyncSession, ca_firm_id: UUID, client_id: UUID) -> Client:
    """
    Retrieve a single active client strictly owned by the CA Firm.
    """
    logger.debug(f"Fetching client {client_id} securely constrained to CA Firm {ca_firm_id}")
    stmt = (
        select(Client)
        .where(Client.id == client_id)
        .where(Client.ca_firm_id == ca_firm_id)
        .where(Client.is_active)
    )
    result = await db.execute(stmt)
    client = result.scalar_one_or_none()

    if client is None:
        raise clients_exceptions.ClientNotFoundError()

    return client


async def update_client(
    db: AsyncSession,
    ca_firm_id: UUID,
    client_id: UUID,
    data: ClientUpdate,
    updated_by: UUID,
) -> Client:
    """
    Partially update a Client owned by the requesting CA Firm.

    Only fields explicitly provided (non-None) in the payload are applied.
    Raises ClientNotFoundError if the client doesn't exist or belongs to another firm.
    Raises ClientEmailAlreadyExistsError / ClientGSTINAlreadyExistsError on conflicts.
    """
    logger.debug(f"Firm '{ca_firm_id}' attempting to update client '{client_id}'")

    # Build the set of changed fields — ignore None values (true PATCH semantics)
    updates = data.model_dump(exclude_none=True)

    if not updates:
        logger.debug(f"No-op update for client '{client_id}' — no fields provided")
        # Still need to return the current state; fetch it first
        client = await get_client_by_id(db, ca_firm_id, client_id)
        return client

    async with db.begin():
        result = await db.execute(
            select(Client)
            .where(Client.id == client_id)
            .where(Client.ca_firm_id == ca_firm_id)
            .where(Client.is_active)
        )
        client_record = result.scalar_one_or_none()

        if client_record is None:
            raise clients_exceptions.ClientNotFoundError()

        for field, value in updates.items():
            setattr(client_record, field, value)

        client_record.updated_by = updated_by

        try:
            await db.flush()
        except IntegrityError as exc:
            logger.warning(
                f"Update failed for client '{client_id}' due to DB constraint: {str(exc.orig)}"
            )
            handle_client_integrity_error(exc)

    logger.info(f"Successfully updated Client '{client_id}' for CA Firm '{ca_firm_id}'")
    return client


async def delete_client(
    db: AsyncSession,
    ca_firm_id: UUID,
    client_id: UUID,
    deleted_by: UUID,
) -> None:
    """
    Soft-delete a Client by setting is_active = False and recording
    the deletion timestamp and actor.

    Raises ClientNotFoundError if the client does not exist, is already
    deleted, or does not belong to the requesting CA Firm.
    """
    logger.debug(f"Firm '{ca_firm_id}' attempting to soft-delete client '{client_id}'")

    async with db.begin():
        result = await db.execute(
            select(Client)
            .where(Client.id == client_id)
            .where(Client.ca_firm_id == ca_firm_id)
            .where(Client.is_active)
        )
        client = result.scalar_one_or_none()
        if client is None:
            raise clients_exceptions.ClientNotFoundError()

        if not client:
            raise clients_exceptions.ClientNotFoundError()

        client.is_active = False
        client.deleted_at = datetime.now(timezone.utc)
        client.deleted_by = deleted_by
        await db.flush()

    logger.info(f"Successfully soft-deleted Client '{client_id}' for CA Firm '{ca_firm_id}'")
