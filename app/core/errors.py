class AppError(Exception):
    def __init__(self, message: str, *, details: dict | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.details = details or {}


class ValidationError(AppError):
    error_code = "validation_error"


class NotFoundError(AppError):
    error_code = "not_found"


class ConflictError(AppError):
    error_code = "conflict"
