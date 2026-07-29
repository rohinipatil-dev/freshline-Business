"""Domain exceptions for the Freshline backend."""


class FreshlineError(Exception):
    """Base class for all Freshline errors."""


class TranscriptionError(FreshlineError):
    """Raised when a voice note cannot be transcribed."""


class CatalogMatchError(FreshlineError):
    """Raised when no catalog SKU matches the chef's request."""


class MOQViolationError(FreshlineError):
    """Raised when a requested quantity is below the SKU's MOQ."""


class AddressValidationError(FreshlineError):
    """Raised when a delivery address fails validation."""


class DashboardSyncError(FreshlineError):
    """Raised when pushing data to the dashboard fails."""
