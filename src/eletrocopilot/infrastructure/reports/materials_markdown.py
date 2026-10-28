"""Markdown rendering for preliminary material and point surveys."""

from __future__ import annotations

import re
from decimal import Decimal

from eletrocopilot.engineering.materials import (
    InitialMaterialList,
    MaterialListItemType,
    PreliminaryMaterialItem,
)
from eletrocopilot.infrastructure.reports.formatting import (
    escape_markdown_user_text,
    format_code_label,
    format_count_pt,
    format_current_a,
    format_friendly_label,
    format_power_va,
    format_reason_label,
    format_report_sentence,
    markdown_table,
)


def renderizar_lista_materiais_markdown(lista: InitialMaterialList) -> str:
    """Render a preliminary survey as Markdown text."""

    if not isinstance(lista, InitialMaterialList):
        msg = "lista deve ser InitialMaterialList."
        raise TypeError(msg)

    lines: list[str] = [
        "# Levantamento preliminar de pontos, cargas e circuitos",
        "",
    ]
    _append_notice(lines, lista)
    _append_project(lines, lista)
    _append_points(lines, lista)
    _append_specific_loads(lines, lista)
    _append_preliminary_circuits(lines, lista)
    _append_conductor_observations(lines, lista)
    _append_pending_physical_materials(lines, lista)
    _append_limitations(lines, lista)
    return "\n".join(lines).rstrip() + "\n"


def _append_notice(lines: list[str], lista: InitialMaterialList) -> None:
    lines.extend(
        [
            "## Aviso de uso",
            "",
            f"- {format_report_sentence(lista.aviso_preliminar)}",
            "- Este levantamento não representa lista de compra definitiva.",
            (
                "- Itens físicos que dependem de dimensionamento futuro não são "
                "quantificados nesta fase."
            ),
            "- A NBR 5410 completa não está implementada.",
            "- Esta saída Markdown não gera PDF, não usa IA e não acessa banco.",
            "",
        ]
    )


def _append_project(lines: list[str], lista: InitialMaterialList) -> None:
    lines.extend(
        [
            "## Projeto",
            "",
            f"- Nome: {escape_markdown_user_text(lista.projeto.nome)}.",
            f"- Tipo: {format_friendly_label(lista.projeto.tipo)}.",
            "",
        ]
    )


def _append_points(lines: list[str], lista: InitialMaterialList) -> None:
    lighting_items = _items_by_type(lista, MaterialListItemType.PONTO_ILUMINACAO)
    tug_items = _items_by_type(lista, MaterialListItemType.PONTO_TUG)
    specific_items = _items_by_type(lista, MaterialListItemType.CARGA_ESPECIFICA)
    lighting_count_label = format_count_pt(
        _sum_quantity(lighting_items),
        "ponto de iluminação",
        "pontos de iluminação",
    )
    tug_count_label = format_count_pt(
        _sum_quantity(tug_items),
        "ponto de tomada de uso geral",
        "pontos de tomada de uso geral",
    )
    specific_count_label = format_count_pt(
        _sum_quantity(specific_items),
        "ponto destinado a carga específica",
        "pontos destinados a cargas específicas",
    )

    lines.extend(["## Pontos previstos", ""])
    lines.extend(
        [
            f"- {lighting_count_label}.",
            f"- {tug_count_label}.",
            f"- {specific_count_label}.",
            "",
        ]
    )
    lines.extend(
        markdown_table(
            ("Categoria", "Ambiente", "Quantidade", "Origem", "Observação"),
            tuple(
                (
                    format_friendly_label(item.tipo),
                    item.ambiente or "-",
                    _format_quantity(item),
                    format_code_label(item.origem),
                    _format_observation(item),
                )
                for item in (*lighting_items, *tug_items)
            ),
        )
    )


def _append_specific_loads(lines: list[str], lista: InitialMaterialList) -> None:
    items = _items_by_type(lista, MaterialListItemType.CARGA_ESPECIFICA)

    lines.extend(["## Cargas específicas cadastradas", ""])
    if not items:
        lines.append("Nenhuma carga específica/TUE foi cadastrada neste projeto.")
        lines.append("")
        return

    lines.extend(
        markdown_table(
            ("Equipamento", "Ambiente", "Quantidade", "Origem", "Observação"),
            tuple(
                (
                    _strip_specific_load_prefix(item.descricao),
                    item.ambiente or "-",
                    _format_quantity(item),
                    format_code_label(item.origem),
                    _format_observation(item),
                )
                for item in items
            ),
        )
    )


def _append_preliminary_circuits(
    lines: list[str],
    lista: InitialMaterialList,
) -> None:
    circuit_items = _items_by_type(lista, MaterialListItemType.CIRCUITO_SUGERIDO)

    lines.extend(["## Circuitos preliminares", ""])
    lines.append(
        "Circuitos preliminares representam organização elétrica lógica; "
        "não são materiais físicos de compra."
    )
    lines.append("")
    lines.extend(
        markdown_table(
            ("Circuito", "Descrição", "Quantidade", "Observação"),
            tuple(
                (
                    item.circuito or "-",
                    _format_description(item.descricao),
                    _format_quantity(item),
                    _format_observation(item),
                )
                for item in circuit_items
            ),
        )
    )


