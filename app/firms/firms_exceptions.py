"""
Domain exceptions for the Firms module.
Raised by the service layer; mapped to HTTP codes in the router.
"""

from app.auth.auth_exceptions import DuplicateFieldError


class FirmNotFoundError(Exception):
    """Raised when the requested firm does not exist or is deactivated."""

    def __init__(self, message: str = "Firm not found."):
        self.message = message
        super().__init__(self.message)


class FirmEmailAlreadyExistsError(DuplicateFieldError):
    """Raised when the updated email collides with another firm's email."""

    def __init__(self, message: str = "A firm with this email already exists."):
        super().__init__(message=message, field="email")


class FirmPANAlreadyExistsError(DuplicateFieldError):
    """Raised when the updated PAN collides with another firm's PAN."""

    def __init__(self, message: str = "A firm with this PAN already exists."):
        super().__init__(message=message, field="PAN")


class FirmGSTINAlreadyExistsError(DuplicateFieldError):
    """Raised when the updated GSTIN collides with another firm's GSTIN."""

    def __init__(self, message: str = "A firm with this GSTIN already exists."):
        super().__init__(message=message, field="GSTIN")


class FirmRegNoAlreadyExistsError(DuplicateFieldError):
    """Raised when the updated registration number collides with another firm's."""

    def __init__(
        self,
        message: str = "A firm with this registration number already exists.",
    ):
        super().__init__(message=message, field="firm registration number")
