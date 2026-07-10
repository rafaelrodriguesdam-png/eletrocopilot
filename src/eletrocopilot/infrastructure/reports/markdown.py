"""Markdown rendering for structured memorials."""

from __future__ import annotations

from eletrocopilot.engineering.memorial.calculation_ledger import (
    CalculationLedger,
    CalculationStep,
    LedgerValue,
)
from eletrocopilot.engineering.memorial.initial import (
    ConductorSizingMemorialStatusType,
    InitialCalculationMemorial,
)
from eletrocopilot.infrastructure.reports.formatting import (
    format_code_label,
    format_friendly_label,
    format_optional_quantity,
    format_quantity_by_unit,
    format_reason_label,
    format_report_sentence,
    format_temperature_c,
    markdown_table,
)


def renderizar_memorial_markdown(memorial: InitialCalculationMemorial) -> str:
    """Render an initial calculation memorial as Markdown text."""

    if not isinstance(memorial, InitialCalculationMemorial):
        msg = "memorial deve ser InitialCalculationMemorial."
        raise TypeError(msg)

    lines: list[str] = [
        "# Memorial de Cálculo Inicial",
        "",
    ]
    _append_notices(lines, memorial)
    _append_scope(lines)
    _append_normative_base(lines, memorial)
    _append_project(lines, memorial)
    _append_environments(lines, memorial)
    _append_load_forecast(lines, memorial)
    _append_circuits(lines, memorial)
    _append_currents(lines, memorial)
    _append_conductors(lines, memorial)
    _append_limitations(lines, memorial)
    _append_references(lines, memorial)
    _append_ledgers(lines, memorial.ledgers)
    return "\n".join(lines).rstrip() + "\n"


def _append_notices(
    lines: list[str],
    memorial: InitialCalculationMemorial,
) -> None:
    lines.extend(
        [
            "## Avisos e Responsabilidade",
            "",
            f"- {format_report_sentence(memorial.aviso_copiloto)}",
            "- Validação profissional é obrigatória.",
            "- Este memorial não afirma conformidade completa com a NBR 5410.",
            "- PDF ainda não foi implementado.",
            f"- {format_report_sentence(memorial.aviso_dados_protegidos)}",
            "",
        ]
    )


def _append_scope(lines: list[str]) -> None:
    lines.extend(
        [
            "## Escopo do Documento",
            "",
            "- Contrato textual para futuras saídas de PDF e interface.",
            "- Não gera arquivos.",
            "- Não usa IA para cálculos.",
            "- Não acessa banco de dados.",
            "- Não acessa interface.",
            "- Não dimensiona disjuntores.",
            "- Não calcula queda de tensão.",
            (
                "- Não implementa DR, DPS, eletrodutos, diagrama unifilar "
                "ou planta elétrica."
            ),
            "",
        ]
    )


def _append_normative_base(
    lines: list[str],
    memorial: InitialCalculationMemorial,
) -> None:
    lines.extend(
        [
            "## Norma Base Adotada",
            "",
            f"- Norma: {memorial.norma_base.norma}.",
            f"- Edição: {memorial.norma_base.edicao}.",
            f"- Versão corrigida: {memorial.norma_base.versao_corrigida}.",
            (
                "- Identificação: "
                f"{format_report_sentence(memorial.norma_base.identificacao)}."
            ),
            f"- Uso: {format_report_sentence(memorial.norma_base.uso)}.",
            f"- Limitação: {format_report_sentence(memorial.norma_base.limitacao)}.",
            "",
        ]
    )


def _append_project(lines: list[str], memorial: InitialCalculationMemorial) -> None:
    lines.extend(
        [
            "## Identificação do Projeto",
            "",
            f"- Nome: {memorial.projeto.nome}.",
            f"- Tipo: {format_friendly_label(memorial.projeto.tipo)}.",
            (
                "- Tensão padrão: "
                f"{format_optional_quantity(memorial.projeto.tensao_padrao_v)}."
            ),
            "",
        ]
    )


