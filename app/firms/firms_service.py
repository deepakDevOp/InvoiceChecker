"""
Business logic for the Firms module.

Handles reading and mutating CA Firm records.
No HTTP concepts (HTTPException, Request, Response) leak into this layer.
"""

from uuid import UUID

from loguru import logger
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.auth_models import CaFirm
from app.firms.firms_exceptions import FirmNotFoundError
from app.firms.firms_schemas import FirmUpdate
from app.firms.utils import handle_firm_integrity_error


async def get_firm_by_id(db: AsyncSession, firm_id: UUID) -> CaFirm:
    """
    Fetch a CA Firm by its primary key.

    Raises FirmNotFoundError if the firm does not exist or is deactivated.
    """
    logger.debug(f"Fetching CA Firm by ID: {firm_id}")

    result = await db.execute(select(CaFirm).where(CaFirm.id == firm_id).where(CaFirm.is_active))
    firm = result.scalar_one_or_none()

    if not firm:
        raise FirmNotFoundError()

    return firm


async def update_firm(db: AsyncSession, firm_id: UUID, data: FirmUpdate) -> CaFirm:
    """
    Partially update a CA Firm (PATCH semantics).

    Only fields explicitly provided (non-None) in the payload are applied.
    Raises FirmNotFoundError if the firm does not exist or is deactivated.
    Raises FirmEmail/PAN/GSTIN/RegNoAlreadyExistsError on unique constraint violations.
    """
    logger.debug(f"Firm '{firm_id}' attempting self-update")

    updates = data.model_dump(exclude_none=True)

    if not updates:
        logger.debug(f"No-op update for firm '{firm_id}' — no fields provided")
        return await get_firm_by_id(db, firm_id)

    async with db.begin():
        result = await db.execute(
            select(CaFirm).where(CaFirm.id == firm_id).where(CaFirm.is_active)
        )
        firm = result.scalar_one_or_none()

        if not firm:
            raise FirmNotFoundError()

        for field, value in updates.items():
            setattr(firm, field, value)

        try:
            await db.flush()
        except IntegrityError as exc:
            logger.warning(
                f"Update failed for firm '{firm_id}' due to DB constraint: {str(exc.orig)}"
            )
            handle_firm_integrity_error(exc)

    logger.info(f"Successfully updated CA Firm '{firm_id}'")
    return firm


async def deactivate_firm(db: AsyncSession, firm_id: UUID) -> None:
    """
    Soft-delete a CA Firm by setting is_active = False.

    Raises FirmNotFoundError if the firm does not exist or is already deactivated.
    """
    logger.debug(f"Attempting to deactivate CA Firm '{firm_id}'")

    async with db.begin():
        result = await db.execute(
            select(CaFirm).where(CaFirm.id == firm_id).where(CaFirm.is_active)
        )
        firm = result.scalar_one_or_none()

        if not firm:
            raise FirmNotFoundError()

        firm.is_active = False
        await db.flush()

    logger.info(f"Successfully deactivated CA Firm '{firm_id}'")
