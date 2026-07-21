"""DTO for declared loads."""

from __future__ import annotations

from typing import Annotated

from pydantic import AfterValidator, BeforeValidator, Field

from eletrocopilot.application.dto.base import DTOBase, PositiveDecimal
from eletrocopilot.domain.enums import TipoCarga
from eletrocopilot.domain.numeric_safety import validate_load_quantity


def _reject_boolean_quantity(value: object) -> object:
    if isinstance(value, bool):
        raise ValueError("Quantidade deve ser um numero inteiro, nao booleano.")
    return value


LoadQuantity = Annotated[
    int,
    BeforeValidator(_reject_boolean_quantity),
    AfterValidator(validate_load_quantity),
]


class CargaDTO(DTOBase):
    """Input contract for a load declared by the user or future AI adapter.

    ``potencia_va`` represents unit apparent power in VA. ``quantidade`` is the
    number of equal units. The MVP does not infer VA from W automatically.
    """

    nome: str = Field(min_length=1, max_length=120)
    tipo: TipoCarga
    potencia_va: PositiveDecimal = Field(
        description="Potencia aparente unitaria da carga em VA."
    )
    quantidade: LoadQuantity = Field(
        default=1,
        ge=1,
        description="Numero de unidades iguais associadas a esta carga.",
    )
    tensao_v: PositiveDecimal | None = None
    descricao: str | None = Field(default=None, max_length=500)
