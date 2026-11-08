"""Regression tests for Streamlit result freshness and empty states."""

from __future__ import annotations

from streamlit.testing.v1 import AppTest
from streamlit_app_test_helpers import (
    RESULT_STATE_KEY,
    add_environment,
    add_specific_load,
    click_button,
    download_button_labels,
    environment_names,
    export_current_project_json,
    generated_signature,
    import_uploaded_json,
    label_key,
    metric_value,
    result,
    set_number_input,
    set_selectbox,
    set_text_input,
    specific_load_count,
    specific_load_names,
    start_app,
    text_contains,
    upload_json,
)

CSV_BUTTONS = {
    "baixar quadro de cargas csv",
    "baixar circuitos csv",
    "baixar correntes de referencia csv",
    "baixar materiais csv",
}


def test_initial_summary_and_empty_output_states_are_visible() -> None:
    app = start_app()

    assert metric_value(app, "ambientes") == "0"
    assert metric_value(app, "cargas especificas/tues") == "0"
    assert label_key(metric_value(app, "resultados")) == "nao gerados"
    assert text_contains(app, "comece cadastrando o primeiro ambiente")
    assert text_contains(app, "nenhum ambiente cadastrado")
    assert text_contains(app, "os resultados ainda nao foram gerados")
    assert text_contains(app, "os graficos ficam disponiveis")
    assert text_contains(app, "as exportacoes csv ficam disponiveis")
    assert app.exception == []


def test_generated_results_become_stale_after_project_input_changes() -> None:
    app = _generated_simple_app()

    assert label_key(metric_value(app, "resultados")) == "atualizados"
    assert generated_signature(app) is not None
    assert download_button_labels(app) >= CSV_BUTTONS

    app = set_text_input(app, "nome do projeto", "Projeto alterado")

    assert label_key(metric_value(app, "resultados")) == "desatualizados"
    assert text_contains(app, "dados do projeto foram alterados")
    assert text_contains(app, "gere os resultados novamente")
    assert text_contains(app, "ficam ocultos ate uma nova geracao")
    assert not (download_button_labels(app) & CSV_BUTTONS)
    assert "exportar projeto json" in download_button_labels(app)

    app = click_button(app, "gerar resultados do projeto")

    assert label_key(metric_value(app, "resultados")) == "atualizados"
    assert download_button_labels(app) >= CSV_BUTTONS
    assert app.exception == []


def test_voltage_and_conductor_criteria_changes_mark_results_stale() -> None:
    app = _generated_simple_app()

    app = set_number_input(app, "tensao padrao (v)", 220.0)

    assert label_key(metric_value(app, "resultados")) == "desatualizados"

    app = click_button(app, "gerar resultados do projeto")
    app = set_number_input(app, "temperatura ambiente (c)", 35.0)

    assert label_key(metric_value(app, "resultados")) == "desatualizados"
    assert app.exception == []


def test_environment_and_specific_load_changes_mark_results_stale() -> None:
    app = _generated_simple_app()

    app = add_environment(app, "Quarto")

    assert label_key(metric_value(app, "resultados")) == "desatualizados"

    app = click_button(app, "gerar resultados do projeto")
    app = add_specific_load(app, "Forno", 2200.0)

    assert label_key(metric_value(app, "resultados")) == "desatualizados"
    assert specific_load_names(app) == ("Chuveiro", "Forno")
    assert specific_load_count(app) == 2
    assert app.exception == []


def test_environment_edit_after_generation_marks_results_stale_and_recovers() -> None:
    app = _generated_two_environment_app()

    _assert_updated_with_outputs(app)

    app = set_selectbox(app, "selecionar ambiente", 0)
    app = click_button(app, "editar ambiente selecionado")
    app = set_text_input(app, "nome do ambiente", "Sala revisada")
    app = click_button(app, "salvar alteracoes")

    assert environment_names(app) == ("Sala revisada", "Cozinha")
    _assert_stale_with_blocked_outputs(app)

    app = click_button(app, "gerar resultados do projeto")

    _assert_updated_with_outputs(app)
    assert app.exception == []


def test_environment_removal_after_generation_marks_results_stale() -> None:
    app = _generated_two_environment_app()

    app = set_selectbox(app, "selecionar ambiente", 0)
    app = click_button(app, "remover ambiente selecionado")

    assert environment_names(app) == ("Cozinha",)
    assert specific_load_names(app) == ("Forno",)
    _assert_stale_with_blocked_outputs(app)
    assert app.exception == []


def test_specific_load_edit_after_generation_marks_stale_without_duplication() -> None:
    app = _generated_app_with_three_loads()

    _assert_updated_with_outputs(app)

    app = set_selectbox(app, "selecionar carga especifica/tue", 1)
    app = click_button(app, "editar carga selecionada")
    app = set_text_input(app, "nome da carga", "Forno revisado")
    app = set_number_input(app, "potencia aparente unitaria (va)", 2500.0)
    app = click_button(app, "salvar alteracoes")

    assert specific_load_names(app) == ("Chuveiro", "Forno revisado", "Secadora")
    assert specific_load_count(app) == 3
    _assert_stale_with_blocked_outputs(app)
    assert app.exception == []


def test_specific_load_removal_after_generation_marks_stale_and_updates_count() -> None:
    app = _generated_app_with_three_loads()

    app = set_selectbox(app, "selecionar carga especifica/tue", 1)
    app = click_button(app, "remover carga selecionada")

    assert specific_load_names(app) == ("Chuveiro", "Secadora")
    assert specific_load_count(app) == 2
    assert metric_value(app, "cargas especificas cadastradas") == "2"
    _assert_stale_with_blocked_outputs(app)
    assert app.exception == []


