"""Formatting helpers for human-readable reports and UI output."""

from __future__ import annotations

import re
from collections.abc import Sequence
from datetime import datetime
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from enum import StrEnum

from eletrocopilot.domain.enums import (
    MaterialCondutor,
    MetodoInstalacao,
    NumeroCondutoresCarregados,
    TipoAmbiente,
    TipoCarga,
    TipoCircuito,
    TipoInstalacao,
    TipoIsolacao,
    TipoProjeto,
)
from eletrocopilot.engineering.materials import MaterialListItemType
from eletrocopilot.engineering.memorial.initial import (
    ConductorSizingMemorialStatusType,
)

QuantityLike = object

_FRIENDLY_LABELS: dict[StrEnum, str] = {
    TipoProjeto.RESIDENCIAL: "Residencial",
    TipoAmbiente.AREA_SERVICO: "Área de serviço",
    TipoAmbiente.BANHEIRO: "Banheiro",
    TipoAmbiente.COPA: "Copa",
    TipoAmbiente.COPA_COZINHA: "Copa/cozinha",
    TipoAmbiente.COZINHA: "Cozinha",
    TipoAmbiente.COZINHA_AREA_SERVICO: "Cozinha-área de serviço",
    TipoAmbiente.ANALOGO_COZINHA_SERVICO: "Análogo ao grupo cozinha/serviço",
    TipoAmbiente.DORMITORIO: "Dormitório",
    TipoAmbiente.GARAGEM: "Garagem",
    TipoAmbiente.LAVANDERIA: "Lavanderia",
    TipoAmbiente.SALA: "Sala",
    TipoAmbiente.VARANDA: "Varanda",
    TipoAmbiente.OUTRO: "Outro",
    TipoCarga.ILUMINACAO: "Iluminação",
    TipoCarga.TUG: "TUG",
    TipoCarga.TUE: "TUE",
    TipoCarga.EQUIPAMENTO_ESPECIFICO: "Equipamento específico",
    TipoCarga.OUTRA: "Outra",
    TipoCircuito.ILUMINACAO: "Iluminação",
    TipoCircuito.TOMADAS_USO_GERAL: "Tomadas de uso geral",
    TipoCircuito.USO_ESPECIFICO: "Uso específico",
    MaterialCondutor.COBRE: "Cobre",
    MaterialCondutor.ALUMINIO: "Alumínio",
    TipoIsolacao.PVC: "PVC",
    TipoIsolacao.EPR: "EPR",
    TipoIsolacao.XLPE: "XLPE",
    MetodoInstalacao.ELETRODUTO_EMBUTIDO: "Eletroduto embutido",
    MetodoInstalacao.ELETRODUTO_APARENTE: "Eletroduto aparente",
    MetodoInstalacao.BANDEJA: "Bandeja",
    MetodoInstalacao.DIRETAMENTE_ENTERRADO: "Diretamente enterrado",
    NumeroCondutoresCarregados.DOIS: "2 condutores carregados",
    NumeroCondutoresCarregados.TRES: "3 condutores carregados",
    TipoInstalacao.INTERNA: "Interna",
    TipoInstalacao.EXTERNA: "Externa",
    TipoInstalacao.ENTERRADA: "Enterrada",
    ConductorSizingMemorialStatusType.BLOQUEADO: "Pendente",
    ConductorSizingMemorialStatusType.PREPARADO: "Preparado",
    ConductorSizingMemorialStatusType.DIMENSIONADO_PRELIMINAR: (
        "Dimensionado preliminar"
    ),
    MaterialListItemType.PONTO_ILUMINACAO: "Ponto de iluminação",
    MaterialListItemType.PONTO_TUG: "Ponto de tomada de uso geral",
    MaterialListItemType.CARGA_ESPECIFICA: "Carga específica/TUE",
    MaterialListItemType.CIRCUITO_SUGERIDO: "Circuito preliminar",
}

_TEXT_LABELS = {item.value: label for item, label in _FRIENDLY_LABELS.items()} | {
    "ausencia_dados_oficiais_licenciados": (
        "Ausência de dados oficiais/licenciados parametrizados"
    ),
    "resultado_preliminar_nao_final": "Resultado preliminar, não final",
    "projeto": "Tensão definida pelo projeto",
    "cargas_associadas": "Tensão definida pelas cargas associadas",
    "circuito": "Tensão definida diretamente no circuito",
    "previsao_minima_iluminacao": "Previsão mínima de iluminação",
    "previsao_minima_tug": "Previsão mínima de TUG",
    "carga_declarada": "Carga declarada pelo usuário",
    "divisao_logica_circuitos": "Divisão lógica de circuitos",
    "nao calculada nesta fase": "Não calculada nesta fase",
}

