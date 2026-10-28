"""A suggestion failure must not hide valid currents or the connection editor."""

from __future__ import annotations

import logging
from importlib import import_module

import pytest
from streamlit_app_test_helpers import (
    CIRCUIT_CONNECTION_PLAN_STATE_KEY,
    click_button,
    generate_results,
    result,
    start_app,
    text_contains,
)

from eletrocopilot.domain.entities import LigacaoCircuito
from eletrocopilot.domain.enums import FaseAlimentacao
from eletrocopilot.engineering.circuits import PlanoLigacoesCircuitos
from eletrocopilot.engineering.exceptions import EngineeringCalculationError
from eletrocopilot.presentation.streamlit.circuit_connections import (
    StreamlitCircuitConnectionSelection,
    build_streamlit_circuit_connection_plan,
)


@pytest.mark.parametrize("page", ["overview", "circuits"])
def test_suggestion_unavailability_preserves_currents_and_editing(page: str) -> None:
    app = click_button(start_app(), "carregar exemplo residencial")
    app = generate_results(app)
    original_result = result(app)
    supply = original_result.projeto.sistema_alimentacao
    assert supply is not None
    plan = build_streamlit_circuit_connection_plan(
        divisao=original_result.divisao_circuitos,
        sistema=supply,
        selecoes=tuple(
            StreamlitCircuitConnectionSelection(
                identificacao_circuito=circuit.identificacao,
                ligacao=(
                    LigacaoCircuito(
                        fases_utilizadas=(
                            FaseAlimentacao.FASE_1,
                            FaseAlimentacao.FASE_2,
                        ),
                        neutro_utilizado=False,
                    )
                    if circuit.identificacao == "CIR-ESP-01"
                    else None
                ),
            )
            for circuit in original_result.divisao_circuitos.circuitos
        ),
    )
    assert isinstance(plan, PlanoLigacoesCircuitos)
    app.session_state[CIRCUIT_CONNECTION_PLAN_STATE_KEY] = plan
    app = app.switch_page(
        f"src/eletrocopilot/presentation/streamlit/pages/{page}.py"
    ).run(timeout=20)

    assert app.exception == []
    assert result(app) == original_result
    assert app.session_state[CIRCUIT_CONNECTION_PLAN_STATE_KEY] == plan
    assert text_contains(app, "corrente conforme ligacao declarada")
    assert text_contains(app, "circuitos sem ligacao definida")
    assert text_contains(app, "balanceamento manual")
    assert any(button.label == "Salvar plano de ligações" for button in app.button)
    assert any(button.label == "Remover plano de ligações" for button in app.button)
    assert text_contains(app, "nao ha circuitos monofasicos elegiveis")
    assert not any(button.label == "Aplicar sugestão" for button in app.button)
    current_tables = [
        table.value
        for table in app.dataframe
        if "Corrente conforme ligação (A)" in table.value.columns
    ]
    assert len(current_tables) == 1
    assert current_tables[0]["Corrente conforme ligação (A)"].tolist() == ["10,00 A"]
    assert current_tables[0]["Tensão resolvida (V)"].tolist() == ["220 V"]
    app = click_button(app, "remover plano de ligacoes")
    assert app.exception == []
    assert app.session_state[CIRCUIT_CONNECTION_PLAN_STATE_KEY] is None
    assert result(app) == original_result


@pytest.mark.parametrize("page", ["overview", "circuits"])
@pytest.mark.parametrize("failure_stage", ["suggest", "view", "render"])
@pytest.mark.parametrize("expected_failure", [True, False])
def test_suggestion_errors_are_contained_without_losing_plan(
    page: str,
    failure_stage: str,
    expected_failure: bool,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    app = click_button(start_app(), "carregar exemplo residencial")
    app = generate_results(app)
    original_result = result(app)
    supply = original_result.projeto.sistema_alimentacao
    assert supply is not None
    plan = build_streamlit_circuit_connection_plan(
        divisao=original_result.divisao_circuitos,
        sistema=supply,
        selecoes=tuple(
            StreamlitCircuitConnectionSelection(
                identificacao_circuito=circuit.identificacao,
                ligacao=(
                    LigacaoCircuito(
                        fases_utilizadas=(FaseAlimentacao.FASE_1,),
                        neutro_utilizado=True,
                    )
                    if circuit.identificacao == "CIR-ILU-01"
                    else None
                ),
            )
            for circuit in original_result.divisao_circuitos.circuitos
        ),
    )
    assert plan is not None
    app.session_state[CIRCUIT_CONNECTION_PLAN_STATE_KEY] = plan

    def fail(*_args: object, **_kwargs: object) -> object:
        error_type = EngineeringCalculationError if expected_failure else RuntimeError
        raise error_type("SECRET_TOKEN=sentinel /private/project.json")

    monkeypatch.setattr(
        import_module("eletrocopilot.presentation.streamlit.app"),
        (
            "suggest_reproducible_monophase_balance"
            if failure_stage == "suggest"
            else (
                "build_streamlit_phase_balance_suggestion_view"
                if failure_stage == "view"
                else "_render_phase_balance_suggestion"
            )
        ),
        fail,
    )
    with caplog.at_level(logging.ERROR):
        app = app.switch_page(
            f"src/eletrocopilot/presentation/streamlit/pages/{page}.py"
        ).run(timeout=20)

    assert app.exception == []
    assert result(app) == original_result
    assert app.session_state[CIRCUIT_CONNECTION_PLAN_STATE_KEY] == plan
    assert text_contains(app, "corrente conforme ligacao declarada")
    assert any(button.label == "Salvar plano de ligações" for button in app.button)
    assert any(button.label == "Remover plano de ligações" for button in app.button)
    assert text_contains(app, "sugestao de balanceamento")
    assert not text_contains(app, "SECRET_TOKEN")
    assert not text_contains(app, "/private/project.json")
    assert "SECRET_TOKEN" not in caplog.text
    if not expected_failure:
        assert "operation=suggest_phase_balance details_suppressed=true" in caplog.text
