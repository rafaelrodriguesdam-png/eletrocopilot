"""Focused tests for Fase 24C-5A Streamlit connection-plan current orchestration."""

from __future__ import annotations

from decimal import Decimal

import pytest

from eletrocopilot.domain.entities import LigacaoCircuito
from eletrocopilot.domain.enums import (
    FaseAlimentacao,
    OrigemDadosAlimentacao,
    TipoAmbiente,
)
from eletrocopilot.engineering.circuits import PlanoLigacoesCircuitos
from eletrocopilot.engineering.currents import (
    ResidentialConnectionPlanCurrentReproducibleResult,
)
from eletrocopilot.engineering.exceptions import EngineeringCalculationError
from eletrocopilot.engineering.provenance.residential import (
    create_residential_project_fingerprint,
)
from eletrocopilot.engineering.provenance.residential_connections import (
    create_residential_connection_plan_digest,
)
from eletrocopilot.presentation.streamlit.circuit_connections import (
    StreamlitCircuitConnectionSelection,
    build_streamlit_circuit_connection_plan,
)
from eletrocopilot.presentation.streamlit.flow import (
    StreamlitEnvironmentInput,
    StreamlitFlowResult,
    StreamlitProjectInput,
    StreamlitSupplySystemInput,
    calculate_streamlit_connection_plan_currents,
    execute_streamlit_mvp_flow,
)


def _input(
    *,
    room_name: str = "Sala",
    phase_neutral_voltage: str = "127",
    phase_phase_voltage: str = "220",
    three_phase: bool = False,
) -> StreamlitProjectInput:
    phases = (
        (
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_2,
            FaseAlimentacao.FASE_3,
        )
        if three_phase
        else (
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_2,
        )
    )
    return StreamlitProjectInput(
        nome="Casa 24C-5A",
        tensao_padrao_v=Decimal(phase_neutral_voltage),
        sistema_alimentacao=StreamlitSupplySystemInput(
            fases_disponiveis=phases,
            neutro_disponivel=True,
            tensao_fase_neutro_v=Decimal(phase_neutral_voltage),
            tensao_fase_fase_v=Decimal(phase_phase_voltage),
            origem_dados=OrigemDadosAlimentacao.DECLARADA_USUARIO,
        ),
        ambientes=(
            StreamlitEnvironmentInput(
                nome=room_name,
                tipo=TipoAmbiente.SALA,
                area_m2=Decimal("12"),
                perimetro_m=Decimal("14"),
            ),
        ),
    )


def _single_phase_connection(
    phase: FaseAlimentacao = FaseAlimentacao.FASE_1,
) -> LigacaoCircuito:
    return LigacaoCircuito(
        fases_utilizadas=(phase,),
        neutro_utilizado=True,
    )


def _three_phase_connection() -> LigacaoCircuito:
    return LigacaoCircuito(
        fases_utilizadas=(
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_2,
            FaseAlimentacao.FASE_3,
        ),
        neutro_utilizado=False,
    )


