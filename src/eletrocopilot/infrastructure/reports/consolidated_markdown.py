"""Markdown rendering for consolidated report packages."""

from __future__ import annotations

from datetime import datetime

from eletrocopilot.engineering.reports import InitialReportPackage
from eletrocopilot.infrastructure.reports.formatting import (
    format_code_label,
    format_friendly_label,
    format_reason_label,
    format_report_sentence,
    markdown_table,
)
from eletrocopilot.infrastructure.reports.markdown import renderizar_memorial_markdown
from eletrocopilot.infrastructure.reports.materials_markdown import (
    renderizar_lista_materiais_markdown,
)


def renderizar_pacote_relatorios_markdown(pacote: InitialReportPackage) -> str:
    """Render a consolidated report package as Markdown text."""

    if not isinstance(pacote, InitialReportPackage):
        msg = "pacote deve ser InitialReportPackage."
        raise TypeError(msg)

    lines: list[str] = [
        "# Pacote Consolidado de Relatórios",
        "",
    ]
    _append_project(lines, pacote)
    _append_notices(lines, pacote)
    _append_normative_metadata(lines, pacote)
    _append_block_statuses(lines, pacote)
    _append_references(lines, pacote)
    _append_limitations(lines, pacote)
    _append_embedded_reports(lines, pacote)
    return "\n".join(lines).rstrip() + "\n"


def _append_project(lines: list[str], pacote: InitialReportPackage) -> None:
    lines.extend(
        [
            "## Projeto",
            "",
            f"- Nome: {pacote.projeto.nome}.",
            f"- Tipo: {format_friendly_label(pacote.projeto.tipo)}.",
            f"- Gerado em: {_format_datetime(pacote.gerado_em)}.",
            "",
        ]
    )


def _append_notices(lines: list[str], pacote: InitialReportPackage) -> None:
    lines.extend(["## Avisos de Responsabilidade", ""])
    lines.extend(
        f"- {format_report_sentence(aviso)}" for aviso in pacote.avisos_responsabilidade
    )
    lines.append("")


def _append_normative_metadata(
    lines: list[str],
    pacote: InitialReportPackage,
) -> None:
    norma = pacote.norma_base
    lines.extend(
        [
            "## Norma e Política Interna",
            "",
            f"- Norma: {norma.norma}.",
            f"- Edição: {norma.edicao}.",
            f"- Versão corrigida: {norma.versao_corrigida}.",
            f"- Identificação: {format_report_sentence(norma.identificacao)}.",
            f"- Uso: {format_report_sentence(norma.uso)}.",
            f"- Limitação: {format_report_sentence(norma.limitacao)}.",
            f"- Versão da política interna: {pacote.versao_politica_interna}.",
            "",
        ]
    )


def _append_block_statuses(
    lines: list[str],
    pacote: InitialReportPackage,
) -> None:
    lines.extend(["## Status de Bloqueios", ""])
    if not pacote.status_bloqueios:
        lines.append("- Nenhum bloqueio registrado.")
        lines.append("")
        return
    lines.extend(
        markdown_table(
            ("Identificação", "Tipo", "Status", "Motivo", "Mensagem"),
            tuple(
                (
                    status.identificacao,
                    format_code_label(status.tipo),
                    format_code_label(status.status),
                    format_reason_label(status.motivo),
                    format_report_sentence(status.mensagem),
                )
                for status in pacote.status_bloqueios
            ),
        )
    )


def _append_references(lines: list[str], pacote: InitialReportPackage) -> None:
    lines.extend(["## Referências Internas", ""])
    for reference in pacote.referencias_internas:
        lines.append(
            "- "
            f"{reference.codigo}: {format_report_sentence(reference.titulo)} "
            f"({reference.fonte}; {reference.versao})."
        )
    lines.append("")


def _append_limitations(lines: list[str], pacote: InitialReportPackage) -> None:
    lines.extend(["## Limitações do MVP", ""])
    lines.extend(
        f"- {format_report_sentence(limitacao)}" for limitacao in pacote.limitacoes_mvp
    )
    lines.append("")


def _append_embedded_reports(
    lines: list[str],
    pacote: InitialReportPackage,
) -> None:
    lines.extend(
        [
            "## Conteúdo Consolidado",
            "",
            *_demote_markdown_headings(
                renderizar_memorial_markdown(pacote.memorial_calculo)
            ).splitlines(),
            "",
            *_demote_markdown_headings(
                renderizar_lista_materiais_markdown(pacote.lista_materiais)
            ).splitlines(),
            "",
        ]
    )


def _demote_markdown_headings(markdown: str) -> str:
    lines: list[str] = []
    for line in markdown.splitlines():
        if line.startswith("#"):
            lines.append(f"#{line}")
        else:
            lines.append(line)
    return "\n".join(lines)


def _format_datetime(value: datetime | None) -> str:
    if value is None:
        return "Não informado"
    return value.isoformat()
