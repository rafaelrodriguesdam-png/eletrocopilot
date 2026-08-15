"""Orchestration: calculate circuit currents from an explicit connection plan.

This module integrates the connection-level current calculation implemented
in the Fase 24C-2 into the deterministic `PlanoLigacoesCircuitos`.
"""

from __future__ import annotations

from dataclasses import dataclass

from eletrocopilot.domain.entities import SistemaAlimentacao
from eletrocopilot.engineering.circuits.connections import (
    PlanoLigacoesCircuitos,
    plano_ligacoes_esta_atualizado,
)
from eletrocopilot.engineering.circuits.residential import (
    CircuitDivisionResult,
)
from eletrocopilot.engineering.currents.connection_current import (
    calcular_corrente_circuito_por_ligacao,
)
from eletrocopilot.engineering.currents.residential import (
    CircuitCurrentResult,
)
from eletrocopilot.engineering.exceptions import EngineeringCalculationError
from eletrocopilot.engineering.memorial import CalculationLedger


@dataclass(frozen=True, slots=True)
class CircuitConnectionPlanCurrentResult:
    """Aggregate result for currents computed from a connections plan."""

    circuitos: tuple[CircuitCurrentResult, ...]
    circuitos_pendentes: tuple[str, ...]
    ledger: CalculationLedger


def calcular_correntes_plano_ligacoes_circuitos(
    divisao: CircuitDivisionResult,
    *,
    plano: PlanoLigacoesCircuitos,
    sistema: SistemaAlimentacao,
) -> CircuitConnectionPlanCurrentResult:
    """Calculate currents for circuits that have an explicit association.

    The function verifies the plan freshness before performing any
    calculation. Only associations present in `plano.associacoes` are
    calculated using `calcular_corrente_circuito_por_ligacao`. Circuits
    without association are reported in `circuitos_pendentes`.
    """

    # validate inputs
    if not isinstance(divisao, CircuitDivisionResult):
        raise EngineeringCalculationError("divisao deve ser CircuitDivisionResult.")

    if not isinstance(plano, PlanoLigacoesCircuitos):
        raise EngineeringCalculationError("plano deve ser PlanoLigacoesCircuitos.")

    if not isinstance(sistema, SistemaAlimentacao):
        raise EngineeringCalculationError("sistema deve ser SistemaAlimentacao.")

    # plan freshness check
    if not plano_ligacoes_esta_atualizado(
        plano,
        divisao=divisao,
        sistema=sistema,
    ):
        raise EngineeringCalculationError("plano de ligacoes desatualizado.")

    # map associations for quick lookup
    assoc_map = {a.identificacao_circuito: a.ligacao for a in plano.associacoes}

    results: list[CircuitCurrentResult] = []
    pendentes: list[str] = []
    ledger = CalculationLedger(
        contexto=(f"Correntes por plano de ligacoes - {divisao.projeto.nome}")
    )

    for circuito in divisao.circuitos:
        if circuito.identificacao in assoc_map:
            lig = assoc_map[circuito.identificacao]
            # delegate actual calculation to connection-level calculator
            result = calcular_corrente_circuito_por_ligacao(
                circuito,
                ligacao=lig,
                sistema=sistema,
            )

            # reuse ledger steps from the circuit result
            for step in result.ledger.passos:
                ledger = ledger.with_step(step)

            results.append(result)
        else:
            pendentes.append(circuito.identificacao)

    return CircuitConnectionPlanCurrentResult(
        circuitos=tuple(results),
        circuitos_pendentes=tuple(pendentes),
        ledger=ledger,
    )


__all__ = [
    "CircuitConnectionPlanCurrentResult",
    "calcular_correntes_plano_ligacoes_circuitos",
]
