"""Markdown rendering for preliminary material lists."""

from __future__ import annotations

from eletrocopilot.engineering.materials import InitialMaterialList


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
        f"- {lista.aviso_preliminar}",
        "- Esta lista nao representa lista de compra definitiva.",
        "- Cabos, protecoes e eletrodutos dependem de fases futuras.",
        "- A NBR 5410 completa nao esta implementada.",
        "- PDF, IA, banco e interface nao sao usados nesta renderizacao.",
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
            f"- Tipo: {lista.projeto.tipo.value}.",
            "",
        ]
    )


def _append_preliminary_items(
    lines: list[str],
    lista: InitialMaterialList,
) -> None:
    lines.extend(["## Itens Preliminares", ""])
    for item in lista.itens_preliminares:
        qualifiers = [
            f"tipo={item.tipo.value}",
            f"quantidade={item.quantidade} {item.unidade}",
            f"origem={item.origem}",
        ]
        if item.ambiente is not None:
            qualifiers.append(f"ambiente={item.ambiente}")
        if item.circuito is not None:
            qualifiers.append(f"circuito={item.circuito}")
        if item.observacao is not None:
            qualifiers.append(f"observacao={item.observacao}")

        lines.append(f"- {item.descricao}: {'; '.join(qualifiers)}.")
    lines.append("")


def _append_conductor_observations(
    lines: list[str],
    lista: InitialMaterialList,
) -> None:
    lines.extend(["## Observacoes sobre Condutores", ""])
    for observacao in lista.observacoes_condutores:
        lines.append(
            "- "
            f"{observacao.identificacao_circuito}: motivo={observacao.motivo}; "
            f"mensagem={observacao.mensagem}."
        )
    lines.append("")


def _append_pending_items(lines: list[str], lista: InitialMaterialList) -> None:
    lines.extend(["## Itens Pendentes", ""])
    lines.append("Itens abaixo nao foram incluidos como materiais finais.")
    lines.append("")
    for item in lista.itens_pendentes:
        lines.append(f"- {item.descricao}: {item.motivo}")
    lines.append("")


def _append_limitations(lines: list[str], lista: InitialMaterialList) -> None:
    lines.extend(["## Limitacoes", ""])
    lines.extend(f"- {item}" for item in lista.limitacoes)
    lines.append("")