def _partial_plan(
    result: StreamlitFlowResult,
    connection: LigacaoCircuito | None = None,
) -> PlanoLigacoesCircuitos:
    supply = result.projeto.sistema_alimentacao
    assert supply is not None

    selected = connection or _single_phase_connection()
    first_id = result.divisao_circuitos.circuitos[0].identificacao
    selections = tuple(
        StreamlitCircuitConnectionSelection(
            identificacao_circuito=circuit.identificacao,
            ligacao=selected if circuit.identificacao == first_id else None,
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


def test_streamlit_helper_returns_reproducible_result_for_partial_plan() -> None:
    flow_result = execute_streamlit_mvp_flow(_input())
    plan = _partial_plan(flow_result)

    connection_result = calculate_streamlit_connection_plan_currents(
        flow_result,
        plan,
    )

    assert isinstance(
        connection_result,
        ResidentialConnectionPlanCurrentReproducibleResult,
    )
    assert tuple(
        item.identificacao for item in connection_result.correntes.circuitos
    ) == (flow_result.divisao_circuitos.circuitos[0].identificacao,)
    assert connection_result.correntes.circuitos_pendentes == tuple(
        circuit.identificacao for circuit in flow_result.divisao_circuitos.circuitos[1:]
    )
    assert connection_result.estado_reproduzivel.connection_plan is plan
    assert connection_result.estado_reproduzivel.connection_plan_digest == (
        create_residential_connection_plan_digest(plan)
    )

    expected_fingerprint = create_residential_project_fingerprint(
        flow_result.projeto,
        project_schema_version="1.0",
    )
    assert (
        connection_result.estado_reproduzivel.calculation_fingerprint.fingerprint_digest
        == expected_fingerprint.fingerprint_digest
    )


def test_streamlit_helper_recalculates_after_voltage_only_change() -> None:
    original_result = execute_streamlit_mvp_flow(
        _input(
            phase_neutral_voltage="127",
            phase_phase_voltage="220",
        )
    )
    plan = _partial_plan(original_result)

    changed_result = execute_streamlit_mvp_flow(
        _input(
            phase_neutral_voltage="130",
            phase_phase_voltage="230",
        )
    )

    original = calculate_streamlit_connection_plan_currents(
        original_result,
        plan,
    )
    changed = calculate_streamlit_connection_plan_currents(
        changed_result,
        plan,
    )

    assert (
        original.estado_reproduzivel.connection_plan_digest
        == changed.estado_reproduzivel.connection_plan_digest
    )
    assert (
        original.estado_reproduzivel.calculation_fingerprint.fingerprint_digest
        != changed.estado_reproduzivel.calculation_fingerprint.fingerprint_digest
    )
    assert (
        original.estado_reproduzivel.state_digest
        != changed.estado_reproduzivel.state_digest
    )
    assert (
        original.correntes.circuitos[0].corrente.valor
        != changed.correntes.circuitos[0].corrente.valor
    )
    assert original.correntes.circuitos[0].tensao.valor == Decimal("127")
    assert changed.correntes.circuitos[0].tensao.valor == Decimal("130")


def test_streamlit_helper_rejects_stale_plan() -> None:
    original_result = execute_streamlit_mvp_flow(_input(room_name="Sala"))
    plan = _partial_plan(original_result)

    current_result = execute_streamlit_mvp_flow(_input(room_name="Quarto"))

    with pytest.raises(
        EngineeringCalculationError,
        match="plano de ligacoes desatualizado",
    ):
        calculate_streamlit_connection_plan_currents(
            current_result,
            plan,
        )


def test_streamlit_helper_keeps_three_phase_current_blocked() -> None:
    flow_result = execute_streamlit_mvp_flow(_input(three_phase=True))
    plan = _partial_plan(flow_result, _three_phase_connection())

    with pytest.raises(
        EngineeringCalculationError,
        match="corrente de ligacao trifasica ainda nao pode ser calculada",
    ):
        calculate_streamlit_connection_plan_currents(
            flow_result,
            plan,
        )


def test_streamlit_helper_does_not_use_or_mutate_historical_current_result(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    flow_result = execute_streamlit_mvp_flow(_input())
    plan = _partial_plan(flow_result)
    historical_currents = flow_result.correntes_circuitos

    def fail_if_called(*args: object, **kwargs: object) -> None:
        raise AssertionError("legacy current engine must not be called")

    monkeypatch.setattr(
        "eletrocopilot.engineering.currents.residential.calcular_corrente_circuito",
        fail_if_called,
    )
    monkeypatch.setattr(
        "eletrocopilot.engineering.currents.residential."
        "calcular_correntes_divisao_circuitos",
        fail_if_called,
    )

    connection_result = calculate_streamlit_connection_plan_currents(
        flow_result,
        plan,
    )

    assert connection_result.correntes.circuitos
    assert flow_result.correntes_circuitos is historical_currents
    assert flow_result.correntes_circuitos == historical_currents
