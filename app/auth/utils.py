"""
Utility functions for the auth domain.
"""

from sqlalchemy.exc import IntegrityError

from app.auth.auth_exceptions import (
    DuplicateFieldError,
    EmailAlreadyExistsError,
    GSTINAlreadyExistsError,
    PANAlreadyExistsError,
    RegistrationNumberAlreadyExistsError,
)


def handle_integrity_error(exc: IntegrityError) -> None:
    """
    Parse an IntegrityError to raise a descriptive domain exception.
    Maps DB constraint names to user-friendly field names.
    """
    detail = str(exc.orig).lower()

    constraint_map = {
        "ca_firms_email_key": ("email", EmailAlreadyExistsError),
        "ca_firms_pan_key": ("pan", PANAlreadyExistsError),
        "ca_firms_gstin_key": ("gstin", GSTINAlreadyExistsError),
        "ca_firms_firm_registration_number_key": (
            "firm_registration_number",
            RegistrationNumberAlreadyExistsError,
        ),
    }

    for constraint, (field, specific_exc) in constraint_map.items():
        if constraint in detail:
            if specific_exc is not None:
                raise specific_exc()
            raise DuplicateFieldError(field)

    # Fallback: re-raise if we can't identify the constraint
    raise DuplicateFieldError("unknown field")
