"""Structural connection of a circuit to the declared supply system."""

from __future__ import annotations

from dataclasses import dataclass

from eletrocopilot.domain.entities.sistema_alimentacao import (
    SistemaAlimentacao,
)
from eletrocopilot.domain.enums import FaseAlimentacao
from eletrocopilot.domain.exceptions import DomainValidationError


@dataclass(frozen=True, slots=True)
class LigacaoCircuito:
    """Declared electrical connection without calculation or phase balancing.

    The object records only which supply phases and whether the neutral are
    explicitly used by a circuit. It does not select phases automatically,
    resolve circuit voltage, calculate current, determine protection poles,
    or balance loads between phases.
    """

    fases_utilizadas: tuple[FaseAlimentacao, ...]
    neutro_utilizado: bool

    def __post_init__(self) -> None:
        if not isinstance(self.fases_utilizadas, tuple):
            raise DomainValidationError("fases_utilizadas deve ser uma tupla.")

        if not 1 <= len(self.fases_utilizadas) <= 3:
            raise DomainValidationError(
                "ligacao de circuito deve possuir entre uma e tres fases."
            )

        if any(not isinstance(fase, FaseAlimentacao) for fase in self.fases_utilizadas):
            raise DomainValidationError(
                "fases_utilizadas deve conter somente FaseAlimentacao."
            )

        if len(set(self.fases_utilizadas)) != len(self.fases_utilizadas):
            raise DomainValidationError(
                "fases_utilizadas nao pode conter fases duplicadas."
            )

        canonical_phases = tuple(
            sorted(
                self.fases_utilizadas,
                key=lambda phase: phase.value,
            )
        )
        object.__setattr__(
            self,
            "fases_utilizadas",
            canonical_phases,
        )

        if not isinstance(self.neutro_utilizado, bool):
            raise DomainValidationError("neutro_utilizado deve ser booleano.")

        if len(self.fases_utilizadas) == 1 and not self.neutro_utilizado:
            raise DomainValidationError(
                "ligacao com uma fase precisa utilizar neutro " "neste modelo."
            )

    def validar_no_sistema(
        self,
        sistema: SistemaAlimentacao,
    ) -> None:
        """Validate this declared connection against a supply system."""

        if not isinstance(sistema, SistemaAlimentacao):
            raise DomainValidationError(
                "sistema deve ser uma instancia de SistemaAlimentacao."
            )

        unavailable_phases = tuple(
            fase
            for fase in self.fases_utilizadas
            if fase not in sistema.fases_disponiveis
        )

        if unavailable_phases:
            labels = ", ".join(fase.value for fase in unavailable_phases)
            raise DomainValidationError(
                "ligacao usa fases indisponiveis no sistema: " f"{labels}."
            )

        if self.neutro_utilizado and not sistema.neutro_disponivel:
            raise DomainValidationError(
                "ligacao utiliza neutro, mas o sistema de "
                "alimentacao nao disponibiliza neutro."
            )


__all__ = ["LigacaoCircuito"]
