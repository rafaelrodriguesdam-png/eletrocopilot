"""Engineering engine exceptions."""


class EngineeringCalculationError(ValueError):
    """Raised when deterministic engineering calculations cannot proceed."""


class OutletPointReviewRequiredError(EngineeringCalculationError):
    """A physical outlet input needs user correction before calculation."""
