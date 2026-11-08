"""Expanded manual user journey tests for the Streamlit MVP."""

from __future__ import annotations

from decimal import Decimal

from streamlit_app_test_helpers import (
    add_environment,
    add_specific_load,
    assert_no_residual_edit_state,
    click_button,
    download_button_labels,
    environment_names,
    export_current_project_json,
    generate_results,
    import_uploaded_json,
    metric_value,
    restart_with_current_inputs,
    result,
    selectbox_options,
    set_number_input,
    set_selectbox,
    set_text_input,
    specific_load_count,
    specific_load_names,
    start_app,
    text_contains,
    upload_json,
)

EXPECTED_CSV_BUTTONS = {
    "baixar quadro de cargas csv",
    "baixar circuitos csv",
    "baixar correntes de referencia csv",
    "baixar materiais csv",
}


def test_manual_journey_keeps_inputs_results_json_csv_and_charts_consistent() -> None:
    app = start_app()

    app = set_text_input(app, "nome do projeto", "QA manual residencial")
    app = set_number_input(app, "tensao padrao (v)", 127.0)
    app = add_environment(app, "Sala", area_m2=12.0, perimeter_m=14.0)
    app = add_environment(app, "Cozinha", area_m2=9.0, perimeter_m=12.0)

    assert environment_names(app) == ("Sala", "Cozinha")
    assert selectbox_options(app, "ambiente da carga") == ("Sala", "Cozinha")
    assert metric_value(app, "cargas especificas cadastradas") == "0"

    app = add_specific_load(app, "Chuveiro", 5500.0, environment_index=0)
    app = add_specific_load(app, "Forno", 2200.0, environment_index=0)
    app = add_specific_load(
        app, "Secadora", 1800.0, voltage_v=127.0, environment_index=1
    )

    assert specific_load_names(app) == ("Chuveiro", "Forno", "Secadora")
    assert specific_load_count(app) == 3
    assert metric_value(app, "cargas especificas cadastradas") == "3"

    app = set_selectbox(app, "selecionar ambiente", 0)
    app = click_button(app, "editar ambiente selecionado")
    app = set_text_input(app, "nome do ambiente", "Sala integrada")
    app = click_button(app, "salvar alteracoes")

    assert environment_names(app) == ("Sala integrada", "Cozinha")
    assert_no_residual_edit_state(app)

    app = set_selectbox(app, "selecionar ambiente", 1)
    app = click_button(app, "editar ambiente selecionado")
    app = set_text_input(app, "nome do ambiente", "Cozinha nao salva")
    app = click_button(app, "cancelar edicao")

    assert environment_names(app) == ("Sala integrada", "Cozinha")
    assert_no_residual_edit_state(app)

    app = set_selectbox(app, "selecionar carga especifica/tue", 1)
    app = click_button(app, "editar carga selecionada")
    app = set_text_input(app, "nome da carga", "Forno revisado")
    app = set_number_input(app, "quantidade", 2)
    app = click_button(app, "salvar alteracoes")

    assert specific_load_names(app) == ("Chuveiro", "Forno revisado", "Secadora")
    assert specific_load_count(app) == 3
    app = restart_with_current_inputs(app)

    app = set_selectbox(app, "selecionar carga especifica/tue", 2)
    app = click_button(app, "editar carga selecionada")
    app = set_text_input(app, "nome da carga", "Secadora nao salva")
    app = click_button(app, "cancelar edicao")

    assert specific_load_names(app) == ("Chuveiro", "Forno revisado", "Secadora")
    assert_no_residual_edit_state(app)

    app = set_selectbox(app, "selecionar carga especifica/tue", 0)
    app = click_button(app, "remover carga selecionada")
    app = add_specific_load(
        app, "Micro-ondas", 1400.0, voltage_v=None, environment_index=1
    )

    assert specific_load_names(app) == ("Forno revisado", "Secadora", "Micro-ondas")
    assert specific_load_count(app) == 3

    app = generate_results(app)
    flow_result = result(app)

    assert flow_result.previsao_carga.potencia_total.valor > Decimal("0")
    assert flow_result.divisao_circuitos.circuitos
    assert flow_result.correntes_circuitos.circuitos
    assert text_contains(app, "visualizacoes preliminares")
    assert text_contains(app, "potencia aparente total prevista")
    assert text_contains(app, "corrente aparente ja calculada")
    assert download_button_labels(app) >= EXPECTED_CSV_BUTTONS
    assert text_contains(app, "condutores")

    exported_payload = export_current_project_json(app)
    before_environments = environment_names(app)
    before_loads = specific_load_names(app)

    app = upload_json(app, exported_payload, name="qa-manual.json")
    app = import_uploaded_json(app)

    assert environment_names(app) == before_environments
    assert specific_load_names(app) == before_loads
    assert specific_load_count(app) == 3

    app = generate_results(app)

    assert result(app).divisao_circuitos.circuitos
    assert result(app).correntes_circuitos.circuitos
    assert app.exception == []
