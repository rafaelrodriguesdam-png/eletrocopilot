"""Tests for CSV exports exposed by the Streamlit MVP."""

from __future__ import annotations

import csv
from dataclasses import replace
from decimal import Decimal
from io import StringIO
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest
from streamlit.testing.v1.element_tree import DownloadButton

from eletrocopilot.domain.enums import TipoAmbiente, TipoCarga
from eletrocopilot.engineering.materials import (
    MaterialListItemType,
    PreliminaryMaterialItem,
)
from eletrocopilot.presentation.streamlit import (
    CIRCUITS_CSV_FILE_NAME,
    CURRENTS_CSV_FILE_NAME,
    LOAD_FORECAST_CSV_FILE_NAME,
    PRELIMINARY_MATERIALS_CSV_FILE_NAME,
    STREAMLIT_CSV_MIME_TYPE,
    StreamlitEnvironmentInput,
    StreamlitFlowResult,
    StreamlitLoadInput,
    StreamlitProjectInput,
    build_residential_demo_input,
    execute_streamlit_mvp_flow,
    export_circuits_csv,
    export_currents_csv,
    export_load_forecast_csv,
    export_preliminary_materials_csv,
)
from eletrocopilot.presentation.streamlit.csv_export import (
    _neutralize_csv_cell,
    _write_csv,
)

PROJECT_ROOT = Path(__file__).resolve().parents[3]
CSV_BUTTON_LABELS = {
    "Baixar quadro de cargas CSV",
    "Baixar circuitos CSV",
    "Baixar correntes de referência CSV",
    "Baixar materiais CSV",
}


def _demo_result() -> StreamlitFlowResult:
    return execute_streamlit_mvp_flow(build_residential_demo_input())


def _dangerous_result() -> StreamlitFlowResult:
    return execute_streamlit_mvp_flow(
        StreamlitProjectInput(
            nome="Projeto CSV",
            tensao_padrao_v=Decimal("127"),
            ambientes=(
                StreamlitEnvironmentInput(
                    nome="=Sala",
                    tipo=TipoAmbiente.SALA,
                    area_m2=Decimal("12"),
                    perimetro_m=Decimal("14"),
                    cargas=(
                        StreamlitLoadInput(
                            nome="+Forno",
                            tipo=TipoCarga.TUE,
                            potencia_va=Decimal("1200"),
                            quantidade=1,
                            tensao_v=Decimal("127"),
                        ),
                    ),
                ),
            ),
        )
    )


def _read_csv(payload: bytes) -> list[list[str]]:
    text = payload.decode("utf-8-sig")
    return list(csv.reader(StringIO(text), delimiter=";"))


def _csv_text(payload: bytes) -> str:
    return payload.decode("utf-8-sig").lower()


def test_csv_neutralizes_formula_prefix_equals() -> None:
    assert _neutralize_csv_cell("=1+1") == "'=1+1"


def test_csv_neutralizes_formula_prefix_plus() -> None:
    assert _neutralize_csv_cell("+SUM(1,1)") == "'+SUM(1,1)"


def test_csv_neutralizes_formula_prefix_minus() -> None:
    assert _neutralize_csv_cell("-comando") == "'-comando"


def test_csv_neutralizes_formula_prefix_at() -> None:
    assert _neutralize_csv_cell("@valor") == "'@valor"


@pytest.mark.parametrize(
    ("value", "expected"),
    (
        ("\tvalor", "'\tvalor"),
        ("\rvalor", "'\rvalor"),
        ("\nvalor", "'\nvalor"),
    ),
)
def test_csv_neutralizes_control_character_prefixes(
    value: str,
    expected: str,
) -> None:
    assert _neutralize_csv_cell(value) == expected


def test_csv_preserves_safe_text_empty_and_numeric_values() -> None:
    integer = 127
    decimal = Decimal("12.5")

    assert _neutralize_csv_cell("Sala") == "Sala"
    assert _neutralize_csv_cell("") == ""
    assert _neutralize_csv_cell(integer) == integer
    assert isinstance(_neutralize_csv_cell(integer), int)
    assert _neutralize_csv_cell(decimal) == decimal
    assert isinstance(_neutralize_csv_cell(decimal), Decimal)


def test_csv_does_not_double_prefix_existing_apostrophe() -> None:
    assert _neutralize_csv_cell("'=1+1") == "'=1+1"


def test_csv_neutralizes_all_cells_in_row_and_preserves_structure() -> None:
    rows = _read_csv(_write_csv([("=A", "+B", "-C", "@D", "Seguro")]))

    assert rows == [["'=A", "'+B", "'-C", "'@D", "Seguro"]]


def test_load_forecast_csv_has_header_and_demo_rows() -> None:
    result = _demo_result()

    rows = _read_csv(export_load_forecast_csv(result))

    assert rows[0] == [
        "Ambiente",
        "Tipo",
        "Área (m²)",
        "Perímetro (m)",
        "Iluminação (VA)",
        "TUG (pontos)",
        "TUG (VA)",
        "TUE/equipamentos (VA)",
        "Total (VA)",
        "TUG mínima (pontos)",
        "Origem dos pontos TUG",
        "Justificativa de analogia",
    ]
    assert any(row[0] == "Sala de estar" for row in rows)
    assert any(row[0] == "Cozinha" and bool(row[7]) for row in rows)
    assert rows[-1][0] == "Total do projeto"
    assert any(row[7] == "" for row in rows[1:-1])
    for row in rows[1:-1]:
        for index in range(2, 10):
            if row[index]:
                Decimal(row[index].replace(",", "."))
    assert sum(Decimal(row[8].replace(",", ".")) for row in rows[1:-1]) == Decimal(
        rows[-1][8].replace(",", ".")
    )


