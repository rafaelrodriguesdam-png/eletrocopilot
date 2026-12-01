"""Markdown rendering for consolidated report packages."""

from __future__ import annotations

from enum import StrEnum

from eletrocopilot.engineering.materials import (
    MaterialListItemType,
    PreliminaryMaterialItem,
)
from eletrocopilot.engineering.memorial.calculation_ledger import (
    CalculationLedger,
    CalculationStep,
    LedgerValue,
)
from eletrocopilot.engineering.memorial.initial import (
    ConductorSizingMemorialStatus,
    ConductorSizingMemorialStatusType,
)
from eletrocopilot.engineering.reports import InitialReportPackage
from eletrocopilot.infrastructure.reports.formatting import (
    escape_markdown_user_text,
    format_code_label,
    format_count_pt,
    format_datetime_br,
    format_friendly_label,
    format_memorial_formula,
    format_optional_quantity,
    format_quantity_by_unit,
    format_reason_label,
    format_report_sentence,
    markdown_table,
)
from eletrocopilot.infrastructure.reports.outlet_points import (
    render_outlet_point_evidence,
)


def renderizar_pacote_relatorios_markdown(pacote: InitialReportPackage) -> str:
    """Render a consolidated report package as Markdown text."""

    if not isinstance(pacote, InitialReportPackage):
        msg = "pacote deve ser InitialReportPackage."
        raise TypeError(msg)

    lines: list[str] = [
        "# Relatório preliminar do projeto elétrico",
        "",
    ]
    _append_project_identification(lines, pacote)
    _append_executive_summary(lines, pacote)
    _append_scope_and_limitations(lines, pacote)
    _append_environment_forecast(lines, pacote)
    _append_specific_loads(lines, pacote)
    _append_preliminary_circuits(lines, pacote)
    _append_current_summary(lines, pacote)
    _append_conductor_status(lines, pacote)
    _append_preliminary_survey(lines, pacote)
    _append_technical_notes(lines, pacote)
    _append_traceability(lines, pacote)
    return "\n".join(lines).rstrip() + "\n"


def _append_project_identification(
    lines: list[str],
    pacote: InitialReportPackage,
) -> None:
    memorial = pacote.memorial_calculo
    specific_load_count = len(memorial.cargas)
    circuit_count = len(memorial.divisao_circuitos.circuitos)
    specific_load_label = format_count_pt(
        specific_load_count,
        "carga específica",
        "cargas específicas",
    )
    circuit_label = format_count_pt(circuit_count, "circuito", "circuitos")

    lines.extend(
        [
            "## 1. Identificação do projeto",
            "",
            f"- Nome do projeto: {escape_markdown_user_text(pacote.projeto.nome)}.",
            f"- Gerado em: {format_datetime_br(pacote.gerado_em)}.",
            (
                "- Tensão padrão: "
                f"{format_optional_quantity(pacote.projeto.tensao_padrao_v)}."
            ),
            (
                "- Ambientes cadastrados: "
                f"{format_count_pt(len(memorial.ambientes), 'ambiente', 'ambientes')}."
            ),
            ("- Cargas específicas/TUE cadastradas: " f"{specific_load_label}."),
            (
                "- Potência aparente total prevista: "
                f"{format_quantity_by_unit(memorial.previsao_carga.potencia_total)}."
            ),
            ("- Circuitos preliminares: " f"{circuit_label}."),
            "",
        ]
    )


def _append_executive_summary(
    lines: list[str],
    pacote: InitialReportPackage,
) -> None:
    memorial = pacote.memorial_calculo
    preliminary_circuit_label = format_count_pt(
        len(memorial.divisao_circuitos.circuitos),
        "circuito preliminar",
        "circuitos preliminares",
    )
    blocked_count = sum(
        1
        for status in memorial.status_dimensionamento_condutores
        if status.status == ConductorSizingMemorialStatusType.BLOQUEADO
    )

    lines.extend(
        [
            "## 2. Resumo executivo",
            "",
            (
                "Este documento reúne os resultados preliminares já calculados "
                "pelo EletroCopilot para apoiar revisão técnica do projeto."
            ),
            "",
            (
                "- Foram cadastrados "
                f"{format_count_pt(len(memorial.ambientes), 'ambiente', 'ambientes')} "
                "e gerada a previsão de carga correspondente."
            ),
            (
                "- A potência aparente total prevista é "
                f"{format_quantity_by_unit(memorial.previsao_carga.potencia_total)}."
            ),
            ("- A divisão lógica gerou " f"{preliminary_circuit_label}."),
            (
                "- Condutores pendentes: "
                f"{format_count_pt(blocked_count, 'circuito', 'circuitos')} "
                "sem seção final dimensionada."
            ),
            "",
        ]
    )


