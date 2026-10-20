"""CSV export helpers for already-calculated Streamlit MVP results."""

from __future__ import annotations

import csv
from io import StringIO

from eletrocopilot.infrastructure.reports.formatting import format_report_sentence
from eletrocopilot.presentation.streamlit.flow import (
    StreamlitFlowResult,
    format_streamlit_area_m2,
    format_streamlit_current_a,
    format_streamlit_label,
    format_streamlit_length_m,
    format_streamlit_power_va,
    format_streamlit_reason,
    format_streamlit_voltage_v,
)

STREAMLIT_CSV_MIME_TYPE = "text/csv; charset=utf-8"
LOAD_FORECAST_CSV_FILE_NAME = "quadro-cargas.csv"
CIRCUITS_CSV_FILE_NAME = "circuitos.csv"
CURRENTS_CSV_FILE_NAME = "correntes.csv"
PRELIMINARY_MATERIALS_CSV_FILE_NAME = "materiais-preliminares.csv"

_CSV_FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r", "\n")

type CsvCell = object
type CsvRow = tuple[CsvCell, ...]


def export_load_forecast_csv(result: StreamlitFlowResult) -> bytes:
    """Export the already-calculated load forecast table as CSV bytes."""

    rows: list[CsvRow] = [
        (
            "Ambiente",
            "Tipo",
            "Area (m2)",
            "Perimetro (m)",
            "Iluminacao (VA)",
            "TUG (pontos)",
            "TUG (VA)",
            "TUE/equipamentos (VA)",
            "Total (VA)",
            "TUG minima (pontos)",
            "Origem dos pontos TUG",
            "Justificativa de analogia",
        )
    ]
    rows.extend(
        (
            item.ambiente.nome,
            format_streamlit_label(item.ambiente.tipo),
            format_streamlit_area_m2(item.ambiente.area_m2),
            format_streamlit_length_m(item.ambiente.perimetro_m),
            format_streamlit_power_va(item.potencia_iluminacao),
            str(item.quantidade_tug),
            format_streamlit_power_va(item.potencia_tug),
            (
                format_streamlit_power_va(item.potencia_cargas_especificas)
                if item.potencia_cargas_especificas is not None
                else "Nao declarada"
            ),
            format_streamlit_power_va(item.potencia_total),
            str(item.quantidade_minima_tug),
            item.origem_quantidade_tug,
            item.ambiente.justificativa_analogia or "Nao informada",
        )
        for item in result.previsao_carga.ambientes
    )
    rows.append(
        (
            "Total do projeto",
            "",
            "",
            "",
            "",
            "",
            "",
            "",
            format_streamlit_power_va(result.previsao_carga.potencia_total),
            "",
            "",
            "",
        )
    )
    return _write_csv(rows)


def export_circuits_csv(result: StreamlitFlowResult) -> bytes:
    """Export suggested logical circuits as CSV bytes without recalculating them."""

    rows: list[CsvRow] = [
        (
            "Circuito",
            "Tipo",
            "Ambientes",
            "Cargas",
            "Potencia total (VA)",
            "Justificativa tecnica",
        )
    ]
    rows.extend(
        (
            circuito.identificacao,
            format_streamlit_label(circuito.tipo),
            ", ".join(ambiente.nome for ambiente in circuito.ambientes),
            ", ".join(carga.nome for carga in circuito.cargas),
            format_streamlit_power_va(circuito.potencia_total),
            format_report_sentence(circuito.justificativa_tecnica),
        )
        for circuito in result.divisao_circuitos.circuitos
    )
    return _write_csv(rows)


def export_currents_csv(result: StreamlitFlowResult) -> bytes:
    """Export already-calculated circuit currents as CSV bytes."""

    rows: list[CsvRow] = [
        (
            "Circuito",
            "Tipo",
            "Potencia total (VA)",
            "Tensao (V)",
            "Corrente (A)",
            "Origem da tensao",
        )
    ]
    rows.extend(
        (
            current.identificacao,
            format_streamlit_label(current.tipo),
            format_streamlit_power_va(current.potencia_total),
            format_streamlit_voltage_v(current.tensao),
            format_streamlit_current_a(current.corrente),
            format_streamlit_reason(current.origem_tensao),
        )
        for current in result.correntes_circuitos.circuitos
    )
    return _write_csv(rows)


def export_preliminary_materials_csv(result: StreamlitFlowResult) -> bytes:
    """Export the structured preliminary material list as CSV bytes."""

    rows: list[CsvRow] = [
        (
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
        )
    ]
    material_list = result.lista_materiais
    rows.extend(
        (
            "Item preliminar",
            format_streamlit_label(item.tipo),
            item.descricao,
            str(item.quantidade),
            item.unidade,
            item.ambiente or "",
            item.circuito or "",
            format_streamlit_reason(item.origem),
            format_report_sentence(item.observacao or ""),
            "Nao",
        )
        for item in material_list.itens_preliminares
    )
    rows.extend(
        (
            "Condutores bloqueados",
            "Condutor pendente",
            f"Circuito {item.identificacao_circuito}",
            "",
            "",
            "",
            item.identificacao_circuito,
            format_streamlit_reason(item.motivo),
            format_report_sentence(item.mensagem),
            "Nao",
        )
        for item in material_list.observacoes_condutores
    )
    rows.extend(
        (
            "Item pendente",
            "Pendente",
            item.descricao,
            "",
            "",
            "",
            "",
            format_report_sentence(item.motivo),
            "",
            "Nao",
        )
        for item in material_list.itens_pendentes
    )
    return _write_csv(rows)


def _write_csv(rows: list[CsvRow]) -> bytes:
    output = StringIO(newline="")
    writer = csv.writer(output, delimiter=";", lineterminator="\n")
    writer.writerows(_neutralize_csv_row(row) for row in rows)
    return output.getvalue().encode("utf-8-sig")


def _neutralize_csv_row(row: CsvRow) -> CsvRow:
    return tuple(_neutralize_csv_cell(cell) for cell in row)


def _neutralize_csv_cell(value: CsvCell) -> CsvCell:
    if not isinstance(value, str) or not value:
        return value
    if value.startswith(_CSV_FORMULA_PREFIXES):
        return f"'{value}"
    return value
