from loguru import logger
from sqlalchemy.exc import IntegrityError

from app.clients.clients_exceptions import (
    ClientEmailAlreadyExistsError,
    ClientGSTINAlreadyExistsError,
)


def handle_client_integrity_error(exc: IntegrityError) -> None:
    """
    Map SQLAlchemy IntegrityError strings out to specific domain exceptions.
    """
    error_msg = str(exc.orig)

    if (
        "ix_clients_email" in error_msg
        or "uq_clients_email" in error_msg
        or "clients_email_key" in error_msg
    ):
        raise ClientEmailAlreadyExistsError()
    if (
        "ix_clients_gstin" in error_msg
        or "uq_clients_gstin" in error_msg
        or "clients_gstin_key" in error_msg
    ):
        raise ClientGSTINAlreadyExistsError()

    logger.error(f"Unhandled client IntegrityError: {error_msg}")
    raise exc
