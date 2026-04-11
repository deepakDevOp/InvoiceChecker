from app.auth.auth_exceptions import DuplicateFieldError


class ClientEmailAlreadyExistsError(DuplicateFieldError):
    """Raised when a client email already exists globally in the database."""

    def __init__(self, message: str = "Client with this email already exists."):
        super().__init__(message=message, field="email")


class ClientGSTINAlreadyExistsError(DuplicateFieldError):
    """Raised when a client GSTIN already exists in the database."""

    def __init__(self, message: str = "Client with this GSTIN already exists."):
        super().__init__(message=message, field="gstin")


class ClientNotFoundError(Exception):
    """Raised when a requested client does not exist or does not belong to the active firm."""

    def __init__(self, message: str = "Client not found."):
        self.message = message
        super().__init__(self.message)
