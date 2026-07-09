"""DTO for residential environments."""

from __future__ import annotations

from pydantic import Field

from eletrocopilot.application.dto.base import DTOBase, PositiveDecimal
from eletrocopilot.application.dto.carga_dto import CargaDTO
from eletrocopilot.domain.enums import TipoAmbiente


class AmbienteDTO(DTOBase):
    """Input contract for a project environment."""

    nome: str = Field(min_length=1, max_length=120)
    area_m2: PositiveDecimal
    tipo: TipoAmbiente = TipoAmbiente.OUTRO
    perimetro_m: PositiveDecimal | None = None
    cargas: list[CargaDTO] = Field(default_factory=list)
    descricao: str | None = Field(default=None, max_length=500)