def _append_environments(
    lines: list[str],
    memorial: InitialCalculationMemorial,
) -> None:
    lines.extend(["## Ambientes", ""])
    lines.extend(
        markdown_table(
            ("Ambiente", "Tipo", "Área", "Perímetro"),
            tuple(
                (
                    item.ambiente.nome,
                    format_friendly_label(item.ambiente.tipo),
                    format_quantity_by_unit(item.ambiente.area_m2),
                    format_optional_quantity(item.ambiente.perimetro_m),
                )
                for item in memorial.ambientes
            ),
        )
    )

    lines.extend(["## Cargas Cadastradas", ""])
    if not memorial.cargas:
        lines.append("- Nenhuma carga declarada.")
        lines.append("")
        return
    lines.extend(
        markdown_table(
            (
                "Carga",
                "Ambiente",
                "Tipo",
                "Potência unitária",
                "Quantidade",
                "Potência total",
                "Tensão",
            ),
            tuple(
                (
                    load_item.carga.nome,
                    load_item.ambiente.nome,
                    format_friendly_label(load_item.carga.tipo),
                    format_quantity_by_unit(load_item.carga.potencia_va),
                    str(load_item.carga.quantidade),
                    format_quantity_by_unit(load_item.carga.potencia_total_va()),
                    format_optional_quantity(load_item.carga.tensao_v),
                )
                for load_item in memorial.cargas
            ),
        )
    )


def _append_load_forecast(
    lines: list[str],
    memorial: InitialCalculationMemorial,
) -> None:
    lines.extend(["## Previsão de Carga", ""])
    lines.extend(
        markdown_table(
            (
                "Ambiente",
                "Iluminação",
                "TUG",
                "Potência TUG",
                "TUE/equipamentos",
                "Total",
            ),
            tuple(
                (
                    result.ambiente.nome,
                    format_quantity_by_unit(result.potencia_iluminacao),
                    str(result.quantidade_tug),
                    format_quantity_by_unit(result.potencia_tug),
                    (
                        format_quantity_by_unit(result.potencia_cargas_especificas)
                        if result.potencia_cargas_especificas is not None
                        else "Não declarada"
                    ),
                    format_quantity_by_unit(result.potencia_total),
                )
                for result in memorial.previsao_carga.ambientes
            ),
        )
    )
    total_project = format_quantity_by_unit(memorial.previsao_carga.potencia_total)
    lines.append(f"- Total do projeto: {total_project}.")
    lines.append("")


def _append_circuits(
    lines: list[str],
    memorial: InitialCalculationMemorial,
) -> None:
    lines.extend(["## Divisão Lógica de Circuitos", ""])
    lines.extend(
        markdown_table(
            ("Circuito", "Tipo", "Ambientes", "Potência"),
            tuple(
                (
                    circuito.identificacao,
                    format_friendly_label(circuito.tipo),
                    ", ".join(ambiente.nome for ambiente in circuito.ambientes),
                    format_quantity_by_unit(circuito.potencia_total),
                )
                for circuito in memorial.divisao_circuitos.circuitos
            ),
        )
    )


def _append_currents(
    lines: list[str],
    memorial: InitialCalculationMemorial,
) -> None:
    lines.extend(["## Corrente por Circuito", ""])
    lines.extend(
        markdown_table(
            ("Circuito", "Potência", "Tensão", "Corrente", "Origem da tensão"),
            tuple(
                (
                    corrente.identificacao,
                    format_quantity_by_unit(corrente.potencia_total),
                    format_quantity_by_unit(corrente.tensao),
                    format_quantity_by_unit(corrente.corrente),
                    format_code_label(corrente.origem_tensao),
                )
                for corrente in memorial.correntes_circuitos.circuitos
            ),
        )
    )


