"""CSV export helpers for already-calculated Streamlit MVP results."""

from __future__ import annotations

import csv
from decimal import Decimal
from io import StringIO

from eletrocopilot.infrastructure.reports.formatting import format_report_sentence
from eletrocopilot.presentation.streamlit.flow import (
    StreamlitFlowResult,
    format_streamlit_label,
    format_streamlit_reason,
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
        )
    ]
    rows.extend(
        (
            item.ambiente.nome,
            format_streamlit_label(item.ambiente.tipo),
            item.ambiente.area_m2.valor,
            (
                item.ambiente.perimetro_m.valor
                if item.ambiente.perimetro_m is not None
                else None
            ),
            item.potencia_iluminacao.valor,
            item.quantidade_tug,
            item.potencia_tug.valor,
            (
                item.potencia_cargas_especificas.valor
                if item.potencia_cargas_especificas is not None
                else None
            ),
            item.potencia_total.valor,
            item.quantidade_minima_tug,
            format_streamlit_reason(item.origem_quantidade_tug),
            item.ambiente.justificativa_analogia or "Não informada",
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
            result.previsao_carga.potencia_total.valor,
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
            "Potência total (VA)",
            "Justificativa técnica",
        )
    ]
    rows.extend(
        (
            circuito.identificacao,
            format_streamlit_label(circuito.tipo),
            ", ".join(ambiente.nome for ambiente in circuito.ambientes),
            ", ".join(carga.nome for carga in circuito.cargas),
            circuito.potencia_total.valor,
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
            "Potência total (VA)",
            "Tensão (V)",
            "Corrente de referência (A)",
            "Origem da tensão",
        )
    ]
    rows.extend(
        (
            current.identificacao,
            format_streamlit_label(current.tipo),
            current.potencia_total.valor,
            current.tensao.valor,
            current.corrente.valor,
            format_streamlit_reason(current.origem_tensao),
        )
        for current in result.correntes_circuitos.circuitos
    )
    return _write_csv(rows)


def export_preliminary_materials_csv(result: StreamlitFlowResult) -> bytes:
    """Export the structured preliminary material list as CSV bytes."""

    rows: list[CsvRow] = [
        (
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
        )
    ]
    material_list = result.lista_materiais
    rows.extend(
        (
            "Item preliminar",
            format_streamlit_label(item.tipo),
            _material_description(item.descricao, item.circuito),
            item.quantidade,
            item.unidade,
            item.ambiente or "",
            item.circuito or "",
            format_streamlit_reason(item.origem),
            format_report_sentence(item.observacao or ""),
            "Não",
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
            "Não",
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
            "Não",
        )
        for item in material_list.itens_pendentes
    )
    return _write_csv(rows)


def _material_description(description: str, circuit: str | None) -> str:
    if circuit is not None:
        prefix = f"Circuito sugerido {circuit} ("
        if description.startswith(prefix) and description.endswith(")"):
            kind = description[len(prefix) : -1]
            return f"{prefix}{format_streamlit_reason(kind)})"
    return description


def _write_csv(rows: list[CsvRow]) -> bytes:
    output = StringIO(newline="")
    writer = csv.writer(output, delimiter=";", lineterminator="\n")
    writer.writerows(_neutralize_csv_row(row) for row in rows)
    return output.getvalue().encode("utf-8-sig")


def _neutralize_csv_row(row: CsvRow) -> CsvRow:
    return tuple(
        (
            format(cell, "f").replace(".", ",")
            if isinstance(cell, Decimal)
            else _neutralize_csv_cell(cell)
        )
        for cell in row
    )


def _neutralize_csv_cell(value: CsvCell) -> CsvCell:
    if not isinstance(value, str) or not value:
        return value
    if value.startswith(_CSV_FORMULA_PREFIXES):
        return f"'{value}"
    return value
