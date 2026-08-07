"""DTO for residential projects."""

from __future__ import annotations

from typing import Self

from pydantic import Field, model_validator

from eletrocopilot.application.dto.ambiente_dto import AmbienteDTO
from eletrocopilot.application.dto.base import DTOBase, PositiveDecimal
from eletrocopilot.application.dto.sistema_alimentacao_dto import (
    SistemaAlimentacaoDTO,
)


class ProjetoDTO(DTOBase):
    """Input contract used to create a residential project.

    ``tensao_padrao_v`` is optional and supplies the project nominal voltage
    for future deterministic calculations when a circuit or load does not
    declare one.
    """

    nome: str = Field(min_length=1, max_length=120)
    ambientes: list[AmbienteDTO] = Field(default_factory=list)
    tensao_padrao_v: PositiveDecimal | None = None
    sistema_alimentacao: SistemaAlimentacaoDTO | None = None
    descricao: str | None = Field(default=None, max_length=500)

    @model_validator(mode="after")
    def validate_default_voltage_in_supply(self) -> Self:
        """Validate the transitional voltage against the declared supply."""

        if self.tensao_padrao_v is None or self.sistema_alimentacao is None:
            return self

        available_voltages = tuple(
            voltage
            for voltage in (
                self.sistema_alimentacao.tensao_fase_neutro_v,
                self.sistema_alimentacao.tensao_fase_fase_v,
            )
            if voltage is not None
        )

        if self.tensao_padrao_v not in available_voltages:
            raise ValueError(
                "tensao padrao do projeto deve estar entre as tensoes "
                "disponiveis no sistema de alimentacao."
            )

        return self
