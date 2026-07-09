"""DTO for declared loads."""

from __future__ import annotations

from pydantic import Field

from eletrocopilot.application.dto.base import DTOBase, PositiveDecimal
from eletrocopilot.domain.enums import TipoCarga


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
    quantidade: int = Field(
        default=1,
        ge=1,
        description="Numero de unidades iguais associadas a esta carga.",
    )
    tensao_v: PositiveDecimal | None = None
    descricao: str | None = Field(default=None, max_length=500)