def _append_conductor_observations(
    lines: list[str],
    lista: InitialMaterialList,
) -> None:
    lines.extend(["## Situação dos condutores", ""])
    lines.append("Seção do condutor: não dimensionada.")
    lines.append(
        "Seleção bloqueada até que os critérios e dados normativos necessários "
        "estejam disponíveis e validados."
    )
    lines.append("")
    lines.extend(
        markdown_table(
            ("Circuito", "Motivo", "Mensagem"),
            tuple(
                (
                    observacao.identificacao_circuito,
                    format_reason_label(observacao.motivo),
                    format_report_sentence(observacao.mensagem),
                )
                for observacao in lista.observacoes_condutores
            ),
        )
    )


def _append_pending_physical_materials(
    lines: list[str],
    lista: InitialMaterialList,
) -> None:
    lines.extend(["## Materiais físicos ainda não quantificados", ""])
    lines.append(
        "A quantificação de cabos, eletrodutos, caixas, proteções, quadros, "
        "conectores e acessórios não faz parte desta fase preliminar."
    )
    lines.append("")
    lines.extend(
        markdown_table(
            ("Item", "Motivo"),
            tuple(
                (
                    format_report_sentence(item.descricao),
                    format_report_sentence(item.motivo),
                )
                for item in lista.itens_pendentes
            ),
        )
    )


def _append_limitations(lines: list[str], lista: InitialMaterialList) -> None:
    lines.extend(["## Limitações", ""])
    lines.extend(f"- {format_report_sentence(item)}" for item in lista.limitacoes)
    lines.append("")


def _items_by_type(
    lista: InitialMaterialList,
    item_type: MaterialListItemType,
) -> tuple[PreliminaryMaterialItem, ...]:
    return tuple(item for item in lista.itens_preliminares if item.tipo == item_type)


def _sum_quantity(items: tuple[PreliminaryMaterialItem, ...]) -> int:
    return sum(item.quantidade for item in items)


def _format_quantity(item: PreliminaryMaterialItem) -> str:
    singular, plural = _unit_labels(item.unidade)
    return format_count_pt(item.quantidade, singular, plural)


def _unit_labels(value: str) -> tuple[str, str]:
    normalized = value.strip().casefold()
    if normalized == "ponto logico":
        return "ponto lógico", "pontos lógicos"
    if normalized == "ponto":
        return "ponto", "pontos"
    if normalized == "unidade":
        return "unidade", "unidades"
    if normalized == "circuito sugerido":
        return "circuito preliminar", "circuitos preliminares"
    readable = format_code_label(value)
    return readable, f"{readable}s"


def _format_description(value: str) -> str:
    result = format_report_sentence(value)
    return (
        result.replace("(iluminacao)", "(Iluminação)")
        .replace("(tomadas_uso_geral)", "(Tomadas de uso geral)")
        .replace("(uso_especifico)", "(Uso específico)")
        .replace("Circuito sugerido", "Circuito preliminar")
    )


def _strip_specific_load_prefix(value: str) -> str:
    for prefix in ("Carga especifica/TUE - ", "Carga específica/TUE - "):
        if value.startswith(prefix):
            return value[len(prefix) :]
    return value


def _format_observation(item: PreliminaryMaterialItem) -> str:
    """Format only numeric observations with an explicit engine origin.

    Unknown or mixed observations remain literal, including any user text.
    Full matches prevent interpreting a name or URL as part of a template.
    """

    value = item.observacao
    if value is None:
        return "-"
    if (
        item.tipo == MaterialListItemType.CARGA_ESPECIFICA
        and item.origem == "carga_declarada"
    ):
        match = re.fullmatch(
            r"Potencia aparente total declarada: (\d+(?:\.\d+)?) VA\.", value
        )
        if match is not None:
            return (
                "Potência aparente total declarada: "
                f"{format_power_va(Decimal(match[1]))}."
            )
    if (
        item.tipo == MaterialListItemType.CIRCUITO_SUGERIDO
        and item.origem == "divisao_logica_circuitos"
    ):
        match = re.fullmatch(
            r"Potencia total: (\d+(?:\.\d+)?) VA; corrente aparente: "
            r"(\d+(?:\.\d+)?) A\. Nao define disjuntor, cabo ou eletroduto\.",
            value,
        )
        if match is not None:
            return (
                f"Potência total: {format_power_va(Decimal(match[1]))}; "
                f"corrente aparente: {format_current_a(Decimal(match[2]))}. "
                "Não define disjuntor, condutor, cabo ou eletroduto."
            )
    return value
