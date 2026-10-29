"""Tests for user-facing report formatting helpers."""

from datetime import UTC, datetime, timedelta, timezone, tzinfo
from decimal import Decimal
from html import unescape

import pytest

from eletrocopilot.engineering.memorial.calculation_ledger import LedgerValue
from eletrocopilot.infrastructure.reports.formatting import (
    escape_markdown_inline_text,
    escape_markdown_table_cell,
    escape_markdown_user_text,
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

    assert format_datetime_br(generated_at) == "12/07/2026 às 21:45 UTC"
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


@pytest.mark.parametrize(
    ("value", "expected"),
    (
        ("Texto simples", "Texto simples"),
        ("", ""),
        (
            "[clique](https://exemplo.invalid)",
            r"\[clique\](`https://exemplo.invalid`)",
        ),
        (
            "![imagem](https://exemplo.invalid/a.png)",
            r"\!\[imagem\](`https://exemplo.invalid/a.png`)",
        ),
        ("https://exemplo.invalid", "`https://exemplo.invalid`"),
        ("http://exemplo.invalid", "`http://exemplo.invalid`"),
        ("www.exemplo.invalid", "`www.exemplo.invalid`"),
        ("usuario@exemplo.invalid", "`usuario@exemplo.invalid`"),
        ("usuario_nome@exemplo.invalid", "`usuario_nome@exemplo.invalid`"),
        ("usuario.nome@exemplo.invalid", "`usuario.nome@exemplo.invalid`"),
        ("usuario+tag@exemplo.invalid", "`usuario+tag@exemplo.invalid`"),
        ("https://exemplo.invalid/a_b", "`https://exemplo.invalid/a_b`"),
        ("https://exemplo.invalid/a*b", "`https://exemplo.invalid/a*b`"),
        ("https://exemplo.invalid/path#parte", "`https://exemplo.invalid/path#parte`"),
        ("https://exemplo.invalid/path~item", "`https://exemplo.invalid/path~item`"),
        ("https://exemplo.invalid?a=1&b=2", "`https://exemplo.invalid?a=1&b=2`"),
        ("https://exemplo.invalid/a`b", "``https://exemplo.invalid/a`b``"),
        (
            "https://exemplo.invalid/a_b usuario+tag@exemplo.invalid",
            "`https://exemplo.invalid/a_b` `usuario+tag@exemplo.invalid`",
        ),
        (
            "`https://exemplo.invalid/a_b`",
            r"\``` https://exemplo.invalid/a_b` ``",
        ),
        ("https://exemplo.invalid,", "`https://exemplo.invalid`,"),
        ("https://exemplo.invalid.", "`https://exemplo.invalid`."),
        ("https://exemplo.invalid:", "`https://exemplo.invalid`:"),
        ("https://exemplo.invalid?", "`https://exemplo.invalid`?"),
        ("(https://exemplo.invalid)", "(`https://exemplo.invalid`)"),
        ('"https://exemplo.invalid/a_b"', '"`https://exemplo.invalid/a_b`"'),
        ("# Titulo", r"\# Titulo"),
        ("> citacao", "&gt; citacao"),
        ("- item", r"\- item"),
        ("+ item", r"\+ item"),
        ("1. item", r"1\. item"),
        ("2) item", r"2\) item"),
        ("**negrito** _italico_", r"\*\*negrito\*\* \_italico\_"),
        ("`codigo`", r"\`codigo\`"),
        ("~~risco~~", r"\~\~risco\~\~"),
        ("<https://exemplo.invalid>", r"&lt;`https://exemplo.invalid`&gt;"),
        ("<script>alert(1)</script>", "&lt;script&gt;alert(1)&lt;/script&gt;"),
        ("A | B", r"A \| B"),
        (r"C:\temp\arquivo", r"C:\\temp\\arquivo"),
        ("linha 1\r\n- item\n# titulo", r"linha 1 - item \# titulo"),
        ("&copy;", "&amp;copy;"),
        ("Área de serviço", "Área de serviço"),
        ("1.234,56 VA", "1.234,56 VA"),
    ),
)
def test_escape_markdown_user_text_neutraliza_sintaxe_sem_apagar_conteudo(
    value: str,
    expected: str,
) -> None:
    assert escape_markdown_user_text(value) == expected
    assert _visible_markdown_literal(expected) == _normalized_user_text(value)


def test_escape_markdown_inline_and_table_reuse_same_user_text_policy() -> None:
    value = "[valor](https://exemplo.invalid) | nova coluna"
    expected = r"\[valor\](`https://exemplo.invalid`) \| nova coluna"

    assert escape_markdown_inline_text(value) == expected
    assert escape_markdown_table_cell(value) == expected


def test_markdown_table_escapa_valor_uma_unica_vez_no_fluxo_real() -> None:
    table = "\n".join(
        markdown_table(
            ("Nome",),
            (("[clique](https://exemplo.invalid)",),),
        )
    )

    assert r"\[clique\](`https://exemplo.invalid`)" in table
    assert r"\\\[clique" not in table
    assert "[clique](https://exemplo.invalid)" not in table
    assert "`https://exemplo.invalid`" in table


def test_markdown_table_nao_abre_coluna_com_pipe_do_usuario() -> None:
    table = "\n".join(
        markdown_table(
            ("Ambiente", "Observação"),
            (("Sala", "Observação | nova coluna |"),),
        )
    )

    assert r"Observação \| nova coluna \|" in table
    data_row = table.splitlines()[2]
    assert _count_unescaped_pipes(data_row) == 3


def test_markdown_table_neutraliza_url_em_celula_sem_alterar_colunas() -> None:
    table = "\n".join(
        markdown_table(
            ("Ambiente", "Observação"),
            (("Sala", "https://exemplo.invalid/a_b?a=1&b=2"),),
        )
    )

    assert "`https://exemplo.invalid/a_b?a=1&b=2`" in table
    assert r"a\_b" not in table
    assert "&amp;b=2" not in table
    assert _count_unescaped_pipes(table.splitlines()[2]) == 3


def _visible_markdown_literal(value: str) -> str:
    text = unescape(_render_code_spans(value))
    replacements = (
        (r"\\", "\\"),
        (r"\[", "["),
        (r"\]", "]"),
        (r"\!", "!"),
        (r"\#", "#"),
        (r"\|", "|"),
        (r"\*", "*"),
        (r"\_", "_"),
        (r"\`", "`"),
        (r"\~", "~"),
        (r"\:", ":"),
        (r"\.", "."),
        (r"\)", ")"),
        (r"\@", "@"),
        (r"\-", "-"),
        (r"\+", "+"),
    )
    for old, new in replacements:
        text = text.replace(old, new)
    return text


def _render_code_spans(value: str) -> str:
    result: list[str] = []
    index = 0
    while index < len(value):
        if value[index] != "`" or _is_escaped_markdown_character(value, index):
            result.append(value[index])
            index += 1
            continue

        delimiter_length = _count_backtick_run(value, index)
        delimiter = "`" * delimiter_length
        closing = _find_unescaped_code_span_delimiter(
            value,
            delimiter,
            index + delimiter_length,
        )
        if closing == -1:
            result.append(value[index])
            index += 1
            continue

        content = value[index + delimiter_length : closing]
        if content.startswith(" ") and content.endswith(" ") and "`" in content[1:-1]:
            content = content[1:-1]
        result.append(content)
        index = closing + delimiter_length
    return "".join(result)


def _count_backtick_run(value: str, start: int) -> int:
    end = start
    while end < len(value) and value[end] == "`":
        end += 1
    return end - start


def _find_unescaped_code_span_delimiter(value: str, delimiter: str, start: int) -> int:
    position = value.find(delimiter, start)
    while position != -1 and _is_escaped_markdown_character(value, position):
        position = value.find(delimiter, position + 1)
    return position


def _is_escaped_markdown_character(value: str, index: int) -> bool:
    slash_count = 0
    position = index - 1
    while position >= 0 and value[position] == "\\":
        slash_count += 1
        position -= 1
    return slash_count % 2 == 1


def _normalized_user_text(value: str) -> str:
    return " ".join(value.split())


def _count_unescaped_pipes(value: str) -> int:
    count = 0
    escaped = False
    for character in value:
        if character == "\\" and not escaped:
            escaped = True
            continue
        if character == "|" and not escaped:
            count += 1
        escaped = False
    return count


class _UnknownOffset(tzinfo):
    """A timezone object that intentionally provides no offset."""

    def utcoffset(self, dt: datetime | None) -> None:
        return None

    def dst(self, dt: datetime | None) -> None:
        return None

    def tzname(self, dt: datetime | None) -> None:
        return None


@pytest.mark.parametrize(
    ("value", "expected"),
    (
        (datetime(2026, 10, 28, 1, 48, tzinfo=UTC), "28/10/2026 às 01:48 UTC"),
        (
            datetime(2026, 10, 27, 22, 48, tzinfo=timezone(timedelta(hours=-3))),
            "28/10/2026 às 01:48 UTC",
        ),
        (
            datetime(
                2026, 1, 1, 1, 15, tzinfo=timezone(timedelta(hours=5, minutes=30))
            ),
            "31/12/2025 às 19:45 UTC",
        ),
        (
            datetime(2025, 12, 31, 23, 30, tzinfo=timezone(timedelta(hours=-3))),
            "01/01/2026 às 02:30 UTC",
        ),
        (
            datetime(2026, 3, 1, 0, 15, tzinfo=timezone(timedelta(hours=1))),
            "28/02/2026 às 23:15 UTC",
        ),
        (
            datetime(2024, 3, 1, 0, 15, tzinfo=timezone(timedelta(hours=1))),
            "29/02/2024 às 23:15 UTC",
        ),
        (
            datetime(2026, 10, 28, 1, 48, 59, 999999, tzinfo=UTC),
            "28/10/2026 às 01:48 UTC",
        ),
        (datetime(2026, 10, 28, 1, 48), "28/10/2026 às 01:48 (fuso não informado)"),
        (
            datetime(2026, 10, 28, 1, 48, tzinfo=_UnknownOffset()),
            "28/10/2026 às 01:48 (fuso não informado)",
        ),
        (None, "Não informado"),
    ),
)
def test_report_datetime_has_explicit_timezone(
    value: datetime | None,
    expected: str,
) -> None:
    assert format_datetime_br(value) == expected


def test_report_datetime_is_identical_for_same_instant_with_different_offsets() -> None:
    utc = datetime(2026, 10, 28, 1, 48, tzinfo=UTC)
    minus_three = datetime(2026, 10, 27, 22, 48, tzinfo=timezone(timedelta(hours=-3)))
    assert utc == minus_three
    assert format_datetime_br(utc) == format_datetime_br(minus_three)
    assert format_datetime_br(utc) == "28/10/2026 às 01:48 UTC"
