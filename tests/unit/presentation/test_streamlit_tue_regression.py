"""Regression tests for adding specific loads/TUEs in the Streamlit MVP."""

from __future__ import annotations

from collections.abc import Iterable
from decimal import Decimal
from pathlib import Path
from typing import Protocol, cast
from unicodedata import normalize

from streamlit.testing.v1 import AppTest

from eletrocopilot.presentation.streamlit import (
    StreamlitEnvironmentInput,
    StreamlitFlowResult,
    StreamlitProjectInput,
    build_load_type_distribution_chart_data,
    build_power_by_environment_chart_data,
    build_residential_demo_input,
    execute_streamlit_mvp_flow,
    export_circuits_csv,
    export_load_forecast_csv,
    export_streamlit_project_to_json,
    import_streamlit_project_from_json,
)

PROJECT_ROOT = Path(__file__).resolve().parents[3]
ENVIRONMENTS_STATE_KEY = "eletrocopilot_streamlit_environments"
RESULT_STATE_KEY = "eletrocopilot_streamlit_result"
PROJECT_NAME_STATE_KEY = "eletrocopilot_streamlit_project_name"
PROJECT_VOLTAGE_STATE_KEY = "eletrocopilot_streamlit_project_voltage"
CHART_TITLES = {
    "**Potência por ambiente**",
    "**Distribuição por tipo de carga**",
    "**Corrente por circuito**",
    "**Potência por circuito**",
}
CSV_BUTTON_LABELS = {
    "baixar quadro de cargas csv",
    "baixar circuitos csv",
    "baixar correntes de referencia csv",
    "baixar materiais csv",
}


class LabeledElement(Protocol):
    """Minimal protocol for AppTest elements used by label helpers."""

    label: str


def test_streamlit_app_adds_one_two_and_three_tues_without_new_environment() -> None:
    """Reproduce and protect the manual bug: TUEs must append to an existing room."""

    app = _start_app()

    assert "informar tensao da carga" not in _label_keys(app.checkbox)
    assert set(_label_keys(app.button)) >= {
        "adicionar ambiente",
        "gerar resultados do projeto",
    }

    app = _click_button(app, "adicionar ambiente")

    assert len(_environments(app)) == 1
    assert _specific_load_count(app) == 0
    assert _metric_value(app, "cargas especificas cadastradas") == "0"

    app = _add_specific_load(app, "Chuveiro", 5500.0)

    assert len(_environments(app)) == 1
    assert _specific_load_names(app) == ("Chuveiro",)
    assert _metric_value(app, "cargas especificas cadastradas") == "1"

    app = _add_specific_load(app, "Forno", 2200.0)

    assert len(_environments(app)) == 1
    assert _specific_load_names(app) == ("Chuveiro", "Forno")
    assert _metric_value(app, "cargas especificas cadastradas") == "2"

    app = _add_specific_load(app, "Secadora", 1800.0, voltage=127.0)

    assert len(_environments(app)) == 1
    assert _specific_load_names(app) == ("Chuveiro", "Forno", "Secadora")
    assert _metric_value(app, "cargas especificas cadastradas") == "3"
    assert _specific_load_selector_options(app) == (
        "Sala - Chuveiro",
        "Sala - Forno",
        "Sala - Secadora",
    )
    assert app.exception == []


def test_streamlit_app_edits_selected_tue_without_duplication() -> None:
    app = _app_with_three_specific_loads()

    app = _set_selectbox(app, "selecionar carga especifica/tue", 1)
    app = _click_button(app, "editar carga selecionada")
    app = _set_text_input(app, "nome da carga", "Forno revisado")
    app = _click_button(app, "salvar alteracoes")

    assert _specific_load_names(app) == ("Chuveiro", "Forno revisado", "Secadora")
    assert _specific_load_count(app) == 3
    assert app.exception == []


def test_streamlit_new_environment_is_available_and_selected_for_loads() -> None:
    app = _app_with_default_environment()

    app = _set_text_input(app, "nome do ambiente", "Quarto")
    app = _click_button(app, "adicionar ambiente")

    assert tuple(environment.nome for environment in _environments(app)) == (
        "Sala",
        "Quarto",
    )
    assert _load_environment_options(app) == ("Sala", "Quarto")
    assert _selectbox_value(app, "ambiente da carga") == 1

    app = _add_specific_load(app, "Ar-condicionado", 1200.0, voltage=220.0)

    assert _environments(app)[0].cargas == ()
    assert _environments(app)[1].cargas[0].nome == "Ar-condicionado"
    assert _specific_load_names(app) == ("Ar-condicionado",)
    assert app.exception == []


