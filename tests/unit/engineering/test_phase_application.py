"""Tests for atomic, freshness-gated application of phase suggestions."""

from __future__ import annotations

from decimal import Decimal

import pytest

from eletrocopilot.domain.entities import (
    Ambiente,
    LigacaoCircuito,
    Projeto,
    SistemaAlimentacao,
)
from eletrocopilot.domain.enums import (
    FaseAlimentacao,
    OrigemDadosAlimentacao,
    TipoAmbiente,
)
from eletrocopilot.domain.value_objects import AreaM2, PerimetroM, TensaoV
from eletrocopilot.engineering.balancing import (
    PhaseBalanceSuggestion,
    ResidentialPhaseMetricsReproducibleResult,
    SuggestedPhaseAssignment,
    apply_phase_balance_suggestion,
    calcular_metricas_desequilibrio_fases_reproduziveis,
    suggest_reproducible_monophase_balance,
)
from eletrocopilot.engineering.circuits import (
    AssociacaoLigacaoCircuito,
    CircuitDivisionResult,
    PlanoLigacoesCircuitos,
    criar_plano_ligacoes_circuitos,
    dividir_circuitos_residenciais,
)
from eletrocopilot.engineering.exceptions import EngineeringCalculationError
from eletrocopilot.engineering.provenance.residential import (
    create_residential_project_fingerprint,
)


def _supply() -> SistemaAlimentacao:
    return SistemaAlimentacao(
        fases_disponiveis=(FaseAlimentacao.FASE_1, FaseAlimentacao.FASE_2),
        neutro_disponivel=True,
        tensao_fase_neutro_v=TensaoV(Decimal("127")),
        tensao_fase_fase_v=TensaoV(Decimal("220")),
        origem_dados=OrigemDadosAlimentacao.DECLARADA_USUARIO,
    )


def _project(supply: SistemaAlimentacao) -> Projeto:
    return Projeto(
        nome="Casa",
        tensao_padrao_v=TensaoV(Decimal("127")),
        sistema_alimentacao=supply,
        ambientes=[
            Ambiente(
                nome="Sala",
                tipo=TipoAmbiente.SALA,
                area_m2=AreaM2(Decimal("12")),
                perimetro_m=PerimetroM(Decimal("14")),
            ),
            Ambiente(
                nome="Cozinha",
                tipo=TipoAmbiente.COZINHA,
                area_m2=AreaM2(Decimal("9")),
                perimetro_m=PerimetroM(Decimal("12")),
            ),
        ],
    )


def _connection(phase: FaseAlimentacao) -> LigacaoCircuito:
    return LigacaoCircuito(fases_utilizadas=(phase,), neutro_utilizado=True)


def _context() -> tuple[
    SistemaAlimentacao,
    CircuitDivisionResult,
    PlanoLigacoesCircuitos,
    ResidentialPhaseMetricsReproducibleResult,
    PhaseBalanceSuggestion,
]:
    supply = _supply()
    project = _project(supply)
    division = dividir_circuitos_residenciais(project)
    plan = criar_plano_ligacoes_circuitos(
        divisao=division,
        sistema=supply,
        associacoes=tuple(
            AssociacaoLigacaoCircuito(
                circuit.identificacao,
                _connection(FaseAlimentacao.FASE_1),
            )
            for circuit in division.circuitos
        ),
    )
    fingerprint = create_residential_project_fingerprint(
        project,
        project_schema_version="1.2",
    )
    result = calcular_metricas_desequilibrio_fases_reproduziveis(
        division,
        plano=plan,
        calculation_fingerprint=fingerprint,
    )
    return (
        supply,
        division,
        plan,
        result,
        suggest_reproducible_monophase_balance(result),
    )


def test_applies_suggestion_without_mutating_source_plan() -> None:
    supply, division, plan, result, suggestion = _context()

    applied = apply_phase_balance_suggestion(
        suggestion,
        plan=plan,
        division=division,
        supply=supply,
        current_state_digest=result.estado_reproduzivel.state_digest,
    )

    assert applied.status == "applied"
    assert applied.plan is not plan
    assert applied.plan.associacoes != plan.associacoes
    assert all(
        association.ligacao.fases_utilizadas == (FaseAlimentacao.FASE_1,)
        for association in plan.associacoes
    )


def test_rejects_suggestion_when_state_digest_is_stale() -> None:
    supply, division, plan, result, suggestion = _context()

    with pytest.raises(EngineeringCalculationError, match="desatualizada"):
        apply_phase_balance_suggestion(
            suggestion,
            plan=plan,
            division=division,
            supply=supply,
            current_state_digest="0" * 64,
        )

    assert result.estado_reproduzivel.connection_plan is plan


def test_rejects_suggestion_when_manual_plan_changed_after_generation() -> None:
    supply, division, plan, result, suggestion = _context()
    changed_plan = criar_plano_ligacoes_circuitos(
        divisao=division,
        sistema=supply,
        associacoes=tuple(
            AssociacaoLigacaoCircuito(
                item.identificacao_circuito,
                _connection(FaseAlimentacao.FASE_2),
            )
            for item in plan.associacoes
        ),
    )

    with pytest.raises(EngineeringCalculationError, match="desatualizada"):
        apply_phase_balance_suggestion(
            suggestion,
            plan=changed_plan,
            division=division,
            supply=supply,
            current_state_digest=result.estado_reproduzivel.state_digest,
        )


def test_rejects_assignment_that_no_longer_matches_manual_phase() -> None:
    supply, division, plan, result, suggestion = _context()
    original = suggestion.assignments[0]
    incompatible = PhaseBalanceSuggestion(
        status="suggested",
        method=suggestion.method,
        is_optimal=suggestion.is_optimal,
        assignments=(
            SuggestedPhaseAssignment(
                original.identificacao_circuito,
                FaseAlimentacao.FASE_2,
                original.fase_sugerida,
            ),
        ),
        baseline_key=suggestion.baseline_key,
        proposal_key=suggestion.proposal_key,
        phase_currents=suggestion.phase_currents,
        source_state_digest=result.estado_reproduzivel.state_digest,
        source_connection_plan_digest=(
            result.estado_reproduzivel.connection_plan_digest
        ),
    )

    with pytest.raises(EngineeringCalculationError, match="desatualizada"):
        apply_phase_balance_suggestion(
            incompatible,
            plan=plan,
            division=division,
            supply=supply,
            current_state_digest=result.estado_reproduzivel.state_digest,
        )


def test_no_improvement_is_idempotent_and_returns_same_plan() -> None:
    supply, division, plan, result, suggestion = _context()
    no_change = PhaseBalanceSuggestion(
        status="no_improvement",
        method=suggestion.method,
        is_optimal=suggestion.is_optimal,
        assignments=suggestion.assignments,
        baseline_key=suggestion.baseline_key,
        proposal_key=suggestion.proposal_key,
        phase_currents=suggestion.phase_currents,
        source_state_digest=result.estado_reproduzivel.state_digest,
        source_connection_plan_digest=(
            result.estado_reproduzivel.connection_plan_digest
        ),
    )

    applied = apply_phase_balance_suggestion(
        no_change,
        plan=plan,
        division=division,
        supply=supply,
        current_state_digest=result.estado_reproduzivel.state_digest,
    )

    assert applied.status == "no_change"
    assert applied.plan is plan
