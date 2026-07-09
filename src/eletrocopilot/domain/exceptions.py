"""Domain-specific exceptions."""


class DomainValidationError(ValueError):
    """Raised when a domain entity receives invalid structural data."""