def test_streamlit_app_cancels_tue_edit_without_changing_data() -> None:
    app = _app_with_three_specific_loads()

    app = _set_selectbox(app, "selecionar carga especifica/tue", 2)
    app = _click_button(app, "editar carga selecionada")
    app = _set_text_input(app, "nome da carga", "Secadora nao salva")
    app = _click_button(app, "cancelar edicao")

    assert _specific_load_names(app) == ("Chuveiro", "Forno", "Secadora")
    assert _specific_load_count(app) == 3
    assert app.exception == []


def test_streamlit_app_removes_tue_and_adds_another_after_removal() -> None:
    app = _app_with_three_specific_loads()

    app = _set_selectbox(app, "selecionar carga especifica/tue", 1)
    app = _click_button(app, "remover carga selecionada")

    assert _specific_load_names(app) == ("Chuveiro", "Secadora")
    assert _specific_load_count(app) == 2
    assert _metric_value(app, "cargas especificas cadastradas") == "2"

    app = _add_specific_load(app, "Micro-ondas", 1400.0, voltage=127.0)

    assert _specific_load_names(app) == ("Chuveiro", "Secadora", "Micro-ondas")
    assert _specific_load_count(app) == 3
    assert _metric_value(app, "cargas especificas cadastradas") == "3"
    assert app.exception == []


def test_streamlit_multiple_tues_generate_results_charts_csv_and_json() -> None:
    app = _app_with_three_specific_loads()

    app = _click_button(app, "gerar resultados do projeto")

    result = cast(StreamlitFlowResult, app.session_state[RESULT_STATE_KEY])
    markdown = _markdown_values(app)
    download_labels = {_label_key(button.label) for button in app.download_button}

    assert result.previsao_carga.potencia_total.valor > Decimal("0")
    assert any(
        item.potencia_cargas_especificas is not None
        and item.potencia_cargas_especificas.valor == Decimal("9500.0")
        for item in result.previsao_carga.ambientes
    )
    assert markdown >= CHART_TITLES
    assert download_labels >= CSV_BUTTON_LABELS

    project_input = _project_input_from_app(app)
    payload = export_streamlit_project_to_json(project_input)
    imported_project = import_streamlit_project_from_json(payload.encode("utf-8"))

    assert _project_specific_load_names(imported_project) == (
        "Chuveiro",
        "Forno",
        "Secadora",
    )

    imported_result = execute_streamlit_mvp_flow(imported_project)
    assert export_load_forecast_csv(imported_result).startswith(b"\xef\xbb\xbf")
    assert b"Total do projeto" in export_load_forecast_csv(imported_result)
    assert b"CIR-" in export_circuits_csv(imported_result)
    assert build_power_by_environment_chart_data(imported_result)
    assert any(
        row["Tipo de carga"] == "TUE/equipamentos"
        for row in build_load_type_distribution_chart_data(imported_result)
    )
    assert app.exception == []


def test_streamlit_demo_continues_to_generate_results_after_tue_fix() -> None:
    app = _start_app()

    app = _click_button(app, "carregar exemplo residencial")
    app = _click_button(app, "gerar resultados do projeto")

    assert len(_environments(app)) >= 5
    assert _specific_load_count(app) >= 1
    result = cast(StreamlitFlowResult, app.session_state[RESULT_STATE_KEY])
    assert result.divisao_circuitos.circuitos
    assert app.exception == []


def test_streamlit_environment_add_and_remove_still_work_with_tue_flow() -> None:
    app = _app_with_default_environment()

    app = _set_text_input(app, "nome do ambiente", "Quarto")
    app = _click_button(app, "adicionar ambiente")

    assert tuple(environment.nome for environment in _environments(app)) == (
        "Sala",
        "Quarto",
    )

    app = _set_selectbox(app, "ambiente da carga", 0)
    app = _add_specific_load(app, "Forno", 2200.0)
    app = _set_selectbox(app, "selecionar ambiente", 0)
    app = _click_button(app, "remover ambiente selecionado")

    assert tuple(environment.nome for environment in _environments(app)) == ("Quarto",)
    assert _specific_load_count(app) == 0
    assert app.exception == []


def test_residential_demo_json_round_trip_preserves_specific_loads() -> None:
    demo = build_residential_demo_input()
    payload = export_streamlit_project_to_json(demo)

    imported = import_streamlit_project_from_json(payload)

    assert imported == demo
    assert _project_specific_load_names(imported)


def _start_app() -> AppTest:
    app = AppTest.from_file(str(PROJECT_ROOT / "streamlit_app.py"))
    return app.run(timeout=20)


def _app_with_default_environment() -> AppTest:
    return _click_button(_start_app(), "adicionar ambiente")


