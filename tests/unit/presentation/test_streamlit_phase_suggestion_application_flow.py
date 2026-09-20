"""End-to-end AppTest coverage for controlled phase-suggestion application."""

from __future__ import annotations

from streamlit.testing.v1 import AppTest

from eletrocopilot.domain.enums import FaseAlimentacao
from streamlit_app_test_helpers import (
    add_environment,
    circuit_connection_plan,
    click_button,
    generate_results,
    label_key,
    result,
    set_selectbox,
    start_app,
    text_contains,
    visible_texts,
)


def _generated_demo_with_two_rooms() -> AppTest:
    app = start_app()
    app = click_button(app, "carregar exemplo residencial")
    app = click_button(app, "gerar resultados do projeto")
    # The second room makes the manually completed plan non-trivial.
    app = add_environment(
        app,
        "Sala adicional",
        area_m2=12.0,
        perimeter_m=14.0,
    )
    return generate_results(app)


def _save_all_circuits_on_f1(app: AppTest) -> AppTest:
    for circuit in result(app).divisao_circuitos.circuitos:
        app = set_selectbox(
            app,
            label_key(f"Ligação de {circuit.identificacao}"),
            1,
        )
    return click_button(app, "salvar plano de ligacoes")


def _has_button(app: AppTest, expected_label: str) -> bool:
    expected = label_key(expected_label)
    return any(label_key(button.label) == expected for button in app.button)


def _app_with_applicable_suggestion() -> AppTest:
    app = _generated_demo_with_two_rooms()
    app = _save_all_circuits_on_f1(app)

    labels = tuple(label_key(button.label) for button in app.button)
    relevant_texts = tuple(
        text
        for text in visible_texts(app)
        if any(
            term in label_key(text)
            for term in ("sugestao", "fase", "plano", "balanceamento", "ligacao")
        )
    )
    print("24G buttons:", labels)
    print("24G relevant texts:", relevant_texts)
    assert _has_button(app, "aplicar sugestao")
    return app


def test_phase_suggestion_confirmation_invalidates_results_then_regenerates() -> None:
    app = _app_with_applicable_suggestion()
    source_plan = circuit_connection_plan(app)

    assert source_plan is not None
    assert all(
        association.ligacao.fases_utilizadas == (FaseAlimentacao.FASE_1,)
        for association in source_plan.associacoes
    )

    app = click_button(app, "aplicar sugestao")

    assert text_contains(app, "confirme a aplicacao")
    assert circuit_connection_plan(app) == source_plan

    app = click_button(app, "confirmar aplicacao")

    assert text_contains(app, "sugestao aplicada ao plano da sessao")
    assert circuit_connection_plan(app) is not None
    assert circuit_connection_plan(app) != source_plan
    assert app.session_state["eletrocopilot_streamlit_result"] is None

    app = generate_results(app)

    assert circuit_connection_plan(app) is not None
    assert result(app) is not None
    assert app.exception == []


def test_phase_suggestion_cancel_preserves_plan_and_results() -> None:
    app = _app_with_applicable_suggestion()
    source_plan = circuit_connection_plan(app)
    source_result = result(app)

    assert source_plan is not None

    app = click_button(app, "aplicar sugestao")
    app = click_button(app, "cancelar")

    assert circuit_connection_plan(app) == source_plan
    assert result(app) == source_result
    assert _has_button(app, "aplicar sugestao")
    assert app.exception == []
