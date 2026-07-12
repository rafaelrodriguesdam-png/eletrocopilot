"""Tests for CSV exports exposed by the Streamlit MVP."""

from __future__ import annotations

import csv
from io import StringIO
from pathlib import Path

from streamlit.testing.v1 import AppTest

from eletrocopilot.presentation.streamlit import (
    CIRCUITS_CSV_FILE_NAME,
    CURRENTS_CSV_FILE_NAME,
    LOAD_FORECAST_CSV_FILE_NAME,
    PRELIMINARY_MATERIALS_CSV_FILE_NAME,
    STREAMLIT_CSV_MIME_TYPE,
    StreamlitFlowResult,
    build_residential_demo_input,
    execute_streamlit_mvp_flow,
    export_circuits_csv,
    export_currents_csv,
    export_load_forecast_csv,
    export_preliminary_materials_csv,
)

PROJECT_ROOT = Path(__file__).resolve().parents[3]
CSV_BUTTON_LABELS = {
    "Baixar quadro de cargas CSV",
    "Baixar circuitos CSV",
    "Baixar correntes CSV",
    "Baixar materiais CSV",
}


def _demo_result() -> StreamlitFlowResult:
    return execute_streamlit_mvp_flow(build_residential_demo_input())


def _read_csv(payload: bytes) -> list[list[str]]:
    text = payload.decode("utf-8-sig")
    return list(csv.reader(StringIO(text), delimiter=";"))


def _csv_text(payload: bytes) -> str:
    return payload.decode("utf-8-sig").lower()


def test_load_forecast_csv_has_header_and_demo_rows() -> None:
    result = _demo_result()

    rows = _read_csv(export_load_forecast_csv(result))

    assert rows[0] == [
        "Ambiente",
        "Tipo",
        "Area (m2)",
        "Perimetro (m)",
        "Iluminacao (VA)",
        "TUG (pontos)",
        "TUG (VA)",
        "TUE/equipamentos (VA)",
        "Total (VA)",
    ]
    assert any(row[0] == "Sala de estar" for row in rows)
    assert any(row[0] == "Cozinha" and row[7] != "Nao declarada" for row in rows)
    assert rows[-1][0] == "Total do projeto"


def test_circuits_csv_matches_suggested_circuits() -> None:
    result = _demo_result()

    rows = _read_csv(export_circuits_csv(result))

    assert rows[0] == [
        "Circuito",
        "Tipo",
        "Ambientes",
        "Cargas",
        "Potencia total (VA)",
        "Justificativa tecnica",
    ]
    exported_ids = {row[0] for row in rows[1:]}
    result_ids = {
        circuito.identificacao for circuito in result.divisao_circuitos.circuitos
    }
    assert exported_ids == result_ids
    assert any(row[0] == "CIR-TUG-01" for row in rows)


def test_currents_csv_matches_calculated_currents() -> None:
    result = _demo_result()

    rows = _read_csv(export_currents_csv(result))

    assert rows[0] == [
        "Circuito",
        "Tipo",
        "Potencia total (VA)",
        "Tensao (V)",
        "Corrente (A)",
        "Origem da tensao",
    ]
    exported_ids = {row[0] for row in rows[1:]}
    result_ids = {
        current.identificacao for current in result.correntes_circuitos.circuitos
    }
    assert exported_ids == result_ids
    assert all(row[4].endswith(" A") for row in rows[1:])


def test_preliminary_materials_csv_uses_structured_material_list() -> None:
    result = _demo_result()

    rows = _read_csv(export_preliminary_materials_csv(result))

    assert rows[0] == [
        "Secao",
        "Tipo",
        "Descricao",
        "Quantidade",
        "Unidade",
        "Ambiente",
        "Circuito",
        "Origem ou motivo",
        "Observacao",
        "Material final",
    ]
    sections = {row[0] for row in rows[1:]}
    assert {
        "Item preliminar",
        "Condutores bloqueados",
        "Item pendente",
    } <= sections
    assert any("Ponto de iluminação" in row for row in rows)
    assert all(row[-1] == "Nao" for row in rows[1:])


def test_csv_exports_use_utf8_bom_and_semicolon_separator() -> None:
    payload = export_preliminary_materials_csv(_demo_result())
    text = payload.decode("utf-8-sig")

    assert payload.startswith(b"\xef\xbb\xbf")
    assert "Ponto de iluminação" in text
    assert ";" in text.splitlines()[0]


def test_csv_exports_do_not_include_rendered_reports_or_sensitive_terms() -> None:
    result = _demo_result()
    exports = (
        export_load_forecast_csv(result),
        export_circuits_csv(result),
        export_currents_csv(result),
        export_preliminary_materials_csv(result),
    )
    text = "\n".join(_csv_text(payload) for payload in exports)

    forbidden_terms = (
        "# memorial",
        "# pacote",
        "relatorio consolidado",
        "pdf",
        "senha",
        "token",
        "tabela normativa",
        "session_state",
        "marketplace",
        "fornecedor",
        "orcamento",
        "planta visual",
        "lista definitiva",
    )
    assert all(term not in text for term in forbidden_terms)


def test_csv_constants_use_expected_files_and_mime_type() -> None:
    assert LOAD_FORECAST_CSV_FILE_NAME == "quadro-cargas.csv"
    assert CIRCUITS_CSV_FILE_NAME == "circuitos.csv"
    assert CURRENTS_CSV_FILE_NAME == "correntes.csv"
    assert PRELIMINARY_MATERIALS_CSV_FILE_NAME == "materiais-preliminares.csv"
    assert STREAMLIT_CSV_MIME_TYPE == "text/csv; charset=utf-8"


def test_csv_download_buttons_appear_only_after_results() -> None:
    app = AppTest.from_file(str(PROJECT_ROOT / "streamlit_app.py"))
    app.run(timeout=10)

    assert CSV_BUTTON_LABELS.isdisjoint(
        {button.label for button in app.download_button}
    )

    app = _click_button(app, "Carregar exemplo residencial")
    app = _click_button(app, "Gerar resultados do projeto")

    assert {button.label for button in app.download_button} >= CSV_BUTTON_LABELS
    assert app.exception == []


def _click_button(app: AppTest, label: str) -> AppTest:
    for button in app.button:
        if button.label == label:
            return button.click().run(timeout=20)
    labels = [button.label for button in app.button]
    msg = f"Botao nao encontrado: {label}. Disponiveis: {labels}"
    raise AssertionError(msg)
