"""Presentation helpers for explicit circuit connection choices."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from enum import StrEnum
from itertools import combinations

from eletrocopilot.domain.entities import LigacaoCircuito, SistemaAlimentacao
from eletrocopilot.domain.enums import FaseAlimentacao
from eletrocopilot.engineering.circuits import (
    AssociacaoLigacaoCircuito,
    CircuitDivisionResult,
    PlanoLigacoesCircuitos,
    criar_plano_ligacoes_circuitos,
    plano_ligacoes_esta_atualizado,
)

_PHASE_LABELS = {
    FaseAlimentacao.FASE_1: "F1",
    FaseAlimentacao.FASE_2: "F2",
    FaseAlimentacao.FASE_3: "F3",
}


class StreamlitCircuitConnectionValidationError(ValueError):
    """Raised when a presentation connection selection is malformed."""


class StreamlitCircuitConnectionPlanState(StrEnum):
    """Presentation state of the explicit circuit connection plan."""

    NAO_DEFINIDO = "Não definido"
    ATUALIZADO = "Atualizado"
    DESATUALIZADO = "Desatualizado"


@dataclass(frozen=True, slots=True)
class StreamlitCircuitConnectionSelection:
    """One explicit manual circuit connection selection from the interface."""

    identificacao_circuito: str
    ligacao: LigacaoCircuito | None

    def __post_init__(self) -> None:
        if (
            not isinstance(self.identificacao_circuito, str)
            or not self.identificacao_circuito.strip()
        ):
            raise StreamlitCircuitConnectionValidationError(
                "identificacao_circuito deve ser texto nao vazio."
            )

        if self.ligacao is not None and not isinstance(
            self.ligacao,
            LigacaoCircuito,
        ):
            raise StreamlitCircuitConnectionValidationError(
                "ligacao deve ser LigacaoCircuito ou None."
            )


def build_streamlit_circuit_connection_options(
    sistema: SistemaAlimentacao,
) -> tuple[LigacaoCircuito, ...]:
    """Return all structurally valid manual choices for the declared supply.

    The function only enumerates choices. It never selects or recommends one.
    """

    if not isinstance(sistema, SistemaAlimentacao):
        raise StreamlitCircuitConnectionValidationError(
            "sistema deve ser SistemaAlimentacao."
        )

    options: list[LigacaoCircuito] = []

    for phase_count in range(1, len(sistema.fases_disponiveis) + 1):
        for phases in combinations(
            sistema.fases_disponiveis,
            phase_count,
        ):
            neutral_values: tuple[bool, ...]

            if phase_count == 1:
                if not sistema.neutro_disponivel:
                    continue
                neutral_values = (True,)
            elif sistema.neutro_disponivel:
                neutral_values = (False, True)
            else:
                neutral_values = (False,)

            for neutral_used in neutral_values:
                connection = LigacaoCircuito(
                    fases_utilizadas=phases,
                    neutro_utilizado=neutral_used,
                )
                connection.validar_no_sistema(sistema)
                options.append(connection)

    return tuple(options)


def determine_streamlit_circuit_connection_plan_state(
    *,
    plano: PlanoLigacoesCircuitos | None,
    divisao: CircuitDivisionResult,
    sistema: SistemaAlimentacao | None,
) -> StreamlitCircuitConnectionPlanState:
    """Classify plan freshness without duplicating engineering rules."""

    if not isinstance(divisao, CircuitDivisionResult):
        raise StreamlitCircuitConnectionValidationError(
            "divisao deve ser CircuitDivisionResult."
        )

    if plano is not None and not isinstance(
        plano,
        PlanoLigacoesCircuitos,
    ):
        raise StreamlitCircuitConnectionValidationError(
            "plano deve ser PlanoLigacoesCircuitos ou None."
        )

    if sistema is not None and not isinstance(
        sistema,
        SistemaAlimentacao,
    ):
        raise StreamlitCircuitConnectionValidationError(
            "sistema deve ser SistemaAlimentacao ou None."
        )

    if plano is None:
        return StreamlitCircuitConnectionPlanState.NAO_DEFINIDO

    if sistema is None:
        return StreamlitCircuitConnectionPlanState.DESATUALIZADO

    if plano_ligacoes_esta_atualizado(
        plano,
        divisao=divisao,
        sistema=sistema,
    ):
        return StreamlitCircuitConnectionPlanState.ATUALIZADO

    return StreamlitCircuitConnectionPlanState.DESATUALIZADO


def format_streamlit_circuit_connection(
    ligacao: LigacaoCircuito,
) -> str:
    """Return a compact human-readable connection label."""

    if not isinstance(ligacao, LigacaoCircuito):
        raise StreamlitCircuitConnectionValidationError(
            "ligacao deve ser LigacaoCircuito."
        )

    parts = [_PHASE_LABELS[phase] for phase in ligacao.fases_utilizadas]
    if ligacao.neutro_utilizado:
        parts.append("N")
    return " + ".join(parts)


def build_streamlit_circuit_connection_plan(
    *,
    divisao: CircuitDivisionResult,
    sistema: SistemaAlimentacao,
    selecoes: Sequence[StreamlitCircuitConnectionSelection],
) -> PlanoLigacoesCircuitos | None:
    """Build the explicit partial plan selected manually in the interface."""

    if not isinstance(divisao, CircuitDivisionResult):
        raise StreamlitCircuitConnectionValidationError(
            "divisao deve ser CircuitDivisionResult."
        )
    if not isinstance(sistema, SistemaAlimentacao):
        raise StreamlitCircuitConnectionValidationError(
            "sistema deve ser SistemaAlimentacao."
        )

    selection_tuple = tuple(selecoes)

    if any(
        not isinstance(item, StreamlitCircuitConnectionSelection)
        for item in selection_tuple
    ):
        raise StreamlitCircuitConnectionValidationError(
            "selecoes deve conter somente StreamlitCircuitConnectionSelection."
        )

    identifiers = tuple(item.identificacao_circuito for item in selection_tuple)
    if len(set(identifiers)) != len(identifiers):
        raise StreamlitCircuitConnectionValidationError(
            "um circuito nao pode possuir duas selecoes na interface."
        )

    valid_identifiers = {circuit.identificacao for circuit in divisao.circuitos}
    unknown_identifiers = tuple(
        identifier for identifier in identifiers if identifier not in valid_identifiers
    )
    if unknown_identifiers:
        raise StreamlitCircuitConnectionValidationError(
            "selecao referencia circuito inexistente na divisao: "
            + ", ".join(unknown_identifiers)
            + "."
        )

    associations = tuple(
        AssociacaoLigacaoCircuito(
            identificacao_circuito=item.identificacao_circuito,
            ligacao=item.ligacao,
        )
        for item in selection_tuple
        if item.ligacao is not None
    )

    if not associations:
        return None

    return criar_plano_ligacoes_circuitos(
        divisao=divisao,
        sistema=sistema,
        associacoes=associations,
    )


__all__ = [
    "StreamlitCircuitConnectionPlanState",
    "StreamlitCircuitConnectionSelection",
    "StreamlitCircuitConnectionValidationError",
    "build_streamlit_circuit_connection_options",
    "build_streamlit_circuit_connection_plan",
    "determine_streamlit_circuit_connection_plan_state",
    "format_streamlit_circuit_connection",
]
