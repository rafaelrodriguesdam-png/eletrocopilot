"""AppTest regressions for Fase 24C-5B connection-current presentation."""

from __future__ import annotations

from decimal import Decimal

from streamlit.testing.v1 import AppTest
from streamlit_app_test_helpers import (
    CIRCUIT_CONNECTION_PLAN_STATE_KEY,
    SUPPLY_SYSTEM_STATE_KEY,
    click_button,
    generate_results,
    result,
    start_app,
    text_contains,
)

from eletrocopilot.domain.entities import LigacaoCircuito
from eletrocopilot.domain.enums import FaseAlimentacao, OrigemDadosAlimentacao
from eletrocopilot.engineering.circuits import PlanoLigacoesCircuitos
from eletrocopilot.presentation.streamlit import StreamlitSupplySystemInput
from eletrocopilot.presentation.streamlit.circuit_connections import (
    StreamlitCircuitConnectionSelection,
    build_streamlit_circuit_connection_plan,
)


def _demo_with_results() -> AppTest:
    app = start_app()
    app = click_button(app, "carregar exemplo residencial")
    return generate_results(app)


def _partial_first_circuit_plan(app: AppTest) -> PlanoLigacoesCircuitos:
    flow_result = result(app)
    supply = flow_result.projeto.sistema_alimentacao
    assert supply is not None

    first_id = flow_result.divisao_circuitos.circuitos[0].identificacao
    selections = tuple(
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
        for circuit in flow_result.divisao_circuitos.circuitos
    )
    plan = build_streamlit_circuit_connection_plan(
        divisao=flow_result.divisao_circuitos,
        sistema=supply,
        selecoes=selections,
    )
    assert plan is not None
    return plan


def test_no_plan_keeps_historical_current_and_prompts_manual_connection() -> None:
    app = _demo_with_results()

    assert text_contains(app, "corrente de referencia do fluxo historico")
    assert text_contains(
        app,
        "salve ao menos uma ligacao manual para calcular a corrente",
    )
    assert not text_contains(app, "essa integracao pertence a fase 24c")
    assert app.exception == []


def test_partial_plan_shows_connection_current_pending_circuits_and_traceability() -> (
    None
):
    app = _demo_with_results()
    plan = _partial_first_circuit_plan(app)

    app.session_state[CIRCUIT_CONNECTION_PLAN_STATE_KEY] = plan
    app = app.run(timeout=20)

    assert text_contains(app, "corrente conforme ligacao declarada")
    assert text_contains(app, "circuitos sem ligacao definida")
    assert text_contains(app, "resultado deterministico calculado somente")
    assert not text_contains(app, "essa integracao pertence a fase 24c")

    assert any(
        expander.label == "Rastreabilidade da corrente conforme ligação"
        for expander in app.expander
    )
    app = app.switch_page(
        "src/eletrocopilot/presentation/streamlit/pages/audit.py"
    ).run(timeout=20)

    assert text_contains(app, "Freshness reproduz\u00edvel")
    assert text_contains(app, "fingerprint: Sim")
    assert text_contains(app, "plano: Sim")
    assert text_contains(app, "estado: Sim")

    assert app.exception == []


def test_three_phase_plan_is_presented_as_controlled_block_without_fallback() -> None:
    app = start_app()
    app = click_button(app, "carregar exemplo residencial")
    app.session_state[SUPPLY_SYSTEM_STATE_KEY] = StreamlitSupplySystemInput(
        fases_disponiveis=(
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_2,
            FaseAlimentacao.FASE_3,
        ),
        neutro_disponivel=True,
        tensao_fase_neutro_v=Decimal("127"),
        tensao_fase_fase_v=Decimal("220"),
        origem_dados=OrigemDadosAlimentacao.DECLARADA_USUARIO,
    )
    app = app.run(timeout=20)
    app = generate_results(app)

    flow_result = result(app)
    supply = flow_result.projeto.sistema_alimentacao
    assert supply is not None
    assert len(supply.fases_disponiveis) == 3

    first_id = flow_result.divisao_circuitos.circuitos[0].identificacao
    selections = tuple(
        StreamlitCircuitConnectionSelection(
            identificacao_circuito=circuit.identificacao,
            ligacao=(
                LigacaoCircuito(
                    fases_utilizadas=(
                        FaseAlimentacao.FASE_1,
                        FaseAlimentacao.FASE_2,
                        FaseAlimentacao.FASE_3,
                    ),
                    neutro_utilizado=False,
                )
                if circuit.identificacao == first_id
                else None
            ),
        )
        for circuit in flow_result.divisao_circuitos.circuitos
    )
    plan = build_streamlit_circuit_connection_plan(
        divisao=flow_result.divisao_circuitos,
        sistema=supply,
        selecoes=selections,
    )
    assert plan is not None

    app.session_state[CIRCUIT_CONNECTION_PLAN_STATE_KEY] = plan
    app = app.run(timeout=20)

    assert text_contains(app, "corrente conforme ligacao indisponivel")
    assert text_contains(app, "trifasica")
    assert text_contains(app, "corrente de referencia do fluxo historico")
    assert app.exception == []
