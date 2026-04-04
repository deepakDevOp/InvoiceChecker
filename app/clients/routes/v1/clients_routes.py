from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from loguru import logger

from app.clients import clients_schemas, clients_service, clients_exceptions
from app.core.dependencies import CurrentFirm, DbSession

router = APIRouter(prefix="/clients", tags=["Clients"])

@router.post(
    "/",
    response_model=clients_schemas.ClientResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Onboard a new Client",
)
async def create_client(
    data: clients_schemas.ClientCreate,
    current_firm: CurrentFirm,
    db: DbSession,
):
    """
    Onboard a new client bounded exactly to the authenticated CA firm.
    """
    logger.info(f"Received onboarding request from CA Firm {current_firm.id} for client: {data.email}")
    try:
        client = await clients_service.create_client(db, current_firm.id, data)
    except clients_exceptions.ClientEmailAlreadyExistsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=exc.message,
        )
    except clients_exceptions.ClientGSTINAlreadyExistsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=exc.message,
        )
        
    return client


@router.get(
    "/",
    response_model=list[clients_schemas.ClientResponse],
    summary="List all CA Firm clients",
)
async def list_clients(
    current_firm: CurrentFirm,
    db: DbSession,
    skip: int = 0, 
    limit: int = 100
):
    """
    Fetch all active clients associated directly with the authenticated CA Firm.
    Supports basic numerical pagination via ?skip=0&limit=100 parameters.
    """
    logger.info(f"Retrieving paginated clients list for CA Firm {current_firm.id}")
    return await clients_service.get_firm_clients(db, current_firm.id, skip=skip, limit=limit)


@router.get(
    "/{client_id}",
    response_model=clients_schemas.ClientResponse,
    summary="Get a single client by ID",
)
async def get_client(
    client_id: UUID,
    current_firm: CurrentFirm,
    db: DbSession,
):
    """
    Fetch a single active client securely bounded to the CA Firm context.
    """
    logger.info(f"Retrieving client {client_id} for CA Firm {current_firm.id}")
    try:
        return await clients_service.get_client_by_id(db, current_firm.id, client_id)
    except clients_exceptions.ClientNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=exc.message,
        )
