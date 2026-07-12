"""Tests for Streamlit chart data helpers."""

from __future__ import annotations

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from eletrocopilot.presentation.streamlit import (
    ChartRow,
    build_current_by_circuit_chart_data,
    build_load_type_distribution_chart_data,
    build_power_by_circuit_chart_data,
    build_power_by_environment_chart_data,
    build_residential_demo_input,
    execute_streamlit_mvp_flow,
    export_load_forecast_csv,
    export_streamlit_project_to_json,
    import_streamlit_project_from_json,
)

PROJECT_ROOT = Path(__file__).resolve().parents[3]
CHART_TITLES = {
    "**Potência por ambiente**",
    "**Distribuição por tipo de carga**",
    "**Corrente por circuito**",
    "**Potência por circuito**",
}


def test_power_by_environment_chart_data_matches_forecast_result() -> None:
    result = execute_streamlit_mvp_flow(build_residential_demo_input())

    rows = build_power_by_environment_chart_data(result)

    assert len(rows) == len(result.previsao_carga.ambientes)
    chart_values = _rows_by_label(rows, "Ambiente", "Potência total (VA)")
    forecast_values = {
        item.ambiente.nome: float(item.potencia_total.valor)
        for item in result.previsao_carga.ambientes
    }
    assert chart_values == forecast_values


def test_load_type_distribution_chart_data_matches_forecast_parcels() -> None:
    result = execute_streamlit_mvp_flow(build_residential_demo_input())

    rows = build_load_type_distribution_chart_data(result)

    chart_values = _rows_by_label(rows, "Tipo de carga", "Potência (VA)")
    expected_specific_loads = sum(
        float(item.potencia_cargas_especificas.valor)
        for item in result.previsao_carga.ambientes
        if item.potencia_cargas_especificas is not None
    )
    expected_lighting = sum(
        float(item.potencia_iluminacao.valor)
        for item in result.previsao_carga.ambientes
    )
    assert chart_values["Iluminação"] == pytest.approx(expected_lighting)
    assert chart_values["TUG"] == pytest.approx(
        sum(float(item.potencia_tug.valor) for item in result.previsao_carga.ambientes)
    )
    assert chart_values["TUE/equipamentos"] == pytest.approx(expected_specific_loads)


def test_current_by_circuit_chart_data_matches_current_results() -> None:
    result = execute_streamlit_mvp_flow(build_residential_demo_input())

    rows = build_current_by_circuit_chart_data(result)

    assert len(rows) == len(result.correntes_circuitos.circuitos)
    chart_values = _rows_by_label(rows, "Circuito", "Corrente (A)")
    current_values = {
        current.identificacao: float(current.corrente.valor)
        for current in result.correntes_circuitos.circuitos
    }
    assert chart_values == current_values


def test_power_by_circuit_chart_data_matches_suggested_circuits() -> None:
    result = execute_streamlit_mvp_flow(build_residential_demo_input())

    rows = build_power_by_circuit_chart_data(result)

    assert len(rows) == len(result.divisao_circuitos.circuitos)
    chart_values = _rows_by_label(rows, "Circuito", "Potência total (VA)")
    circuit_values = {
        circuit.identificacao: float(circuit.potencia_total.valor)
        for circuit in result.divisao_circuitos.circuitos
    }
    assert chart_values == circuit_values


def test_chart_data_do_not_include_reports_or_sensitive_terms() -> None:
    result = execute_streamlit_mvp_flow(build_residential_demo_input())
    rows = (
        build_power_by_environment_chart_data(result)
        + build_load_type_distribution_chart_data(result)
        + build_current_by_circuit_chart_data(result)
        + build_power_by_circuit_chart_data(result)
    )

    text = str(rows).lower()

    forbidden_terms = (
        "# memorial",
        "relatorio",
        "pdf",
        "norma",
        "senha",
        "token",
        "session_state",
        "marketplace",
        "fornecedor",
        "orcamento",
        "planta visual",
    )
    assert all(term not in text for term in forbidden_terms)


def test_streamlit_charts_appear_only_after_results() -> None:
    app = AppTest.from_file(str(PROJECT_ROOT / "streamlit_app.py"))
    app.run(timeout=10)

    assert CHART_TITLES.isdisjoint(_markdown_values(app))

    app = _click_button(app, "Carregar exemplo residencial")
    app = _click_button(app, "Gerar resultados do projeto")

    assert _markdown_values(app) >= CHART_TITLES
    assert app.exception == []


def test_json_and_csv_helpers_still_work_with_chart_phase() -> None:
    project_input = build_residential_demo_input()
    json_payload = export_streamlit_project_to_json(project_input)
    imported_project = import_streamlit_project_from_json(json_payload.encode("utf-8"))
    result = execute_streamlit_mvp_flow(imported_project)
    csv_payload = export_load_forecast_csv(result)

    assert imported_project == project_input
    assert csv_payload.startswith(b"\xef\xbb\xbf")
    assert b"Total do projeto" in csv_payload


def _rows_by_label(
    rows: list[ChartRow],
    label_column: str,
    value_column: str,
) -> dict[str, float]:
    values: dict[str, float] = {}
    for row in rows:
        label = row[label_column]
        value = row[value_column]
        assert isinstance(label, str)
        assert isinstance(value, float)
        values[label] = value
    return values


def _markdown_values(app: AppTest) -> set[str]:
    return {markdown.value for markdown in app.markdown}


def _click_button(app: AppTest, label: str) -> AppTest:
    for button in app.button:
        if button.label == label:
            return button.click().run(timeout=20)
    labels = [button.label for button in app.button]
    msg = f"Botao nao encontrado: {label}. Disponiveis: {labels}"
    raise AssertionError(msg)
