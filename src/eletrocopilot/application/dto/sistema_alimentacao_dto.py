"""Application DTO for a residential supply system."""

from __future__ import annotations

from typing import Self

from pydantic import Field, field_validator, model_validator

from eletrocopilot.application.dto.base import DTOBase, PositiveDecimal
from eletrocopilot.domain.enums import FaseAlimentacao, OrigemDadosAlimentacao


class SistemaAlimentacaoDTO(DTOBase):
    """Validated application input for structural supply-system data."""

    fases_disponiveis: tuple[FaseAlimentacao, ...] = Field(
        min_length=1,
        max_length=3,
    )
    neutro_disponivel: bool
    tensao_fase_neutro_v: PositiveDecimal | None = None
    tensao_fase_fase_v: PositiveDecimal | None = None
    origem_dados: OrigemDadosAlimentacao

    @field_validator("fases_disponiveis", mode="after")
    @classmethod
    def normalize_available_phases(
        cls,
        value: tuple[FaseAlimentacao, ...],
    ) -> tuple[FaseAlimentacao, ...]:
        """Reject duplicates and return the canonical phase order."""

        if len(set(value)) != len(value):
            raise ValueError("fases_disponiveis nao pode conter fases duplicadas.")
        return tuple(sorted(value, key=lambda phase: phase.value))

    @model_validator(mode="after")
    def validate_voltage_coherence(self) -> Self:
        """Protect neutral and phase-voltage structural coherence."""

        phase_count = len(self.fases_disponiveis)

        if self.neutro_disponivel:
            if self.tensao_fase_neutro_v is None:
                raise ValueError(
                    "tensao fase-neutro deve ser informada quando o neutro "
                    "estiver disponivel."
                )
        elif self.tensao_fase_neutro_v is not None:
            raise ValueError(
                "tensao fase-neutro nao pode ser informada sem neutro disponivel."
            )

        if phase_count == 1:
            if not self.neutro_disponivel:
                raise ValueError(
                    "alimentacao com uma fase precisa disponibilizar neutro."
                )
            if self.tensao_fase_fase_v is not None:
                raise ValueError(
                    "tensao fase-fase exige ao menos duas fases disponiveis."
                )
        elif self.tensao_fase_fase_v is None:
            raise ValueError(
                "tensao fase-fase deve ser informada quando houver duas ou "
                "tres fases disponiveis."
            )

        return self


__all__ = ["SistemaAlimentacaoDTO"]
