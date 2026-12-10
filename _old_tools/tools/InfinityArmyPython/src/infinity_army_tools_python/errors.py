class InfinityArmyToolsError(Exception):
    """Base class for project-specific exceptions."""


class ApiError(InfinityArmyToolsError):
    """Base class for API failures."""


class ApiResponseError(ApiError):
    def __init__(self, message: str, *, url: str, status_code: int | None = None) -> None:
        super().__init__(message)
        self.url = url
        self.status_code = status_code


class ValidationError(InfinityArmyToolsError):
    """Raised when a payload or file does not match required shape."""


class DiscoveryError(InfinityArmyToolsError):
    """Raised when target discovery cannot proceed."""


class AtomicWriteError(InfinityArmyToolsError):
    """Raised when an atomic write fails."""


class NormalizationError(InfinityArmyToolsError):
    """Raised when raw JSON cannot be normalized."""

