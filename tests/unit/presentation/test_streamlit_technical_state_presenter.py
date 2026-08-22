"""Tests for the non-normative post-24C technical-state presenter."""

from __future__ import annotations

from decimal import Decimal

from eletrocopilot.domain.entities import LigacaoCircuito
from eletrocopilot.domain.enums import (
    FaseAlimentacao,
    OrigemDadosAlimentacao,
    TipoAmbiente,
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
    build_streamlit_post_24c_technical_state,
    calculate_streamlit_connection_plan_currents,
    execute_streamlit_mvp_flow,
)
from eletrocopilot.presentation.streamlit.technical_state_presenter import (
    build_streamlit_post_24c_technical_state_view,
)


def _result() -> StreamlitFlowResult:
    return execute_streamlit_mvp_flow(
        StreamlitProjectInput(
            nome="Casa presenter",
            tensao_padrao_v=Decimal("127"),
            ambientes=(
                StreamlitEnvironmentInput(
                    nome="Sala",
                    tipo=TipoAmbiente.SALA,
                    area_m2=Decimal("12"),
                    perimetro_m=Decimal("14"),
                ),
            ),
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
        )
    )


def test_presenter_exposes_supply_and_undefined_plan_without_normative_claims() -> None:
    view = build_streamlit_post_24c_technical_state_view(
        build_streamlit_post_24c_technical_state(_result(), plano=None)
    )

    assert view.has_supply_system is True
    assert view.plan_freshness_label == "Não definido"
    assert view.current_result_status_label == "Sem resultado conforme ligação"
    assert "conformidade" not in view.current_result_status_label.lower()


def test_presenter_exposes_partial_current_result_and_is_deterministic() -> None:
    result = _result()
    supply = result.projeto.sistema_alimentacao
    assert supply is not None
    first_id = result.divisao_circuitos.circuitos[0].identificacao
    plan = build_streamlit_circuit_connection_plan(
        divisao=result.divisao_circuitos,
        sistema=supply,
        selecoes=tuple(
            StreamlitCircuitConnectionSelection(
                identificacao_circuito=circuit.identificacao,
                ligacao=(
                    LigacaoCircuito(
                        fases_utilizadas=(FaseAlimentacao.FASE_1,),
                        neutro_utilizado=True,
                    )
                    if circuit.identificacao == first_id
                    else None
                ),
            )
            for circuit in result.divisao_circuitos.circuitos
        ),
    )
    assert plan is not None
    current_result = calculate_streamlit_connection_plan_currents(result, plan)
    first = build_streamlit_post_24c_technical_state_view(
        build_streamlit_post_24c_technical_state(
            result,
            plano=plan,
            resultado_correntes=current_result,
        )
    )
    second = build_streamlit_post_24c_technical_state_view(
        build_streamlit_post_24c_technical_state(
            result,
            plano=plan,
            resultado_correntes=current_result,
        )
    )

    assert first == second
    assert first.plan_freshness_label == "Atualizado"
    assert first.current_result_status_label == "Compatível com o estado atual"
    assert first.calculated_current_count == 1
    assert first.pending_current_count == len(result.divisao_circuitos.circuitos) - 1
