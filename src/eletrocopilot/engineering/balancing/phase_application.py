"""Atomic, review-controlled application of a phase suggestion."""

from __future__ import annotations

from dataclasses import dataclass

from eletrocopilot.domain.entities import LigacaoCircuito, SistemaAlimentacao
from eletrocopilot.engineering.balancing.phase_suggestion import PhaseBalanceSuggestion
from eletrocopilot.engineering.circuits import (
    AssociacaoLigacaoCircuito,
    CircuitDivisionResult,
    PlanoLigacoesCircuitos,
    criar_plano_ligacoes_circuitos,
    plano_ligacoes_esta_atualizado,
)
from eletrocopilot.engineering.exceptions import EngineeringCalculationError
from eletrocopilot.engineering.provenance.residential_connections import (
    create_residential_connection_plan_digest,
)


@dataclass(frozen=True, slots=True)
class PhaseSuggestionApplicationResult:
    """Result of one all-or-nothing suggestion application."""

    status: str
    plan: PlanoLigacoesCircuitos | None


def apply_phase_balance_suggestion(
    suggestion: PhaseBalanceSuggestion,
    *,
    plan: PlanoLigacoesCircuitos,
    division: CircuitDivisionResult,
    supply: SistemaAlimentacao,
) -> PhaseSuggestionApplicationResult:
    """Build a new plan atomically, preserving associations outside the proposal."""

    if suggestion.source_connection_plan_digest != create_residential_connection_plan_digest(plan):
        raise EngineeringCalculationError("sugestao de balanceamento desatualizada.")
    if not plano_ligacoes_esta_atualizado(plan, divisao=division, sistema=supply):
        raise EngineeringCalculationError("plano de ligacoes desatualizado.")
    if suggestion.status != "suggested":
        return PhaseSuggestionApplicationResult("no_change", plan)

    by_id = {item.identificacao_circuito: item.ligacao for item in plan.associacoes}
    replacements = {
        item.identificacao_circuito: LigacaoCircuito(
            fases_utilizadas=(item.fase_sugerida,),
            neutro_utilizado=True,
        )
        for item in suggestion.assignments
        if item.fase_atual != item.fase_sugerida
    }
    if not replacements:
        return PhaseSuggestionApplicationResult("no_change", plan)
    if not set(replacements).issubset(by_id):
        raise EngineeringCalculationError("sugestao referencia circuito ausente do plano.")

    associations = tuple(
        AssociacaoLigacaoCircuito(identifier, replacements.get(identifier, connection))
        for identifier, connection in by_id.items()
    )
    updated = criar_plano_ligacoes_circuitos(
        divisao=division, sistema=supply, associacoes=associations
    )
    if create_residential_connection_plan_digest(updated) == create_residential_connection_plan_digest(plan):
        return PhaseSuggestionApplicationResult("no_change", plan)
    return PhaseSuggestionApplicationResult("applied", updated)