_MARKDOWN_USER_TEXT_CHARS_TO_ESCAPE = frozenset("\\`*_[]#!|~")
_UNTRUSTED_WHITESPACE_PATTERN = re.compile(r"[\t\r\n]+")
_REPEATED_SPACE_PATTERN = re.compile(r" {2,}")
_MARKDOWN_LIST_PREFIX_PATTERN = re.compile(r"^([-+])(?=\s)")
_MARKDOWN_NUMBERED_LIST_PREFIX_PATTERN = re.compile(r"^(\d+)([.)])(?=\s)")
_URL_AUTOLINK_PATTERN = r"\bhttps?://[^\s<>()\[\]{}|\"']+"
_WWW_AUTOLINK_PATTERN = r"(?<![\w/])www\.[^\s<>()\[\]{}|\"']+"
_EMAIL_AUTOLINK_PATTERN = (
    r"(?<![\w.+-])[a-z0-9.!#$%&'*+/=?^_`{|}~-]+" r"@[a-z0-9.-]+\.[a-z]{2,}\b"
)
_AUTOLINK_TOKEN_PATTERN = re.compile(
    "|".join(
        (
            _URL_AUTOLINK_PATTERN,
            _WWW_AUTOLINK_PATTERN,
            _EMAIL_AUTOLINK_PATTERN,
        )
    ),
    re.IGNORECASE,
)
_CODE_SPAN_BACKTICK_RUN_PATTERN = re.compile(r"`+")
_TRAILING_AUTOLINK_PUNCTUATION = ".,;:!?"

_SENTENCE_REPLACEMENTS = (
    ("Agregacao", "Agregação"),
    ("Calculo", "Cálculo"),
    ("Preparacao", "Preparação"),
    ("Selecao", "Seleção"),
    ("Secao", "Seção"),
    ("Numero", "Número"),
    ("Metodo", "Método"),
    ("Logico", "Lógico"),
    ("Logica", "Lógica"),
    ("Previsao", "Previsão"),
    ("Politica", "Política"),
    ("Parametrizacao", "Parametrização"),
    ("Governanca", "Governança"),
    ("Referencia", "Referência"),
    ("Deterministico", "Determinístico"),
    ("Deterministica", "Determinística"),
    ("Condutores carregados", "Condutores carregados"),
    ("calculo", "cálculo"),
    ("calculos", "cálculos"),
    ("tecnico", "técnico"),
    ("tecnica", "técnica"),
    ("organizacao", "organização"),
    ("validacao", "validação"),
    ("seguranca", "segurança"),
    ("nao", "não"),
    ("Nao", "Não"),
    ("tensao", "tensão"),
    ("potencia", "potência"),
    ("unitaria", "unitária"),
    ("iluminacao", "iluminação"),
    ("previsao", "previsão"),
    ("minima", "mínima"),
    ("minimo", "mínimo"),
    ("minimos", "mínimos"),
    ("especifica", "específica"),
    ("protecoes", "proteções"),
    ("protecao", "proteção"),
    ("eletrica", "elétrica"),
    ("fisico", "físico"),
    ("codigo", "código"),
    ("sao", "são"),
    ("implementacao", "implementação"),
    ("referencia", "referência"),
    ("restricoes", "restrições"),
    ("excecoes", "exceções"),
    ("area", "área"),
    ("perimetro", "perímetro"),
    ("servico", "serviço"),
    ("revisao", "revisão"),
    ("proprio", "próprio"),
    ("padrao", "padrão"),
    ("automatico", "automático"),
    ("isolacao", "isolação"),
    ("instalacao", "instalação"),
    ("conducao", "condução"),
    ("correcao", "correção"),
    ("secao", "seção"),
    ("habilitacao", "habilitação"),
    ("rastreaveis", "rastreáveis"),
    ("governanca", "governança"),
    ("copia", "cópia"),
    ("declaracao", "declaração"),
    ("Versao", "Versão"),
    ("luminarias", "luminárias"),
    ("especificacao", "especificação"),
    ("logico", "lógico"),
    ("logica", "lógica"),
    ("criterios", "critérios"),
    ("criterio", "critério"),
    ("parametrizacao", "parametrização"),
    ("politica", "política"),
    ("relatorio", "relatório"),
    ("selecao", "seleção"),
    ("ocupacao", "ocupação"),
    ("coordenacao", "coordenação"),
    ("distribuicao", "distribuição"),
    ("deterministicos", "determinísticos"),
    ("deterministico", "determinístico"),
    ("deterministica", "determinística"),
    ("previsoes", "previsões"),
    ("especificas", "específicas"),
    ("tecnicos", "técnicos"),
    ("tecnicas", "técnicas"),
    ("numero", "número"),
    ("metodo", "método"),
    ("explicita", "explícita"),
    ("automatica", "automática"),
    ("ja", "já"),
    ("esta", "está"),
    (" e obrigatoria", " é obrigatória"),
    (" e um ", " é um "),
    ("MVP e a ABNT", "MVP é a ABNT"),
    (" nao e ", " não é "),
    (" não e ", " não é "),
    (" e adequada", " é adequada"),
    ("nestá", "nesta"),
    ("destá", "desta"),
    ("específicacao", "especificação"),
    ("específicação", "especificação"),
    ("cópiados", "copiados"),
)


