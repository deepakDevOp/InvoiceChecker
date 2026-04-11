"""
IntegrityError mapper for the Firms module.

Maps PostgreSQL unique-constraint violation strings back to domain exceptions.
"""

from loguru import logger
from sqlalchemy.exc import IntegrityError

from app.firms.firms_exceptions import (
    FirmEmailAlreadyExistsError,
    FirmGSTINAlreadyExistsError,
    FirmPANAlreadyExistsError,
    FirmRegNoAlreadyExistsError,
)


def handle_firm_integrity_error(exc: IntegrityError) -> None:
    """
    Inspect the PostgreSQL constraint name inside the IntegrityError and raise
    the appropriate domain exception.  Falls back to re-raising the raw error
    if the constraint name is unrecognised.
    """
    error_msg = str(exc.orig)

    if "ca_firms_email_key" in error_msg or "idx_ca_firms_email" in error_msg:
        raise FirmEmailAlreadyExistsError()
    if "ca_firms_pan_key" in error_msg:
        raise FirmPANAlreadyExistsError()
    if "ca_firms_gstin_key" in error_msg:
        raise FirmGSTINAlreadyExistsError()
    if "ca_firms_firm_registration_number_key" in error_msg:
        raise FirmRegNoAlreadyExistsError()

    logger.error(f"Unhandled firm IntegrityError: {error_msg}")
    raise exc
