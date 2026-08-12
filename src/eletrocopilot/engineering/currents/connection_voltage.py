"""Resolve nominal circuit voltage from an explicit structural connection."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

from eletrocopilot.domain.entities import LigacaoCircuito, SistemaAlimentacao
from eletrocopilot.domain.exceptions import DomainValidationError
from eletrocopilot.domain.value_objects import TensaoV
from eletrocopilot.engineering.exceptions import EngineeringCalculationError


class CircuitConnectionVoltageKind(StrEnum):
    """Nominal voltage relation selected by an explicit circuit connection."""

    FASE_NEUTRO = "fase_neutro"
    FASE_FASE = "fase_fase"


@dataclass(frozen=True, slots=True)
class CircuitConnectionVoltageResolution:
    """Voltage deterministically resolved from one connection and supply system."""

    ligacao: LigacaoCircuito
    tensao: TensaoV
    tipo_tensao: CircuitConnectionVoltageKind


def resolver_tensao_ligacao_circuito(
    *,
    ligacao: LigacaoCircuito,
    sistema: SistemaAlimentacao,
) -> CircuitConnectionVoltageResolution:
    """Resolve nominal voltage implied by an explicit circuit connection.

    One phase plus neutral resolves to the declared phase-neutral voltage.
    Connections with two or three phases and no neutral resolve to the
    declared phase-phase voltage.

    Multi-phase connections that also use neutral are rejected because the
    current model does not identify one unique load voltage for that
    topology.
    """

    if not isinstance(ligacao, LigacaoCircuito):
        raise EngineeringCalculationError("ligacao deve ser LigacaoCircuito.")

    if not isinstance(sistema, SistemaAlimentacao):
        raise EngineeringCalculationError("sistema deve ser SistemaAlimentacao.")

    try:
        ligacao.validar_no_sistema(sistema)
    except DomainValidationError as exc:
        raise EngineeringCalculationError(
            f"ligacao incompativel com o sistema de alimentacao: {exc}"
        ) from exc

    quantidade_fases = len(ligacao.fases_utilizadas)

    if ligacao.neutro_utilizado:
        if quantidade_fases != 1:
            raise EngineeringCalculationError(
                "ligacao multifase com neutro nao possui uma tensao "
                "nominal unica no modelo atual."
            )

        tensao = sistema.tensao_fase_neutro_v
        if tensao is None:
            raise EngineeringCalculationError(
                "sistema nao possui tensao fase-neutro disponivel " "para a ligacao."
            )

        return CircuitConnectionVoltageResolution(
            ligacao=ligacao,
            tensao=tensao,
            tipo_tensao=CircuitConnectionVoltageKind.FASE_NEUTRO,
        )

    if quantidade_fases < 2:
        raise EngineeringCalculationError(
            "ligacao sem neutro precisa utilizar ao menos duas fases."
        )

    tensao = sistema.tensao_fase_fase_v
    if tensao is None:
        raise EngineeringCalculationError(
            "sistema nao possui tensao fase-fase disponivel " "para a ligacao."
        )

    return CircuitConnectionVoltageResolution(
        ligacao=ligacao,
        tensao=tensao,
        tipo_tensao=CircuitConnectionVoltageKind.FASE_FASE,
    )


__all__ = [
    "CircuitConnectionVoltageKind",
    "CircuitConnectionVoltageResolution",
    "resolver_tensao_ligacao_circuito",
]
