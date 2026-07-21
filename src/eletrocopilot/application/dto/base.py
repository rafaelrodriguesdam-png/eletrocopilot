"""Base DTO definitions."""

from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, BeforeValidator, ConfigDict, Field

from eletrocopilot.domain.numeric_safety import coerce_safe_decimal

PositiveDecimal = Annotated[
    Decimal,
    BeforeValidator(coerce_safe_decimal),
    Field(gt=Decimal("0")),
]


class DTOBase(BaseModel):
    """Base class for application DTOs.

    DTOs are boundary contracts. They may depend on Pydantic because they live
    outside the domain core.
    """

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
        validate_assignment=True,
    )
