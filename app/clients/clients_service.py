from uuid import UUID
from collections.abc import Sequence
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from loguru import logger

from app.clients import clients_exceptions
from app.clients.clients_models import Client
from app.clients.clients_schemas import ClientCreate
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
        updated_by=ca_firm_id
    )
    
    try:
        async with db.begin():
            db.add(client)
            await db.flush()
    except IntegrityError as exc:
        logger.warning(f"Failed to onboard client {data.email} due to DB Constraint: {str(exc.orig)}")
        handle_client_integrity_error(exc)
        
    logger.info(f"Successfully onboarded Client {client.id} exclusively to CA Firm {ca_firm_id}")
    return client


async def get_firm_clients(db: AsyncSession, ca_firm_id: UUID, skip: int = 0, limit: int = 100) -> Sequence[Client]:
    """
    Retrieve all active clients owned squarely by the CA Firm.
    """
    logger.debug(f"Executing database fetch over clients for secure firm boundary: {ca_firm_id}")
    stmt = (
        select(Client)
        .where(Client.ca_firm_id == ca_firm_id)
        .where(Client.is_active == True)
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
        .where(Client.is_active == True)
    )
    result = await db.execute(stmt)
    client = result.scalar_one_or_none()
    
    if not client:
        raise clients_exceptions.ClientNotFoundError()
        
    return client