def format_friendly_label(item: StrEnum) -> str:
    """Return a readable label for enum values displayed to users."""

    return _FRIENDLY_LABELS.get(item, format_code_label(item.value))


def format_code_label(value: str) -> str:
    """Return a readable label for known code-like text."""

    return _TEXT_LABELS.get(value, _humanize_code(value))


def format_reason_label(reason: str) -> str:
    """Return a readable label for technical reason identifiers."""

    return format_code_label(reason)


def format_report_sentence(value: str) -> str:
    """Improve common ASCII-only Portuguese sentences for display."""

    result = value
    for old, new in _SENTENCE_REPLACEMENTS:
        result = result.replace(old, new)
    while ".." in result:
        result = result.replace("..", ".")
    return result


def escape_markdown_user_text(value: str) -> str:
    """Escape untrusted user text so Markdown renders it as literal content."""

    normalized = _normalize_markdown_user_text(value)
    escaped = _escape_markdown_segments_preserving_autolinks(normalized)
    escaped = _MARKDOWN_LIST_PREFIX_PATTERN.sub(r"\\\1", escaped)
    escaped = _MARKDOWN_NUMBERED_LIST_PREFIX_PATTERN.sub(r"\1\\\2", escaped)
    return escaped


def escape_markdown_inline_text(value: str) -> str:
    """Escape untrusted user text for inline Markdown contexts."""

    return escape_markdown_user_text(value)


def escape_markdown_table_cell(value: str) -> str:
    """Escape untrusted user text for Markdown table cells."""

    return escape_markdown_user_text(value)


def format_decimal_br(
    value: Decimal | int | str,
    *,
    decimal_places: int = 2,
) -> str:
    """Format a numeric value with Brazilian separators for display only."""

    decimal_value = _to_decimal(value)
    quantizer = Decimal("1").scaleb(-decimal_places)
    rounded = decimal_value.quantize(quantizer, rounding=ROUND_HALF_UP)
    formatted = f"{rounded:,.{decimal_places}f}"
    return formatted.replace(",", "_").replace(".", ",").replace("_", ".")


def format_integer_br(value: Decimal | int | str) -> str:
    """Format an integer-like value with Brazilian thousands separators."""

    decimal_value = _to_decimal(value).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
    return f"{int(decimal_value):,}".replace(",", ".")


def format_datetime_br(value: datetime | None) -> str:
    """Format a deterministic datetime for user-facing Brazilian reports."""

    if value is None:
        return "Não informado"
    return value.strftime("%d/%m/%Y às %H:%M")


def pluralize_pt(quantity: int, singular: str, plural: str | None = None) -> str:
    """Return a Brazilian Portuguese singular/plural noun for a quantity."""

    if quantity == 1:
        return singular
    if plural is not None:
        return plural
    return f"{singular}s"


def format_count_pt(
    quantity: int,
    singular: str,
    plural: str | None = None,
) -> str:
    """Format a count with a Portuguese noun."""

    return f"{format_integer_br(quantity)} {pluralize_pt(quantity, singular, plural)}"


def format_power_va(quantity: QuantityLike) -> str:
    """Format apparent power for display without changing internal precision."""

    return f"{format_integer_br(_quantity_value(quantity))} VA"


def format_voltage_v(quantity: QuantityLike) -> str:
    """Format voltage for display without changing internal precision."""

    return f"{format_integer_br(_quantity_value(quantity))} V"


def format_current_a(quantity: QuantityLike) -> str:
    """Format current with two decimal places for display."""

    return f"{format_decimal_br(_quantity_value(quantity), decimal_places=2)} A"


