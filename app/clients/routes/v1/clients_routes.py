from typing import Any
from uuid import UUID

from fastapi import APIRouter, HTTPException, Response, status
from loguru import logger

from app.clients import clients_exceptions, clients_schemas, clients_service
from app.clients.clients_schemas import ClientUpdate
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
) -> Any:
    """
    Onboard a new client bounded exactly to the authenticated CA firm.
    """
    logger.info(
        f"Received onboarding request from CA Firm {current_firm.id} for client: {data.email}"
    )
    try:
        client = await clients_service.create_client(db, current_firm.id, data)
    except clients_exceptions.ClientEmailAlreadyExistsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=exc.message,
        ) from exc
    except clients_exceptions.ClientGSTINAlreadyExistsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=exc.message,
        ) from exc

    return client


@router.get(
    "/",
    response_model=list[clients_schemas.ClientResponse],
    summary="List all CA Firm clients",
)
async def list_clients(
    current_firm: CurrentFirm, db: DbSession, skip: int = 0, limit: int = 100
) -> Any:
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
) -> Any:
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
        ) from exc


@router.patch(
    "/{client_id}",
    response_model=clients_schemas.ClientResponse,
    summary="Partially update a client",
    responses={
        404: {"description": "Client not found or does not belong to this firm"},
        409: {"description": "Email or GSTIN conflict with an existing client"},
        422: {"description": "Validation error (invalid GSTIN / PAN format)"},
    },
)
async def update_client(
    client_id: UUID,
    data: ClientUpdate,
    current_firm: CurrentFirm,
    db: DbSession,
) -> Any:
    """
    Partially update a client's fields. Only supplied (non-null) fields are modified.

    - Returns the updated client record on success.
    - Returns `404` if the client does not exist or belongs to a different firm.
    - Returns `409` if the new email or GSTIN is already taken.
    """
    logger.info(f"Received PATCH request for client '{client_id}' from CA Firm '{current_firm.id}'")
    try:
        return await clients_service.update_client(
            db,
            ca_firm_id=current_firm.id,
            client_id=client_id,
            data=data,
            updated_by=current_firm.id,
        )
    except clients_exceptions.ClientNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=exc.message,
        ) from exc
    except clients_exceptions.ClientEmailAlreadyExistsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=exc.message,
        ) from exc
    except clients_exceptions.ClientGSTINAlreadyExistsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=exc.message,
        ) from exc


@router.delete(
    "/{client_id}",
    summary="Soft-delete a client",
    responses={
        404: {"description": "Client not found or does not belong to this firm"},
    },
)
async def delete_client(
    client_id: UUID,
    current_firm: CurrentFirm,
    db: DbSession,
) -> Response:
    """
    Soft-delete a client by setting is_active = false.

    The client will no longer appear in list/get queries.
    Returns 204 No Content on success.
    """
    logger.info(
        f"Received DELETE request for client '{client_id}' from CA Firm '{current_firm.id}'"
    )
    try:
        await clients_service.delete_client(
            db,
            ca_firm_id=current_firm.id,
            client_id=client_id,
            deleted_by=current_firm.id,
        )
    except clients_exceptions.ClientNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=exc.message,
        ) from exc

    return Response(status_code=status.HTTP_204_NO_CONTENT)
