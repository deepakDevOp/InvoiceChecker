"""
Firms router — thin HTTP handlers that delegate to the service layer.

Endpoints:
  GET    /firms/me   → Return the authenticated firm's profile
  GET    /firms/{firm_id} → Return a firm profile by ID
  PATCH  /firms/me   → Partially update the authenticated firm's profile
  DELETE /firms/me   → Soft-delete the authenticated firm's account
"""

from typing import Any
from uuid import UUID

from fastapi import APIRouter, HTTPException, Response, status
from loguru import logger

from app.core.dependencies import CurrentFirm, DbSession
from app.firms import firms_exceptions, firms_service
from app.firms.firms_schemas import FirmResponse, FirmUpdate

router = APIRouter(prefix="/firms", tags=["Firms"])


@router.get(
    "/me",
    response_model=FirmResponse,
    summary="Get the authenticated firm's profile",
)
async def get_my_firm(current_firm: CurrentFirm, db: DbSession) -> Any:
    """
    Return the full profile of the currently authenticated CA Firm.
    """
    logger.info(f"Retrieving profile for CA Firm '{current_firm.id}'")
    try:
        return await firms_service.get_firm_by_id(db, current_firm.id)
    except firms_exceptions.FirmNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=exc.message) from exc


@router.get(
    "/{firm_id}",
    response_model=FirmResponse,
    summary="Get a firm profile by ID",
    responses={
        404: {"description": "Firm not found or deactivated"},
    },
)
async def get_firm_by_id(firm_id: UUID, current_firm: CurrentFirm, db: DbSession) -> Any:
    """
    Return the profile of any active CA Firm by its UUID.

    Currently accessible to any authenticated CA; admin-scoping will be added in Phase 5.
    """
    logger.info(f"Retrieving firm profile for ID '{firm_id}' requested by '{current_firm.id}'")
    try:
        return await firms_service.get_firm_by_id(db, firm_id)
    except firms_exceptions.FirmNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=exc.message) from exc


@router.patch(
    "/me",
    response_model=FirmResponse,
    summary="Partially update the authenticated firm's profile",
    responses={
        409: {"description": "Email, PAN, GSTIN, or registration number conflict"},
        422: {"description": "Validation error (invalid PAN / GSTIN / PIN format)"},
    },
)
async def update_my_firm(data: FirmUpdate, current_firm: CurrentFirm, db: DbSession) -> Any:
    """
    Partially update the current CA Firm's profile.
    Only supplied (non-null) fields are modified.
    """
    logger.info(f"Received PATCH request for CA Firm '{current_firm.id}'")
    try:
        return await firms_service.update_firm(db, current_firm.id, data)
    except firms_exceptions.FirmNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=exc.message) from exc
    except firms_exceptions.FirmEmailAlreadyExistsError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.message) from exc
    except firms_exceptions.FirmPANAlreadyExistsError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.message) from exc
    except firms_exceptions.FirmGSTINAlreadyExistsError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.message) from exc
    except firms_exceptions.FirmRegNoAlreadyExistsError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.message) from exc


@router.delete(
    "/me",
    summary="Soft-delete the authenticated firm's account",
    responses={
        404: {"description": "Firm not found or already deactivated"},
    },
)
async def deactivate_my_firm(current_firm: CurrentFirm, db: DbSession) -> Response:
    """
    Soft-delete the current CA Firm by setting `is_active = false`.

    The JWT remains valid until it expires — further calls will return `403`
    once the deactivation is visible to the `get_current_firm` dependency.
    Returns `204 No Content` on success.
    """
    logger.info(f"Received DELETE (soft) request for CA Firm '{current_firm.id}'")
    try:
        await firms_service.deactivate_firm(db, current_firm.id)
    except firms_exceptions.FirmNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=exc.message) from exc

    return Response(status_code=status.HTTP_204_NO_CONTENT)