def _append_conductors(
    lines: list[str],
    memorial: InitialCalculationMemorial,
) -> None:
    lines.extend(["## Condutores", ""])
    lines.append("### Critérios de Instalação")
    lines.append("")
    lines.extend(
        markdown_table(
            (
                "Circuito",
                "Material",
                "Isolação",
                "Método",
                "Condutores carregados",
                "Tipo de instalação",
                "Temperatura",
            ),
            tuple(
                (
                    preparacao.corrente_circuito.identificacao,
                    format_friendly_label(preparacao.criterios.material),
                    format_friendly_label(preparacao.criterios.tipo_isolacao),
                    format_friendly_label(preparacao.criterios.metodo_instalacao),
                    format_friendly_label(
                        preparacao.criterios.numero_condutores_carregados
                    ),
                    format_friendly_label(preparacao.criterios.tipo_instalacao),
                    format_temperature_c(preparacao.criterios.temperatura_ambiente_c),
                )
                for preparacao in memorial.preparacoes_condutores
            ),
        )
    )
    lines.append("### Status do Dimensionamento")
    lines.append("")
    lines.extend(
        markdown_table(
            ("Circuito", "Status", "Motivo", "Mensagem"),
            tuple(
                (
                    status.identificacao_circuito,
                    _status_label(status.status),
                    format_reason_label(status.motivo),
                    format_report_sentence(status.mensagem),
                )
                for status in memorial.status_dimensionamento_condutores
            ),
        )
    )


def _append_limitations(
    lines: list[str],
    memorial: InitialCalculationMemorial,
) -> None:
    lines.extend(["## Hipóteses e Limitações", ""])
    lines.append("### Hipóteses")
    lines.append("")
    lines.extend(f"- {format_report_sentence(item)}" for item in memorial.hipoteses)
    lines.append("")
    lines.append("### Limitações do MVP")
    lines.append("")
    lines.extend(
        f"- {format_report_sentence(item)}" for item in memorial.limitacoes_mvp
    )
    lines.append("")


def _append_references(
    lines: list[str],
    memorial: InitialCalculationMemorial,
) -> None:
    lines.extend(["## Referências Internas", ""])
    for reference in memorial.referencias_internas:
        lines.append(
            "- "
            f"{reference.codigo}: {format_report_sentence(reference.titulo)} "
            f"({reference.fonte}; {reference.versao})."
        )
    lines.append("")


def _append_ledgers(lines: list[str], ledgers: tuple[CalculationLedger, ...]) -> None:
    lines.extend(["## Rastreabilidade dos Cálculos", ""])
    for ledger in ledgers:
        lines.append(f"### {format_report_sentence(ledger.contexto)}")
        lines.append("")
        for step in ledger.passos:
            _append_step(lines, step)
        lines.append("")


def _append_step(lines: list[str], step: CalculationStep) -> None:
    lines.append(f"- Passo: {format_report_sentence(step.titulo)}.")
    if step.formula is not None:
        lines.append(f"  - Fórmula: `{step.formula.expressao}`.")
    if step.resultado is not None:
        lines.append(f"  - Resultado: {_format_ledger_value(step.resultado)}.")
    if step.regras_aplicadas:
        rules = ", ".join(rule.codigo for rule in step.regras_aplicadas)
        lines.append(f"  - Regras/referências: {rules}.")
    lines.append(
        f"  - Justificativa: {format_report_sentence(step.justificativa_tecnica)}"
    )


def _status_label(status: ConductorSizingMemorialStatusType) -> str:
    if status == ConductorSizingMemorialStatusType.BLOQUEADO:
        return "Pendente"
    if status == ConductorSizingMemorialStatusType.PREPARADO:
        return "Preparado"
    return "Dimensionado preliminar"


def _format_ledger_value(value: LedgerValue) -> str:
    if value.unidade is not None:
        return format_quantity_by_unit(value)
    if isinstance(value.valor, str):
        return format_code_label(value.valor)
    return format_quantity_by_unit(value)