def format_area_m2(quantity: QuantityLike) -> str:
    """Format area with two decimal places for display."""

    return f"{format_decimal_br(_quantity_value(quantity), decimal_places=2)} m²"


def format_length_m(quantity: QuantityLike) -> str:
    """Format length/perimeter with two decimal places for display."""

    return f"{format_decimal_br(_quantity_value(quantity), decimal_places=2)} m"


def format_temperature_c(value: Decimal | int | str) -> str:
    """Format temperature with no decimal places for display."""

    return f"{format_integer_br(value)} °C"


def format_quantity_by_unit(quantity: QuantityLike) -> str:
    """Format a value object according to its unit when known."""

    unit = str(getattr(quantity, "unidade", "")).strip()
    value = _quantity_value(quantity)
    if not _is_numeric(value):
        return format_code_label(str(value))

    if unit == "VA":
        return format_power_va(quantity)
    if unit == "V":
        return format_voltage_v(quantity)
    if unit == "A":
        return format_current_a(quantity)
    if unit == "m2":
        return format_area_m2(quantity)
    if unit == "m":
        return format_length_m(quantity)
    return f"{format_decimal_br(value)} {unit}".strip()


def format_optional_quantity(
    quantity: QuantityLike | None,
    *,
    empty_label: str = "Não informada",
) -> str:
    """Format an optional value object for reports."""

    if quantity is None:
        return empty_label
    return format_quantity_by_unit(quantity)


def markdown_table(headers: Sequence[str], rows: Sequence[Sequence[str]]) -> list[str]:
    """Build a simple Markdown table."""

    if not rows:
        return ["_Nenhum registro._", ""]

    result = [
        "| " + " | ".join(_escape_markdown_cell(header) for header in headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    for row in rows:
        result.append(
            "| " + " | ".join(_escape_markdown_cell(cell) for cell in row) + " |"
        )
    result.append("")
    return result


def _to_decimal(value: object) -> Decimal:
    if isinstance(value, Decimal):
        return value
    return Decimal(str(value))


def _is_numeric(value: object) -> bool:
    try:
        _to_decimal(value)
    except (InvalidOperation, TypeError, ValueError):
        return False
    return True


def _quantity_value(quantity: QuantityLike) -> Decimal | int | str:
    value = getattr(quantity, "valor", quantity)
    if isinstance(value, Decimal | int | str):
        return value
    return str(value)


def _humanize_code(value: str) -> str:
    text = value.replace("_", " ")
    return f"{text[:1].upper()}{text[1:]}"


def _normalize_markdown_user_text(value: str) -> str:
    text = _UNTRUSTED_WHITESPACE_PATTERN.sub(" ", value)
    text = _REPEATED_SPACE_PATTERN.sub(" ", text)
    return text.strip()


def _escape_markdown_special_characters(value: str) -> str:
    result: list[str] = []
    for character in value:
        if character == "&":
            result.append("&amp;")
        elif character == "<":
            result.append("&lt;")
        elif character == ">":
            result.append("&gt;")
        elif character in _MARKDOWN_USER_TEXT_CHARS_TO_ESCAPE:
            result.append(f"\\{character}")
        else:
            result.append(character)
    return "".join(result)


def _escape_markdown_segments_preserving_autolinks(value: str) -> str:
    result: list[str] = []
    cursor = 0
    for match in _AUTOLINK_TOKEN_PATTERN.finditer(value):
        result.append(
            _escape_markdown_special_characters(value[cursor : match.start()])
        )
        token, _ = _split_trailing_autolink_punctuation(match.group(0))
        result.append(_wrap_autolink_token_as_code(token))
        cursor = match.start() + len(token)
    result.append(_escape_markdown_special_characters(value[cursor:]))
    return "".join(result)


def _wrap_autolink_token_as_code(token: str) -> str:
    delimiter = "`" * (_max_backtick_run_length(token) + 1)
    if token.startswith("`") or token.endswith("`"):
        return f"{delimiter} {token} {delimiter}"
    return f"{delimiter}{token}{delimiter}"


def _max_backtick_run_length(value: str) -> int:
    return max(
        (
            len(match.group(0))
            for match in _CODE_SPAN_BACKTICK_RUN_PATTERN.finditer(value)
        ),
        default=0,
    )


def _split_trailing_autolink_punctuation(value: str) -> tuple[str, str]:
    end = len(value)
    while end > 0 and value[end - 1] in _TRAILING_AUTOLINK_PUNCTUATION:
        end -= 1
    return value[:end], value[end:]


def _escape_markdown_cell(value: str) -> str:
    return escape_markdown_table_cell(value)