def _append_scope_and_limitations(
    lines: list[str],
    pacote: InitialReportPackage,
) -> None:
    norma = pacote.norma_base
    lines.extend(
        [
            "## 3. Premissas, escopo e limitações",
            "",
            (
                "- O EletroCopilot é um copiloto técnico e não substitui "
                "validação profissional."
            ),
            "- O relatório é preliminar e não representa projeto executivo pronto.",
            (
                f"- Referência normativa: {norma.norma}:{norma.edicao}, "
                f"versão corrigida {norma.versao_corrigida}."
            ),
            f"- Versão da política interna: {pacote.versao_politica_interna}.",
            "- A NBR 5410 completa não está implementada.",
            "- Dados normativos protegidos não são copiados no código.",
            (
                "- Condutores seguem bloqueados sem dados oficiais/licenciados "
                "completos e validados."
            ),
            (
                "- Disjuntores, queda de tensão, DR, DPS e eletrodutos não "
                "foram dimensionados."
            ),
            (
                "- PDF, IA, banco de dados, login e deploy não foram "
                "implementados por este relatório."
            ),
            "",
        ]
    )


def _append_environment_forecast(
    lines: list[str],
    pacote: InitialReportPackage,
) -> None:
    memorial = pacote.memorial_calculo

    lines.extend(["## 4. Ambientes e previsão de cargas", ""])
    lines.extend(
        markdown_table(
            (
                "Ambiente",
                "Área",
                "Perímetro",
                "Iluminação",
                "TUG",
                "Potência TUG",
                "Cargas específicas",
                "Total",
            ),
            tuple(
                (
                    result.ambiente.nome,
                    format_quantity_by_unit(result.ambiente.area_m2),
                    format_optional_quantity(result.ambiente.perimetro_m),
                    format_quantity_by_unit(result.potencia_iluminacao),
                    format_count_pt(result.quantidade_tug, "ponto", "pontos"),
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

    lines.extend(render_outlet_point_evidence(memorial.previsao_carga))


def _append_specific_loads(
    lines: list[str],
    pacote: InitialReportPackage,
) -> None:
    cargas = pacote.memorial_calculo.cargas

    lines.extend(["## 5. Cargas específicas cadastradas", ""])
    lines.append(
        "Tomada de Uso Específico (TUE) e equipamentos específicos são tratados "
        "como cargas declaradas pelo projetista."
    )
    lines.append("")
    if not cargas:
        lines.append("Nenhuma carga específica/TUE foi cadastrada neste projeto.")
        lines.append("")
        return

    lines.extend(
        markdown_table(
            (
                "Ambiente",
                "Equipamento",
                "Tipo",
                "Potência unitária",
                "Quantidade",
                "Potência total",
                "Tensão",
            ),
            tuple(
                (
                    item.ambiente.nome,
                    item.carga.nome,
                    format_friendly_label(item.carga.tipo),
                    format_quantity_by_unit(item.carga.potencia_va),
                    str(item.carga.quantidade),
                    format_quantity_by_unit(item.carga.potencia_total_va()),
                    format_optional_quantity(item.carga.tensao_v),
                )
                for item in cargas
            ),
        )
    )


def _append_preliminary_circuits(
    lines: list[str],
    pacote: InitialReportPackage,
) -> None:
    memorial = pacote.memorial_calculo
    current_by_id = {
        corrente.identificacao: corrente
        for corrente in memorial.correntes_circuitos.circuitos
    }
    status_by_id = _conductor_status_by_id(pacote)

    lines.extend(["## 6. Circuitos preliminares", ""])
    lines.append(
        "Circuitos preliminares são agrupamentos lógicos de cargas. Eles não "
        "são materiais físicos de compra."
    )
    lines.append("")
    lines.extend(
        markdown_table(
            (
                "Circuito",
                "Descrição",
                "Tipo",
                "Ambientes ou cargas",
                "Potência",
                "Tensão",
                "Corrente calculada",
                "Situação do condutor",
            ),
            tuple(
                (
                    circuito.identificacao,
                    _format_circuit_type_description(circuito.tipo),
                    format_friendly_label(circuito.tipo),
                    ", ".join(ambiente.nome for ambiente in circuito.ambientes),
                    format_quantity_by_unit(circuito.potencia_total),
                    format_quantity_by_unit(
                        current_by_id[circuito.identificacao].tensao
                    ),
                    format_quantity_by_unit(
                        current_by_id[circuito.identificacao].corrente
                    ),
                    _conductor_status_text(status_by_id[circuito.identificacao]),
                )
                for circuito in memorial.divisao_circuitos.circuitos
            ),
        )
    )


def _append_current_summary(
    lines: list[str],
    pacote: InitialReportPackage,
) -> None:
    current_count = len(pacote.memorial_calculo.correntes_circuitos.circuitos)
    current_count_label = format_count_pt(
        current_count,
        "corrente de circuito registrada",
        "correntes de circuito registradas",
    )

    lines.extend(["## 7. Correntes calculadas", ""])
    lines.append(
        "As correntes calculadas aparecem na tabela de circuitos preliminares "
        "para evitar repetição de linhas idênticas."
    )
    lines.append("- " f"{current_count_label} no Calculation Ledger.")
    lines.append(
        "- A corrente calculada não implica seleção automática de proteção, "
        "condutor, DR, DPS ou eletroduto."
    )
    lines.append("")


def _append_conductor_status(
    lines: list[str],
    pacote: InitialReportPackage,
) -> None:
    statuses = pacote.memorial_calculo.status_dimensionamento_condutores

    lines.extend(["## 8. Situação do dimensionamento de condutores", ""])
    lines.append("Seção do condutor: não dimensionada.")
    lines.append(
        "Seleção bloqueada até que os critérios e dados normativos necessários "
        "estejam disponíveis e validados."
    )
    lines.append("")
    lines.extend(
        markdown_table(
            ("Circuito", "Status", "Motivo", "Mensagem"),
            tuple(
                (
                    status.identificacao_circuito,
                    _status_label(status),
                    format_reason_label(status.motivo),
                    format_report_sentence(status.mensagem),
                )
                for status in statuses
            ),
        )
    )


def _append_preliminary_survey(
    lines: list[str],
    pacote: InitialReportPackage,
) -> None:
    lista = pacote.lista_materiais
    lighting_items = _items_by_type(
        lista.itens_preliminares, MaterialListItemType.PONTO_ILUMINACAO
    )
    tug_items = _items_by_type(lista.itens_preliminares, MaterialListItemType.PONTO_TUG)
    specific_items = _items_by_type(
        lista.itens_preliminares, MaterialListItemType.CARGA_ESPECIFICA
    )
    circuit_items = _items_by_type(
        lista.itens_preliminares, MaterialListItemType.CIRCUITO_SUGERIDO
    )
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

    lines.extend(["## 9. Levantamento preliminar de pontos, cargas e circuitos", ""])
    lines.append("### 9.1 Pontos previstos")
    lines.append("")
    lines.extend(
        [
            f"- {lighting_count_label}.",
            f"- {tug_count_label}.",
            f"- {specific_count_label}.",
            "",
        ]
    )
    lines.append("### 9.2 Cargas específicas")
    lines.append("")
    if specific_items:
        for item in specific_items:
            description = escape_markdown_user_text(
                _format_specific_load_description(item)
            )
            environment = escape_markdown_user_text(
                item.ambiente or "ambiente não informado"
            )
            lines.append(
                "- "
                f"{format_count_pt(item.quantidade, 'unidade', 'unidades')} - "
                f"{description} "
                f"({environment})."
            )
    else:
        lines.append("Nenhuma carga específica/TUE foi cadastrada neste projeto.")
    lines.append("")

    lines.append("### 9.3 Circuitos preliminares")
    lines.append("")
    for item in circuit_items:
        lines.append(
            "- " f"{item.circuito or 'Circuito'}: {_format_circuit_description(item)}."
        )
    lines.append("")

    lines.append("### 9.4 Materiais ainda não quantificados")
    lines.append("")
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


def _append_technical_notes(
    lines: list[str],
    pacote: InitialReportPackage,
) -> None:
    unique_limitations = [
        item
        for item in dict.fromkeys(pacote.limitacoes_mvp)
        if "NBR 5410 completa" not in item
    ]

    lines.extend(["## 10. Observações técnicas", ""])
    for item in unique_limitations[:8]:
        lines.append(f"- {format_report_sentence(item)}")
    lines.append("")


def _append_traceability(
    lines: list[str],
    pacote: InitialReportPackage,
) -> None:
    lines.extend(["## 11. Apêndice de rastreabilidade", ""])
    lines.append(
        "Esta seção concentra identificadores internos, referências ECOP-* e "
        "Calculation Ledger para auditoria técnica."
    )
    lines.append("")
    lines.append("### Referências internas")
    lines.append("")
    for reference in pacote.referencias_internas:
        lines.append(
            "- "
            f"{reference.codigo}: {format_report_sentence(reference.titulo)} "
            f"({reference.fonte}; {reference.versao})."
        )
    lines.append("")
    lines.append("### Calculation Ledger")
    lines.append("")
    for ledger in pacote.memorial_calculo.ledgers:
        _append_ledger(lines, ledger)


def _append_ledger(lines: list[str], ledger: CalculationLedger) -> None:
    lines.append(
        f"#### {escape_markdown_user_text(format_report_sentence(ledger.contexto))}"
    )
    lines.append("")
    for step in ledger.passos:
        _append_step(lines, step)
    lines.append("")


def _append_step(lines: list[str], step: CalculationStep) -> None:
    title = escape_markdown_user_text(format_report_sentence(step.titulo))
    lines.append(f"- Passo: {title}.")
    if step.formula is not None:
        expression = format_memorial_formula(step.formula.expressao)
        lines.append(f"  - Fórmula: `{expression}`.")
    if step.resultado is not None:
        lines.append(f"  - Resultado: {_format_ledger_value(step.resultado)}.")
    if step.regras_aplicadas:
        rules = ", ".join(rule.codigo for rule in step.regras_aplicadas)
        lines.append(f"  - Regras/referências: {rules}.")
    lines.append(
        f"  - Justificativa: {format_report_sentence(step.justificativa_tecnica)}"
    )


def _conductor_status_by_id(
    pacote: InitialReportPackage,
) -> dict[str, ConductorSizingMemorialStatus]:
    return {
        status.identificacao_circuito: status
        for status in pacote.memorial_calculo.status_dimensionamento_condutores
    }


def _conductor_status_text(status: ConductorSizingMemorialStatus) -> str:
    if status.status == ConductorSizingMemorialStatusType.BLOQUEADO:
        return "Seção do condutor: não dimensionada"
    return _status_label(status)


def _status_label(status: ConductorSizingMemorialStatus) -> str:
    if status.status == ConductorSizingMemorialStatusType.BLOQUEADO:
        return "Pendente"
    if status.status == ConductorSizingMemorialStatusType.PREPARADO:
        return "Preparado"
    return "Dimensionado preliminar"


def _items_by_type(
    items: tuple[PreliminaryMaterialItem, ...],
    item_type: MaterialListItemType,
) -> tuple[PreliminaryMaterialItem, ...]:
    return tuple(item for item in items if item.tipo == item_type)


def _sum_quantity(items: tuple[PreliminaryMaterialItem, ...]) -> int:
    return sum(item.quantidade for item in items)


def _strip_specific_load_prefix(value: str) -> str:
    for prefix in ("Carga especifica/TUE - ", "Carga específica/TUE - "):
        if value.startswith(prefix):
            return value[len(prefix) :]
    return value


def _format_circuit_description(item: PreliminaryMaterialItem) -> str:
    return (
        format_report_sentence(item.descricao)
        .replace("Circuito sugerido", "Circuito preliminar")
        .replace("(iluminacao)", "(iluminação)")
        .replace("(tomadas_uso_geral)", "(tomadas de uso geral)")
        .replace("(uso_especifico)", "(uso específico)")
    )


def _format_circuit_type_description(tipo: StrEnum) -> str:
    return f"Circuito preliminar de {format_friendly_label(tipo).casefold()}"


def _format_specific_load_description(item: PreliminaryMaterialItem) -> str:
    return _strip_specific_load_prefix(format_report_sentence(item.descricao))


def _format_ledger_value(value: LedgerValue) -> str:
    if value.unidade is not None:
        return format_quantity_by_unit(value)
    if isinstance(value.valor, str):
        return format_code_label(value.valor)
    return format_quantity_by_unit(value)