def test_opening_and_cancelling_edit_mode_do_not_mark_results_stale() -> None:
    app = _generated_simple_app()

    app = click_button(app, "editar ambiente selecionado")

    assert label_key(metric_value(app, "resultados")) == "atualizados"

    app = click_button(app, "cancelar edicao")

    assert label_key(metric_value(app, "resultados")) == "atualizados"
    assert app.exception == []


def test_invalid_environment_submit_does_not_invalidate_current_results() -> None:
    app = _generated_simple_app()

    app = set_text_input(app, "nome do ambiente", "   ")
    app = set_number_input(app, "area (m2)", 0.0)
    app = click_button(app, "adicionar ambiente")

    assert text_contains(app, "revise os dados informados antes de continuar")
    assert label_key(metric_value(app, "resultados")) == "atualizados"
    assert app.exception == []


def test_json_import_and_demo_load_clear_results_but_invalid_json_preserves_them() -> (
    None
):
    app = _generated_simple_app()
    signature_before_error = generated_signature(app)

    app = upload_json(app, '{"schema_version": "invalida"}', name="invalido.json")
    app = import_uploaded_json(app)

    assert text_contains(app, "revise os dados informados antes de continuar")
    assert app.session_state[RESULT_STATE_KEY] is result(app)
    assert generated_signature(app) == signature_before_error
    assert label_key(metric_value(app, "resultados")) == "atualizados"

    app = click_button(app, "carregar exemplo residencial")
    app = click_button(app, "confirmar carregamento")

    assert RESULT_STATE_KEY not in app.session_state
    assert generated_signature(app) is None
    assert label_key(metric_value(app, "resultados")) == "nao gerados"
    assert text_contains(app, "exemplo residencial carregado")
    assert app.exception == []


def test_valid_json_import_after_generation_clears_result_and_signature() -> None:
    source_app = start_app()
    source_app = set_text_input(source_app, "nome do projeto", "Projeto importado")
    source_app = add_environment(source_app, "Quarto importado")
    source_app = add_specific_load(source_app, "Ar-condicionado", 1800.0)
    payload = export_current_project_json(source_app)

    app = _generated_simple_app()

    _assert_updated_with_outputs(app)

    app = upload_json(app, payload, name="valido-pos-geracao.json")
    app = import_uploaded_json(app)

    assert environment_names(app) == ("Sala",)
    assert RESULT_STATE_KEY in app.session_state
    app = click_button(app, "confirmar substituicao")

    assert environment_names(app) == ("Quarto importado",)
    assert specific_load_names(app) == ("Ar-condicionado",)
    assert RESULT_STATE_KEY not in app.session_state
    assert generated_signature(app) is None
    _assert_not_generated_with_outputs_blocked(app)
    assert "exportar projeto json" in download_button_labels(app)

    app = click_button(app, "gerar resultados do projeto")

    _assert_updated_with_outputs(app)
    assert app.exception == []


def test_demo_cancel_preserves_generated_result_state() -> None:
    app = _generated_simple_app()
    signature_before_cancel = generated_signature(app)

    app = click_button(app, "carregar exemplo residencial")
    app = click_button(app, "cancelar")

    assert RESULT_STATE_KEY in app.session_state
    assert generated_signature(app) == signature_before_cancel
    assert label_key(metric_value(app, "resultados")) == "atualizados"
    assert app.exception == []


def _generated_simple_app() -> AppTest:
    app = start_app()
    app = add_environment(app, "Sala")
    app = add_specific_load(app, "Chuveiro", 5500.0)
    return click_button(app, "gerar resultados do projeto")


def _generated_two_environment_app() -> AppTest:
    app = start_app()
    app = add_environment(app, "Sala")
    app = add_environment(app, "Cozinha")
    app = add_specific_load(app, "Chuveiro", 5500.0, environment_index=0)
    app = add_specific_load(app, "Forno", 2200.0, environment_index=1)
    return click_button(app, "gerar resultados do projeto")


def _generated_app_with_three_loads() -> AppTest:
    app = start_app()
    app = add_environment(app, "Cozinha")
    app = add_specific_load(app, "Chuveiro", 5500.0)
    app = add_specific_load(app, "Forno", 2200.0)
    app = add_specific_load(app, "Secadora", 1800.0)
    return click_button(app, "gerar resultados do projeto")


def _assert_updated_with_outputs(app: AppTest) -> None:
    assert label_key(metric_value(app, "resultados")) == "atualizados"
    assert generated_signature(app) is not None
    assert download_button_labels(app) >= CSV_BUTTONS
    assert text_contains(app, "visualizacoes preliminares")


def _assert_stale_with_blocked_outputs(app: AppTest) -> None:
    assert label_key(metric_value(app, "resultados")) == "desatualizados"
    assert text_contains(app, "dados do projeto foram alterados")
    assert text_contains(app, "ficam ocultos ate uma nova geracao")
    _assert_derived_outputs_blocked(app)


def _assert_not_generated_with_outputs_blocked(app: AppTest) -> None:
    assert label_key(metric_value(app, "resultados")) == "nao gerados"
    assert text_contains(app, "os resultados ainda nao foram gerados")
    _assert_derived_outputs_blocked(app)


def _assert_derived_outputs_blocked(app: AppTest) -> None:
    assert not (download_button_labels(app) & CSV_BUTTONS)
    assert not text_contains(app, "visualizacoes preliminares geradas")
    assert not text_contains(app, "memorial descritivo e de calculo preliminar")
    assert not text_contains(
        app,
        "levantamento preliminar de pontos, cargas e circuitos",
    )
    assert not text_contains(app, "relatorio preliminar do projeto eletrico")
