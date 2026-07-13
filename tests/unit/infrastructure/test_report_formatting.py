"""Tests for user-facing report formatting helpers."""

from datetime import UTC, datetime
from decimal import Decimal

from eletrocopilot.engineering.memorial.calculation_ledger import LedgerValue
from eletrocopilot.infrastructure.reports.formatting import (
    format_area_m2,
    format_count_pt,
    format_datetime_br,
    format_decimal_br,
    format_power_va,
    format_quantity_by_unit,
    markdown_table,
)


def test_format_datetime_br_uses_deterministic_brazilian_pattern() -> None:
    generated_at = datetime(2026, 7, 12, 21, 45, tzinfo=UTC)

    assert format_datetime_br(generated_at) == "12/07/2026 às 21:45"
    assert format_datetime_br(None) == "Não informado"


def test_format_numbers_use_brazilian_decimal_and_unit_spacing() -> None:
    assert format_power_va(Decimal("9980")) == "9.980 VA"
    assert format_decimal_br(Decimal("1250.50")) == "1.250,50"
    assert format_area_m2(Decimal("25")) == "25,00 m²"


def test_non_numeric_ledger_value_does_not_concatenate_unit() -> None:
    value = LedgerValue(
        nome="seção",
        valor="nao calculada nesta fase",
        unidade="mm2",
    )

    assert format_quantity_by_unit(value) == "Não calculada nesta fase"


def test_pluralization_helpers_cover_report_terms() -> None:
    assert format_count_pt(0, "ponto", "pontos") == "0 pontos"
    assert format_count_pt(1, "ponto", "pontos") == "1 ponto"
    assert format_count_pt(2, "ponto", "pontos") == "2 pontos"
    assert format_count_pt(1, "ambiente", "ambientes") == "1 ambiente"
    assert format_count_pt(2, "ambiente", "ambientes") == "2 ambientes"
    assert format_count_pt(1, "circuito", "circuitos") == "1 circuito"
    assert format_count_pt(3, "circuito", "circuitos") == "3 circuitos"
    assert (
        format_count_pt(1, "carga específica", "cargas específicas")
        == "1 carga específica"
    )
    assert (
        format_count_pt(4, "carga específica", "cargas específicas")
        == "4 cargas específicas"
    )
    assert format_count_pt(1, "TUE", "TUEs") == "1 TUE"
    assert format_count_pt(3, "TUE", "TUEs") == "3 TUEs"


def test_markdown_table_preserves_utf8_accents() -> None:
    table = "\n".join(
        markdown_table(
            ("Ambiente", "Observação"),
            (("Área de Serviço", "Suíte com iluminação prevista."),),
        )
    )

    assert "Área de Serviço" in table
    assert "Suíte com iluminação prevista." in table
