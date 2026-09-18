"""Atomic, review-controlled application of a phase suggestion."""

from __future__ import annotations

from dataclasses import dataclass

from eletrocopilot.domain.entities import LigacaoCircuito, SistemaAlimentacao
from eletrocopilot.engineering.balancing.phase_suggestion import (
    PhaseBalanceSuggestion,
    SuggestedPhaseAssignment,
)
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
    plan: PlanoLigacoesCircuitos


def apply_phase_balance_suggestion(
    suggestion: PhaseBalanceSuggestion,
    *,
    plan: PlanoLigacoesCircuitos,
    division: CircuitDivisionResult,
    supply: SistemaAlimentacao,
    current_state_digest: str,
) -> PhaseSuggestionApplicationResult:
    """Build a new plan atomically, preserving associations outside the proposal.

    The suggestion is accepted only when both identities captured at generation
    time still match the current state. This function does not mutate the
    supplied plan and does not persist anything.
    """

    if suggestion.source_state_digest != current_state_digest:
        raise EngineeringCalculationError("sugestao de balanceamento desatualizada.")
    if suggestion.source_connection_plan_digest != (
        create_residential_connection_plan_digest(plan)
    ):
        raise EngineeringCalculationError("sugestao de balanceamento desatualizada.")
    if not plano_ligacoes_esta_atualizado(plan, divisao=division, sistema=supply):
        raise EngineeringCalculationError("plano de ligacoes desatualizado.")
    if suggestion.status != "suggested":
        return PhaseSuggestionApplicationResult("no_change", plan)

    by_id = {item.identificacao_circuito: item.ligacao for item in plan.associacoes}
    _validate_assignments(suggestion.assignments, by_id)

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

    associations = tuple(
        AssociacaoLigacaoCircuito(identifier, replacements.get(identifier, connection))
        for identifier, connection in by_id.items()
    )
    updated = criar_plano_ligacoes_circuitos(
        divisao=division,
        sistema=supply,
        associacoes=associations,
    )
    if create_residential_connection_plan_digest(
        updated
    ) == create_residential_connection_plan_digest(plan):
        return PhaseSuggestionApplicationResult("no_change", plan)
    return PhaseSuggestionApplicationResult("applied", updated)


def _validate_assignments(
    assignments: tuple[SuggestedPhaseAssignment, ...],
    by_id: dict[str, LigacaoCircuito],
) -> None:
    """Reject proposals that no longer match their manual monophase source."""

    identifiers = tuple(item.identificacao_circuito for item in assignments)
    if len(set(identifiers)) != len(identifiers):
        raise EngineeringCalculationError("sugestao possui circuitos duplicados.")

    for item in assignments:
        connection = by_id.get(item.identificacao_circuito)
        if connection is None:
            raise EngineeringCalculationError(
                "sugestao referencia circuito ausente do plano."
            )
        if len(connection.fases_utilizadas) != 1 or not connection.neutro_utilizado:
            raise EngineeringCalculationError(
                "sugestao so pode aplicar circuitos monofasicos com neutro."
            )
        if connection.fases_utilizadas[0] != item.fase_atual:
            raise EngineeringCalculationError(
                "sugestao de balanceamento desatualizada."
            )


__all__ = [
    "PhaseSuggestionApplicationResult",
    "apply_phase_balance_suggestion",
]