def test_circuits_csv_matches_suggested_circuits() -> None:
    result = _demo_result()

    rows = _read_csv(export_circuits_csv(result))

    assert rows[0] == [
        "Circuito",
        "Tipo",
        "Ambientes",
        "Cargas",
        "Potência total (VA)",
        "Justificativa técnica",
    ]
    exported_ids = {row[0] for row in rows[1:]}
    result_ids = {
        circuito.identificacao for circuito in result.divisao_circuitos.circuitos
    }
    assert exported_ids == result_ids
    assert any(row[0] == "CIR-TUG-GER-01" for row in rows)
    assert any(row[0] == "CIR-TUG-CS-01" for row in rows)
    assert not any(row[0] == "CIR-TUG-01" for row in rows)


def test_currents_csv_matches_calculated_currents() -> None:
    result = _demo_result()

    rows = _read_csv(export_currents_csv(result))

    assert rows[0] == [
        "Circuito",
        "Tipo",
        "Potência total (VA)",
        "Tensão (V)",
        "Corrente de referência (A)",
        "Origem da tensão",
    ]
    exported_ids = {row[0] for row in rows[1:]}
    result_ids = {
        current.identificacao for current in result.correntes_circuitos.circuitos
    }
    assert exported_ids == result_ids
    currents = {
        current.identificacao: current
        for current in result.correntes_circuitos.circuitos
    }
    for identifier, _, power, voltage, current, _ in rows[1:]:
        item = currents[identifier]
        assert Decimal(power.replace(",", ".")) == item.potencia_total.valor
        assert Decimal(voltage.replace(",", ".")) == item.tensao.valor
        assert Decimal(current.replace(",", ".")) == item.corrente.valor


def test_preliminary_materials_csv_uses_structured_material_list() -> None:
    result = _demo_result()

    rows = _read_csv(export_preliminary_materials_csv(result))

    assert rows[0] == [
        "Seção",
        "Tipo",
        "Descrição",
        "Quantidade",
        "Unidade",
        "Ambiente",
        "Circuito",
        "Origem ou motivo",
        "Observação",
        "Material final",
    ]
    sections = {row[0] for row in rows[1:]}
    assert {
        "Item preliminar",
        "Condutores bloqueados",
        "Item pendente",
    } <= sections
    assert any("Ponto de iluminação" in row for row in rows)
    assert all(row[-1] == "Não" for row in rows[1:])


def test_csv_exports_use_utf8_bom_and_semicolon_separator() -> None:
    payload = export_preliminary_materials_csv(_demo_result())
    text = payload.decode("utf-8-sig")

    assert payload.startswith(b"\xef\xbb\xbf")
    assert "Ponto de iluminação" in text
    assert ";" in text.splitlines()[0]


def test_load_forecast_csv_neutralizes_dangerous_environment_name() -> None:
    rows = _read_csv(export_load_forecast_csv(_dangerous_result()))

    assert any(row[0] == "'=Sala" for row in rows)
    assert all(row[0] != "=Sala" for row in rows)


def test_circuits_csv_neutralizes_dangerous_environment_and_load_names() -> None:
    rows = _read_csv(export_circuits_csv(_dangerous_result()))

    assert any(row[2] == "'=Sala" for row in rows)
    assert any(row[3].startswith("'+Forno") for row in rows)
    assert all(row[2] != "=Sala" for row in rows[1:])
    assert all(not row[3].startswith("+Forno") for row in rows[1:])


def test_preliminary_materials_csv_neutralizes_dangerous_text_fields() -> None:
    result = _dangerous_result()
    material_list = replace(
        result.lista_materiais,
        itens_preliminares=(
            PreliminaryMaterialItem(
                tipo=MaterialListItemType.CARGA_ESPECIFICA,
                descricao="=Descricao",
                quantidade=1,
                unidade="unidade",
                origem="carga_declarada",
                ambiente="@Ambiente",
                circuito="-Circuito",
                observacao="\tObservacao",
            ),
        ),
        observacoes_condutores=(),
        itens_pendentes=(),
    )
    dangerous_result = replace(result, lista_materiais=material_list)

    rows = _read_csv(export_preliminary_materials_csv(dangerous_result))

    assert rows[1][2] == "'=Descricao"
    assert rows[1][5] == "'@Ambiente"
    assert rows[1][6] == "'-Circuito"
    assert rows[1][8] == "'\tObservacao"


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


@pytest.mark.parametrize("page", ["overview", "reports"])
def test_csv_exports_give_long_labels_half_of_each_row(page: str) -> None:
    app = AppTest.from_file(str(PROJECT_ROOT / "streamlit_app.py")).run(timeout=20)
    app = _click_button(app, "Carregar exemplo residencial")
    app = _click_button(app, "Gerar resultados do projeto")
    app = app.switch_page(
        f"src/eletrocopilot/presentation/streamlit/pages/{page}.py"
    ).run(timeout=20)

    exports = next(
        expander
        for expander in app.expander
        if expander.label == "Exportar tabelas CSV"
    )
    rows = [
        child for child in exports.children.values() if child.type == "flex_container"
    ]
    assert [
        [
            button.label
            for button in row.get("download_button")
            if isinstance(button, DownloadButton)
        ]
        for row in rows
    ] == [
        ["Baixar quadro de cargas CSV", "Baixar circuitos CSV"],
        ["Baixar correntes de referência CSV", "Baixar materiais CSV"],
    ]
    assert app.exception == []
