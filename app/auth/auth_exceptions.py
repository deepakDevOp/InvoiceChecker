"""
Custom exceptions for the auth domain.
These are raised by the service layer and handled by the router layer.
"""


class EmailAlreadyExistsError(Exception):
    """Raised when a registration email is already in use."""

    def __init__(self, message: str = "A firm with this email already exists."):
        self.message = message
        super().__init__(self.message)


class DuplicateFieldError(Exception):
    """Raised when a unique field (PAN, GSTIN, Reg No.) already exists."""

    def __init__(self, field: str, message: str | None = None):
        self.field = field
        self.message = message or f"A firm with this {self.field} already exists."
        super().__init__(self.message)


class PANAlreadyExistsError(DuplicateFieldError):
    def __init__(self, message: str = "A firm with this PAN already exists."):
        super().__init__(field="PAN", message=message)


class GSTINAlreadyExistsError(DuplicateFieldError):
    def __init__(self, message: str = "A firm with this GSTIN already exists."):
        super().__init__(field="GSTIN", message=message)


class RegistrationNumberAlreadyExistsError(DuplicateFieldError):
    def __init__(self, message: str = "A firm with this registration number already exists."):
        super().__init__(field="firm registration number", message=message)


class InvalidCredentialsError(Exception):
    """Raised when login credentials are invalid."""

    def __init__(self, message: str = "Invalid email or password."):
        self.message = message
        super().__init__(self.message)


class InvalidTokenError(Exception):
    """Raised when a JWT token is invalid, expired, or of the wrong type."""

    def __init__(self, message: str = "Invalid or expired refresh token."):
        self.message = message
        super().__init__(self.message)


class AccountDeactivatedError(Exception):
    """Raised when a deactivated account attempts login."""

    def __init__(self, message: str = "Account is deactivated. Contact support."):
        self.message = message
        super().__init__(self.message)
