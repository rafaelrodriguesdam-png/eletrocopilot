"""Markdown rendering for consolidated report packages."""

from __future__ import annotations

from datetime import datetime

from eletrocopilot.engineering.reports import InitialReportPackage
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
        "# Pacote Consolidado de Relatorios",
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
            f"- Tipo: {pacote.projeto.tipo.value}.",
            f"- Gerado em: {_format_datetime(pacote.gerado_em)}.",
            "",
        ]
    )


def _append_notices(lines: list[str], pacote: InitialReportPackage) -> None:
    lines.extend(["## Avisos de Responsabilidade", ""])
    lines.extend(f"- {aviso}" for aviso in pacote.avisos_responsabilidade)
    lines.append("")


def _append_normative_metadata(
    lines: list[str],
    pacote: InitialReportPackage,
) -> None:
    norma = pacote.norma_base
    lines.extend(
        [
            "## Norma e Politica Interna",
            "",
            f"- Norma: {norma.norma}.",
            f"- Edicao: {norma.edicao}.",
            f"- Versao corrigida: {norma.versao_corrigida}.",
            f"- Identificacao: {norma.identificacao}.",
            f"- Uso: {norma.uso}.",
            f"- Limitacao: {norma.limitacao}.",
            f"- Versao da politica interna: {pacote.versao_politica_interna}.",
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
    for status in pacote.status_bloqueios:
        lines.append(
            "- "
            f"{status.identificacao}: tipo={status.tipo}; "
            f"status={status.status}; motivo={status.motivo}; "
            f"mensagem={status.mensagem}."
        )
    lines.append("")


def _append_references(lines: list[str], pacote: InitialReportPackage) -> None:
    lines.extend(["## Referencias Internas", ""])
    for reference in pacote.referencias_internas:
        lines.append(
            "- "
            f"{reference.codigo}: {reference.titulo} "
            f"({reference.fonte}; {reference.versao})."
        )
    lines.append("")


def _append_limitations(lines: list[str], pacote: InitialReportPackage) -> None:
    lines.extend(["## Limitacoes do MVP", ""])
    lines.extend(f"- {limitacao}" for limitacao in pacote.limitacoes_mvp)
    lines.append("")


def _append_embedded_reports(
    lines: list[str],
    pacote: InitialReportPackage,
) -> None:
    lines.extend(
        [
            "## Conteudo Consolidado",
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
        return "nao informado"
    return value.isoformat()
