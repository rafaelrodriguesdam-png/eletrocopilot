"""Markdown rendering for preliminary material lists."""

from __future__ import annotations

import re
from decimal import Decimal

from eletrocopilot.engineering.materials import InitialMaterialList
from eletrocopilot.infrastructure.reports.formatting import (
    format_code_label,
    format_current_a,
    format_friendly_label,
    format_power_va,
    format_reason_label,
    format_report_sentence,
    markdown_table,
)


def renderizar_lista_materiais_markdown(lista: InitialMaterialList) -> str:
    """Render a preliminary material list as Markdown text."""

    if not isinstance(lista, InitialMaterialList):
        msg = "lista deve ser InitialMaterialList."
        raise TypeError(msg)

    lines: list[str] = [
        "# Lista de Materiais Inicial",
        "",
        "## Avisos",
        "",
        f"- {format_report_sentence(lista.aviso_preliminar)}",
        "- Esta lista não representa lista de compra definitiva.",
        "- Cabos, proteções e eletrodutos dependem de fases futuras.",
        "- A NBR 5410 completa não está implementada.",
        "- PDF, IA, banco e interface não são usados nesta renderização.",
        "",
    ]
    _append_project(lines, lista)
    _append_preliminary_items(lines, lista)
    _append_conductor_observations(lines, lista)
    _append_pending_items(lines, lista)
    _append_limitations(lines, lista)
    return "\n".join(lines).rstrip() + "\n"


def _append_project(lines: list[str], lista: InitialMaterialList) -> None:
    lines.extend(
        [
            "## Projeto",
            "",
            f"- Nome: {lista.projeto.nome}.",
            f"- Tipo: {format_friendly_label(lista.projeto.tipo)}.",
            "",
        ]
    )


def _append_preliminary_items(
    lines: list[str],
    lista: InitialMaterialList,
) -> None:
    lines.extend(["## Itens Preliminares", ""])
    lines.extend(
        markdown_table(
            (
                "Descrição",
                "Tipo",
                "Quantidade",
                "Origem",
                "Ambiente",
                "Circuito",
                "Observação",
            ),
            tuple(
                (
                    _format_description(item.descricao),
                    format_friendly_label(item.tipo),
                    f"{item.quantidade} {_format_unit(item.unidade)}",
                    format_code_label(item.origem),
                    item.ambiente or "-",
                    item.circuito or "-",
                    _format_observation(item.observacao),
                )
                for item in lista.itens_preliminares
            ),
        )
    )


def _append_conductor_observations(
    lines: list[str],
    lista: InitialMaterialList,
) -> None:
    lines.extend(["## Observações sobre Condutores", ""])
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


def _append_pending_items(lines: list[str], lista: InitialMaterialList) -> None:
    lines.extend(["## Itens Pendentes", ""])
    lines.append("Itens abaixo não foram incluídos como materiais finais.")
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


def _format_description(value: str) -> str:
    result = format_report_sentence(value)
    return (
        result.replace("(iluminacao)", "(Iluminação)")
        .replace("(tomadas_uso_geral)", "(Tomadas de uso geral)")
        .replace("(uso_especifico)", "(Uso específico)")
    )


def _format_unit(value: str) -> str:
    return value.replace("ponto logico", "ponto lógico")


def _format_observation(value: str | None) -> str:
    if value is None:
        return "-"

    result = value
    result = format_report_sentence(result)
    result = result.replace("Potencia aparente", "Potência aparente")
    result = result.replace("Potencia total", "Potência total")
    result = result.replace("corrente aparente", "corrente aparente")
    result = result.replace("Nao define", "Não define")
    result = result.replace(
        "previsao minima de iluminacao", "previsão mínima de iluminação"
    )
    result = result.replace("minima prevista", "mínima prevista")
    result = result.replace("posicionamento fisico", "posicionamento físico")
    result = result.replace("especificacao final", "especificação final")

    result = re.sub(
        r"(\d+(?:\.\d+)?) VA",
        lambda match: format_power_va(Decimal(match.group(1))),
        result,
    )
    result = re.sub(
        r"(\d+(?:\.\d+)?) A",
        lambda match: format_current_a(Decimal(match.group(1))),
        result,
    )
    return result
