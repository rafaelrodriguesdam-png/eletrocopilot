"""Expanded demonstration-mode journey tests for the Streamlit MVP."""

from __future__ import annotations

from streamlit_app_test_helpers import (
    add_environment,
    click_button,
    demo_confirmation_pending,
    download_button_labels,
    environment_names,
    environments,
    generate_results,
    result,
    set_text_input,
    specific_load_count,
    start_app,
    text_contains,
)

EXPECTED_CSV_BUTTONS = {
    "baixar quadro de cargas csv",
    "baixar circuitos csv",
    "baixar correntes de referencia csv",
    "baixar materiais csv",
}


def test_demo_journey_requires_explicit_results_and_handles_replacement() -> None:
    app = start_app()

    assert environments(app) == []
    assert not demo_confirmation_pending(app)
    assert "_RESULT_STATE_KEY" not in str(app.session_state)

    app = click_button(app, "carregar exemplo residencial")

    loaded_names = environment_names(app)
    assert len(loaded_names) >= 5
    assert specific_load_count(app) >= 1
    assert not demo_confirmation_pending(app)
    assert "eletrocopilot_streamlit_result" not in app.session_state
    assert text_contains(app, "exemplo residencial carregado")

    app = generate_results(app)

    assert result(app).divisao_circuitos.circuitos
    assert text_contains(app, "visualizacoes preliminares")
    assert text_contains(app, "corrente aparente ja calculada")
    assert download_button_labels(app) >= EXPECTED_CSV_BUTTONS

    app = set_text_input(app, "nome do projeto", "Demo editada")
    app = click_button(app, "carregar exemplo residencial")

    assert demo_confirmation_pending(app)
    assert environment_names(app) == loaded_names
    assert text_contains(app, "confirme para substituir")

    app = click_button(app, "cancelar")

    assert not demo_confirmation_pending(app)
    assert environment_names(app) == loaded_names

    app = click_button(app, "carregar exemplo residencial")
    app = click_button(app, "confirmar carregamento")

    assert not demo_confirmation_pending(app)
    assert len(environment_names(app)) >= 5
    assert "eletrocopilot_streamlit_result" not in app.session_state
    assert text_contains(app, "exemplo residencial carregado")

    app = generate_results(app)

    assert result(app).previsao_carga.ambientes
    assert app.exception == []


def test_manual_project_cancelled_demo_replacement_preserves_inputs() -> None:
    app = start_app()

    app = add_environment(app, "Sala manual")
    app = click_button(app, "carregar exemplo residencial")

    assert demo_confirmation_pending(app)

    app = click_button(app, "cancelar")

    assert not demo_confirmation_pending(app)
    assert environment_names(app) == ("Sala manual",)
    assert app.exception == []
