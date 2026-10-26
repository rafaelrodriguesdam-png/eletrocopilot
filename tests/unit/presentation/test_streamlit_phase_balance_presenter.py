"""Tests for Streamlit manual phase-balance orchestration and presenter."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import cast

import pytest

from eletrocopilot.domain.entities import LigacaoCircuito
from eletrocopilot.domain.enums import (
    FaseAlimentacao,
    OrigemDadosAlimentacao,
    TipoAmbiente,
)
from eletrocopilot.domain.value_objects import CorrenteA
from eletrocopilot.engineering.balancing import (
    BalanceableCircuit,
    PhaseCurrent,
    PhaseCurrentAggregationResult,
    PhaseCurrentPairDifference,
    PhaseImbalanceMetrics,
    ResidentialPhaseMetricsReproducibleResult,
    suggest_monophase_balance,
)
from eletrocopilot.engineering.circuits import PlanoLigacoesCircuitos
from eletrocopilot.engineering.memorial import CalculationLedger
from eletrocopilot.presentation.streamlit.circuit_connections import (
    StreamlitCircuitConnectionSelection,
    build_streamlit_circuit_connection_plan,
)
from eletrocopilot.presentation.streamlit.flow import (
    StreamlitEnvironmentInput,
    StreamlitFlowResult,
    StreamlitProjectInput,
    StreamlitSupplySystemInput,
    calculate_streamlit_manual_phase_balance,
    execute_streamlit_mvp_flow,
)
from eletrocopilot.presentation.streamlit.phase_balance_presenter import (
    StreamlitManualPhaseBalanceView,
    build_streamlit_manual_phase_balance_view,
    build_streamlit_phase_balance_suggestion_view,
)


def _input() -> StreamlitProjectInput:
    return StreamlitProjectInput(
        nome="Casa 24D-4",
        tensao_padrao_v=Decimal("127"),
        sistema_alimentacao=StreamlitSupplySystemInput(
            fases_disponiveis=(
                FaseAlimentacao.FASE_1,
                FaseAlimentacao.FASE_2,
            ),
            neutro_disponivel=True,
            tensao_fase_neutro_v=Decimal("127"),
            tensao_fase_fase_v=Decimal("220"),
            origem_dados=OrigemDadosAlimentacao.DECLARADA_USUARIO,
        ),
        ambientes=(
            StreamlitEnvironmentInput(
                nome="Sala",
                tipo=TipoAmbiente.SALA,
                area_m2=Decimal("12"),
                perimetro_m=Decimal("14"),
            ),
        ),
    )


def _connection(
    phase: FaseAlimentacao = FaseAlimentacao.FASE_1,
) -> LigacaoCircuito:
    return LigacaoCircuito(
        fases_utilizadas=(phase,),
        neutro_utilizado=True,
    )


def _partial_plan(
    result: StreamlitFlowResult,
    *,
    phase: FaseAlimentacao = FaseAlimentacao.FASE_1,
) -> PlanoLigacoesCircuitos:
    supply = result.projeto.sistema_alimentacao
    assert supply is not None

    first_id = result.divisao_circuitos.circuitos[0].identificacao
    selections = tuple(
        StreamlitCircuitConnectionSelection(
            identificacao_circuito=circuit.identificacao,
            ligacao=(_connection(phase) if circuit.identificacao == first_id else None),
        )
        for circuit in result.divisao_circuitos.circuitos
    )

    plan = build_streamlit_circuit_connection_plan(
        divisao=result.divisao_circuitos,
        sistema=supply,
        selecoes=selections,
    )
    assert plan is not None
    return plan


def _phase_metrics_result(
    *,
    phase: FaseAlimentacao = FaseAlimentacao.FASE_1,
) -> ResidentialPhaseMetricsReproducibleResult:
    flow_result = execute_streamlit_mvp_flow(_input())
    plan = _partial_plan(flow_result, phase=phase)
    return calculate_streamlit_manual_phase_balance(flow_result, plan)


def test_flow_calcula_metricas_reproduziveis_para_plano_manual() -> None:
    flow_result = execute_streamlit_mvp_flow(_input())
    plan = _partial_plan(flow_result)

    result = calculate_streamlit_manual_phase_balance(
        flow_result,
        plan,
    )

    assert isinstance(result, ResidentialPhaseMetricsReproducibleResult)
    assert result.estado_reproduzivel.connection_plan is plan
    assert result.correntes.circuitos
    assert result.correntes_por_fase.fases
    assert result.metricas.diferencas_pares
    assert (
        result.correntes.circuitos_pendentes
        == result.correntes_por_fase.circuitos_pendentes
        == result.metricas.circuitos_pendentes
    )


def test_mudanca_manual_de_fase_e_refletida_na_view() -> None:
    result_f1 = _phase_metrics_result(
        phase=FaseAlimentacao.FASE_1,
    )
    result_f2 = _phase_metrics_result(
        phase=FaseAlimentacao.FASE_2,
    )

    view_f1 = build_streamlit_manual_phase_balance_view(result_f1)
    view_f2 = build_streamlit_manual_phase_balance_view(result_f2)

    assert view_f1.fases_maximas == "F1"
    assert view_f2.fases_maximas == "F2"
    assert view_f1.fases_minimas == "F2"
    assert view_f2.fases_minimas == "F1"

    assert view_f1.state_digest != view_f2.state_digest


def test_presenter_preserva_correntes_metricas_e_pendencias() -> None:
    result = _phase_metrics_result()

    view = build_streamlit_manual_phase_balance_view(result)

    assert isinstance(view, StreamlitManualPhaseBalanceView)
    assert tuple(item.fase for item in view.correntes_fases) == (
        "F1",
        "F2",
    )
    assert all(item.corrente for item in view.correntes_fases)
    assert view.corrente_minima
    assert view.corrente_maxima
    assert view.amplitude
    assert view.fases_minimas
    assert view.fases_maximas
    assert len(view.diferencas_pares) == 1

    assert view.circuitos_pendentes == result.metricas.circuitos_pendentes
    assert view.state_digest == result.estado_reproduzivel.state_digest


def test_presenter_exibe_empate_sem_desempatar_arbitrariamente() -> None:
    base = _phase_metrics_result()

    aggregation = PhaseCurrentAggregationResult(
        fases=(
            PhaseCurrent(
                fase=FaseAlimentacao.FASE_1,
                corrente=CorrenteA(Decimal("10")),
            ),
            PhaseCurrent(
                fase=FaseAlimentacao.FASE_2,
                corrente=CorrenteA(Decimal("10")),
            ),
        ),
        circuitos_pendentes=(),
        ledger=CalculationLedger(contexto="teste de apresentacao"),
    )

    metrics = PhaseImbalanceMetrics(
        corrente_minima=CorrenteA(Decimal("10")),
        corrente_maxima=CorrenteA(Decimal("10")),
        amplitude=CorrenteA(Decimal("0")),
        fases_minimas=(
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_2,
        ),
        fases_maximas=(
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_2,
        ),
        diferencas_pares=(
            PhaseCurrentPairDifference(
                fase_a=FaseAlimentacao.FASE_1,
                fase_b=FaseAlimentacao.FASE_2,
                diferenca=CorrenteA(Decimal("0")),
            ),
        ),
        circuitos_pendentes=(),
        ledger=CalculationLedger(contexto="teste de apresentacao"),
    )

    result = replace(
        base,
        correntes_por_fase=aggregation,
        metricas=metrics,
    )

    view = build_streamlit_manual_phase_balance_view(result)

    assert view.fases_minimas == "F1 + F2"
    assert view.fases_maximas == "F1 + F2"
    assert view.amplitude.startswith("0")
    assert view.diferencas_pares[0].fases == "F1 - F2"
    assert view.diferencas_pares[0].diferenca.startswith("0")


def test_presenter_exibe_sugestao_sem_aplicar_plano() -> None:
    suggestion = suggest_monophase_balance(
        (
            BalanceableCircuit("C1", Decimal("5"), FaseAlimentacao.FASE_1),
            BalanceableCircuit("C2", Decimal("7"), FaseAlimentacao.FASE_1),
        ),
        available_phases=(FaseAlimentacao.FASE_1, FaseAlimentacao.FASE_2),
    )

    view = build_streamlit_phase_balance_suggestion_view(suggestion)

    assert view.status == "suggested"
    assert view.optimality_notice.startswith("Solução ótima")
    assert view.changes == (("C2", "F1", "F2"),)
    assert tuple(item.fase for item in view.current_comparison) == ("F1", "F2")
    assert tuple(item.antes for item in view.current_comparison) == (
        "12,00 A",
        "0,00 A",
    )
    assert tuple(item.depois for item in view.current_comparison) == (
        "5,00 A",
        "7,00 A",
    )


def test_presenter_omite_comparacao_sem_referencia_manual() -> None:
    suggestion = suggest_monophase_balance(
        (BalanceableCircuit("C1", Decimal("5")),),
        available_phases=(FaseAlimentacao.FASE_1, FaseAlimentacao.FASE_2),
    )
    view = build_streamlit_phase_balance_suggestion_view(suggestion)
    assert suggestion.baseline_phase_currents is None
    assert view.current_comparison == ()


def test_flow_rejeita_resultado_invalido() -> None:
    flow_result = execute_streamlit_mvp_flow(_input())
    plan = _partial_plan(flow_result)
    invalid_result = cast(StreamlitFlowResult, object())

    with pytest.raises(
        TypeError,
        match=r"result deve ser StreamlitFlowResult\.",
    ):
        calculate_streamlit_manual_phase_balance(
            invalid_result,
            plan,
        )


def test_flow_rejeita_plano_invalido() -> None:
    flow_result = execute_streamlit_mvp_flow(_input())
    invalid_plan = cast(PlanoLigacoesCircuitos, object())

    with pytest.raises(
        TypeError,
        match=r"plan deve ser PlanoLigacoesCircuitos\.",
    ):
        calculate_streamlit_manual_phase_balance(
            flow_result,
            invalid_plan,
        )


def test_presenter_rejeita_tipo_invalido() -> None:
    invalid_result = cast(
        ResidentialPhaseMetricsReproducibleResult,
        object(),
    )

    with pytest.raises(
        TypeError,
        match="resultado deve ser ResidentialPhaseMetricsReproducibleResult",
    ):
        build_streamlit_manual_phase_balance_view(invalid_result)
