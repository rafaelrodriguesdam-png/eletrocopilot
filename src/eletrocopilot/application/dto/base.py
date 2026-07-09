"""Base DTO definitions."""

from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

PositiveDecimal = Annotated[Decimal, Field(gt=Decimal("0"))]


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