def _app_with_three_specific_loads() -> AppTest:
    app = _app_with_default_environment()
    app = _add_specific_load(app, "Chuveiro", 5500.0)
    app = _add_specific_load(app, "Forno", 2200.0)
    return _add_specific_load(app, "Secadora", 1800.0, voltage=127.0)


def _add_specific_load(
    app: AppTest,
    name: str,
    power_va: float,
    *,
    voltage: float = 220.0,
) -> AppTest:
    app = _set_text_input(app, "nome da carga", name)
    app = _set_number_input(app, "potencia aparente unitaria (va)", power_va)
    app = _set_number_input(app, "quantidade", 1)
    app = _set_number_input(app, "tensao da carga (v)", voltage)
    return _click_button(app, "adicionar carga especifica")


def _environments(app: AppTest) -> list[StreamlitEnvironmentInput]:
    return cast(
        list[StreamlitEnvironmentInput],
        app.session_state[ENVIRONMENTS_STATE_KEY],
    )


def _project_input_from_app(app: AppTest) -> StreamlitProjectInput:
    return StreamlitProjectInput(
        nome=cast(str, app.session_state[PROJECT_NAME_STATE_KEY]),
        tensao_padrao_v=Decimal(str(app.session_state[PROJECT_VOLTAGE_STATE_KEY])),
        ambientes=tuple(_environments(app)),
    )


def _specific_load_count(app: AppTest) -> int:
    return sum(len(environment.cargas) for environment in _environments(app))


def _specific_load_names(app: AppTest) -> tuple[str, ...]:
    return tuple(
        load.nome for environment in _environments(app) for load in environment.cargas
    )


def _project_specific_load_names(project: StreamlitProjectInput) -> tuple[str, ...]:
    return tuple(
        load.nome for environment in project.ambientes for load in environment.cargas
    )


def _specific_load_selector_options(app: AppTest) -> tuple[str, ...]:
    selector = _last_element_by_label(app.selectbox, "selecionar carga especifica/tue")
    return tuple(str(option) for option in selector.options)


def _load_environment_options(app: AppTest) -> tuple[str, ...]:
    selector = _last_element_by_label(app.selectbox, "ambiente da carga")
    return tuple(str(option) for option in selector.options)


def _selectbox_value(app: AppTest, label_key: str) -> int:
    selectbox = _last_element_by_label(app.selectbox, label_key)
    return cast(int, selectbox.value)


def _metric_value(app: AppTest, label_key: str) -> str:
    metric = _last_element_by_label(app.metric, label_key)
    return str(metric.value)


def _markdown_values(app: AppTest) -> set[str]:
    return {markdown.value for markdown in app.markdown}


def _click_button(app: AppTest, label_key: str) -> AppTest:
    button = _last_element_by_label(app.button, label_key)
    return button.click().run(timeout=20)


def _set_text_input(app: AppTest, label_key: str, value: str) -> AppTest:
    text_input = _last_element_by_label(app.text_input, label_key)
    # Form values are submitted together, as in the browser.
    text_input.set_value(value)
    return app if text_input.form_id else text_input.run(timeout=20)


def _set_number_input(app: AppTest, label_key: str, value: int | float) -> AppTest:
    number_input = _last_element_by_label(app.number_input, label_key)
    # Form values are submitted together, as in the browser.
    number_input.set_value(value)
    return app if number_input.form_id else number_input.run(timeout=20)


def _set_selectbox(app: AppTest, label_key: str, value: int) -> AppTest:
    selectbox = _last_element_by_label(app.selectbox, label_key)
    # Form values are submitted together, as in the browser.
    selectbox.set_value(value)
    return app if selectbox.form_id else selectbox.run(timeout=20)


def _last_element_by_label[T: LabeledElement](
    elements: Iterable[T],
    label_key: str,
) -> T:
    elements_list = list(elements)
    # AppTest can keep stale elements in the tree immediately after st.rerun.
    # The last matching element represents the latest rendered widget.
    matches = [
        element for element in elements_list if _label_key(element.label) == label_key
    ]
    if not matches:
        available = [
            _label_key(element.label)
            for element in elements_list
            if hasattr(element, "label")
        ]
        msg = f"Elemento nao encontrado: {label_key}. Disponiveis: {available}"
        raise AssertionError(msg)
    return matches[-1]


def _label_key(label: str) -> str:
    return normalize("NFKD", label).encode("ascii", "ignore").decode("ascii").casefold()


def _label_keys(elements: Iterable[LabeledElement]) -> tuple[str, ...]:
    return tuple(_label_key(element.label) for element in elements)
