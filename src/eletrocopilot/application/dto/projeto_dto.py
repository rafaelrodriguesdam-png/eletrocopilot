"""DTO for residential projects."""

from __future__ import annotations

from pydantic import Field

from eletrocopilot.application.dto.ambiente_dto import AmbienteDTO
from eletrocopilot.application.dto.base import DTOBase, PositiveDecimal


class ProjetoDTO(DTOBase):
    """Input contract used to create a residential project.

    ``tensao_padrao_v`` is optional and supplies the project nominal voltage for
    future deterministic calculations when a circuit/load does not declare one.
    """

    nome: str = Field(min_length=1, max_length=120)
    ambientes: list[AmbienteDTO] = Field(default_factory=list)
    tensao_padrao_v: PositiveDecimal | None = None
    descricao: str | None = Field(default=None, max_length=500)
