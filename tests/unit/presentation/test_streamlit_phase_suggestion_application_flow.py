"""End-to-end AppTest coverage for controlled phase-suggestion application."""

from __future__ import annotations

from collections.abc import Callable
from decimal import Decimal
from importlib import import_module
from typing import Any, cast

from _pytest.monkeypatch import MonkeyPatch
from streamlit.testing.v1 import AppTest
from streamlit_app_test_helpers import (
    CIRCUIT_CONNECTION_PLAN_STATE_KEY,
    ENVIRONMENTS_STATE_KEY,
    RESULT_STATE_KEY,
    SUPPLY_SYSTEM_STATE_KEY,
    add_specific_load,
    click_button,
    generate_results,
    result,
    start_app,
    text_contains,
)

from eletrocopilot.domain.entities import LigacaoCircuito
from eletrocopilot.domain.enums import (
    FaseAlimentacao,
    OrigemDadosAlimentacao,
    TipoAmbiente,
)
from eletrocopilot.engineering.circuits import PlanoLigacoesCircuitos
from eletrocopilot.presentation.streamlit import (
    StreamlitEnvironmentInput,
    StreamlitSupplySystemInput,
)
from eletrocopilot.presentation.streamlit.circuit_connections import (
    StreamlitCircuitConnectionSelection,
    build_streamlit_circuit_connection_plan,
)


def _generated_127v_project() -> AppTest:
    """Use a compact 127/220 V fixture with two eligible mono TUE loads."""

    app = start_app()
    app.session_state[SUPPLY_SYSTEM_STATE_KEY] = StreamlitSupplySystemInput(
        fases_disponiveis=(FaseAlimentacao.FASE_1, FaseAlimentacao.FASE_2),
        neutro_disponivel=True,
        tensao_fase_neutro_v=Decimal("127"),
        tensao_fase_fase_v=Decimal("220"),
        origem_dados=OrigemDadosAlimentacao.DECLARADA_USUARIO,
    )
    app.session_state[ENVIRONMENTS_STATE_KEY] = [
        StreamlitEnvironmentInput(
            nome="Sala teste 24G",
            tipo=TipoAmbiente.SALA,
            area_m2=Decimal("12"),
            perimetro_m=Decimal("14"),
        )
    ]
    app = app.run(timeout=20)
    app = add_specific_load(
        app,
        "Carga 9 A",
        1143.0,
        voltage_v=127.0,
    )
    app = add_specific_load(
        app,
        "Carga 8 A",
        1016.0,
        voltage_v=127.0,
    )
    app = generate_results(app)

    supply = result(app).projeto.sistema_alimentacao
    assert supply is not None
    selections = tuple(
        StreamlitCircuitConnectionSelection(
            identificacao_circuito=circuit.identificacao,
            ligacao=LigacaoCircuito(
                fases_utilizadas=(FaseAlimentacao.FASE_1,),
                neutro_utilizado=True,
            ),
        )
        for circuit in result(app).divisao_circuitos.circuitos
    )
    plan = build_streamlit_circuit_connection_plan(
        divisao=result(app).divisao_circuitos,
        sistema=supply,
        selecoes=selections,
    )
    assert isinstance(plan, PlanoLigacoesCircuitos)
    app.session_state[CIRCUIT_CONNECTION_PLAN_STATE_KEY] = plan
    return app.run(timeout=20)


def _has_button(app: AppTest, expected_label: str) -> bool:
    return any(
        button.label.casefold() == expected_label.casefold() for button in app.button
    )


def _app_with_applicable_suggestion() -> AppTest:
    app = _generated_127v_project()
    assert _has_button(app, "Aplicar sugestão")
    assert text_contains(app, "soma das magnitudes estimadas dos circuitos")
    comparison_tables = [
        frame.value
        for frame in app.dataframe
        if tuple(frame.value.columns) == ("Fase", "Antes (A)", "Depois (A)")
    ]
    assert len(comparison_tables) == 1
    assert tuple(comparison_tables[0]["Fase"]) == ("F1", "F2")
    assert app.exception == []
    return app


def test_phase_suggestion_confirmation_invalidates_results_then_regenerates() -> None:
    app = _app_with_applicable_suggestion()
    source_plan = app.session_state[CIRCUIT_CONNECTION_PLAN_STATE_KEY]

    assert source_plan is not None
    assert all(
        association.ligacao.fases_utilizadas == (FaseAlimentacao.FASE_1,)
        for association in source_plan.associacoes
    )

    app = click_button(app, "aplicar sugestao")

    assert text_contains(app, "confirme a aplicacao")
    assert app.session_state[CIRCUIT_CONNECTION_PLAN_STATE_KEY] == source_plan

    app = click_button(app, "confirmar aplicacao")

    assert text_contains(app, "sugestao aplicada ao plano da sessao")
    assert app.session_state[CIRCUIT_CONNECTION_PLAN_STATE_KEY] is not None
    assert app.session_state[CIRCUIT_CONNECTION_PLAN_STATE_KEY] != source_plan
    assert app.session_state[RESULT_STATE_KEY] is None

    app = generate_results(app)

    assert app.session_state[CIRCUIT_CONNECTION_PLAN_STATE_KEY] is not None
    assert result(app) is not None
    assert app.exception == []


def test_phase_suggestion_cancel_preserves_plan_and_results() -> None:
    app = _app_with_applicable_suggestion()
    source_plan = app.session_state[CIRCUIT_CONNECTION_PLAN_STATE_KEY]
    source_result = result(app)

    assert source_plan is not None

    app = click_button(app, "aplicar sugestao")
    app = click_button(app, "cancelar")

    assert app.session_state[CIRCUIT_CONNECTION_PLAN_STATE_KEY] == source_plan
    assert result(app) == source_result
    assert _has_button(app, "Aplicar sugestão")
    assert app.exception == []


def test_stale_suggestion_is_rejected_without_changing_session(
    monkeypatch: MonkeyPatch,
) -> None:
    app = _app_with_applicable_suggestion()
    source_plan = app.session_state[CIRCUIT_CONNECTION_PLAN_STATE_KEY]
    source_result = result(app)
    app_module = cast(
        Any,
        import_module("eletrocopilot.presentation.streamlit.app"),
    )
    apply_suggestion = cast(
        Callable[..., Any], app_module.apply_phase_balance_suggestion
    )

    app = click_button(app, "aplicar sugestao")

    def reject_stale_suggestion(*args: Any, **kwargs: Any) -> Any:
        kwargs["current_state_digest"] = "0" * 64
        return apply_suggestion(*args, **kwargs)

    monkeypatch.setattr(
        app_module,
        "apply_phase_balance_suggestion",
        reject_stale_suggestion,
    )
    app = click_button(app, "confirmar aplicacao")

    assert text_contains(app, "sugestao esta desatualizada")
    assert app.session_state[CIRCUIT_CONNECTION_PLAN_STATE_KEY] == source_plan
    assert result(app) == source_result
    assert app.exception == []
