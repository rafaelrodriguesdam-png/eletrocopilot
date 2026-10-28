"""Markdown rendering for structured memorials."""

from __future__ import annotations

from eletrocopilot.engineering.memorial.calculation_ledger import (
    CalculationLedger,
    CalculationStep,
    LedgerValue,
)
from eletrocopilot.engineering.memorial.initial import (
    COPILOT_NOTICE,
    PROTECTED_DATA_NOTICE,
    ConductorSizingMemorialStatus,
    ConductorSizingMemorialStatusType,
    InitialCalculationMemorial,
)
from eletrocopilot.infrastructure.reports.formatting import (
    escape_markdown_user_text,
    format_code_label,
    format_count_pt,
    format_friendly_label,
    format_optional_quantity,
    format_quantity_by_unit,
    format_reason_label,
    format_report_sentence,
    format_temperature_c,
    markdown_table,
)
from eletrocopilot.infrastructure.reports.outlet_points import (
    render_outlet_point_evidence,
)


def renderizar_memorial_markdown(memorial: InitialCalculationMemorial) -> str:
    """Render an initial calculation memorial as Markdown text."""

    if not isinstance(memorial, InitialCalculationMemorial):
        msg = "memorial deve ser InitialCalculationMemorial."
        raise TypeError(msg)

    lines: list[str] = [
        "# Memorial descritivo e de cálculo preliminar",
        "",
    ]
    _append_project(lines, memorial)
    _append_scope(lines, memorial)
    _append_environments_and_loads(lines, memorial)
    _append_load_forecast(lines, memorial)
    _append_circuits(lines, memorial)
    _append_currents(lines, memorial)
    _append_conductors(lines, memorial)
    _append_limitations(lines, memorial)
    _append_conclusion(lines)
    _append_references(lines, memorial)
    _append_ledgers(lines, memorial.ledgers)
    return "\n".join(lines).rstrip() + "\n"


def _append_project(lines: list[str], memorial: InitialCalculationMemorial) -> None:
    lines.extend(
        [
            "## 1. Identificação do projeto",
            "",
            f"- Nome: {escape_markdown_user_text(memorial.projeto.nome)}.",
            f"- Tipo: {format_friendly_label(memorial.projeto.tipo)}.",
            (
                "- Tensão padrão: "
                f"{format_optional_quantity(memorial.projeto.tensao_padrao_v)}."
            ),
            f"- Norma de referência: {memorial.norma_base.norma}.",
            f"- Edição: {memorial.norma_base.edicao}.",
            f"- Versão corrigida: {memorial.norma_base.versao_corrigida}.",
            "",
        ]
    )


def _append_scope(
    lines: list[str],
    memorial: InitialCalculationMemorial,
) -> None:
    # These two fields are internal notices, never interpolated project names.
    # Translate only the exact built-in notice; preserve custom text verbatim.
    notices = {
        COPILOT_NOTICE: (
            "O EletroCopilot é um copiloto técnico para organização e rastreabilidade "
            "de cálculos determinísticos. Ele não substitui validação profissional."
        ),
        PROTECTED_DATA_NOTICE: (
            "Dados normativos protegidos não são copiados no código; condutores "
            "permanecem bloqueados sem parametrização oficial/licenciada."
        ),
    }
    copilot_notice = notices.get(memorial.aviso_copiloto, memorial.aviso_copiloto)
    protected_notice = notices.get(
        memorial.aviso_dados_protegidos, memorial.aviso_dados_protegidos
    )
    lines.extend(
        [
            "## 2. Escopo, premissas e responsabilidade",
            "",
            f"- {copilot_notice}",
            "- Validação profissional é obrigatória.",
            "- Este memorial não afirma conformidade completa com a NBR 5410.",
            f"- {protected_notice}",
            (
                "- PDF, IA, banco de dados e interface não são executados por "
                "esta renderização."
            ),
            (
                "- Disjuntores, queda de tensão, DR, DPS e eletrodutos não "
                "foram dimensionados."
            ),
            "",
        ]
    )


def _append_environments_and_loads(
    lines: list[str],
    memorial: InitialCalculationMemorial,
) -> None:
    lines.extend(["## 3. Ambientes e cargas cadastradas", ""])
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

    lines.append("### Cargas específicas/TUE")
    lines.append("")
    if not memorial.cargas:
        lines.append("Nenhuma carga específica/TUE foi cadastrada neste projeto.")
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
    lines.extend(["## 4. Previsão de carga por ambiente", ""])
    lines.extend(
        markdown_table(
            (
                "Ambiente",
                "Iluminação",
                "Tomadas de uso geral",
                "Potência TUG",
                "Cargas específicas",
                "Total",
            ),
            tuple(
                (
                    result.ambiente.nome,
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
    total_project = format_quantity_by_unit(memorial.previsao_carga.potencia_total)
    lines.append(f"- Potência aparente total prevista: {total_project}.")
    lines.append("")


def _append_circuits(
    lines: list[str],
    memorial: InitialCalculationMemorial,
) -> None:
    lines.extend(["## 5. Circuitos preliminares", ""])
    lines.append(
        "Os circuitos abaixo representam agrupamento lógico preliminar. Eles não "
        "são materiais físicos e não definem cabo, proteção ou queda de tensão."
    )
    lines.append("")
    lines.extend(
        markdown_table(
            ("Circuito", "Tipo", "Ambientes", "Potência prevista"),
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
    lines.extend(["## 6. Correntes calculadas", ""])
    lines.append(
        "A corrente aparente foi calculada para os circuitos preliminares já "
        "listados. Esta etapa não escolhe proteção, condutor ou eletroduto."
    )
    lines.append("")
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
    lines.extend(["## 7. Situação dos condutores", ""])
    lines.append("Seção do condutor: não dimensionada.")
    lines.append(
        "Seleção bloqueada até que os critérios e dados normativos necessários "
        "estejam disponíveis e validados."
    )
    lines.append("")
    lines.append("### Critérios de instalação registrados")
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
    lines.append("### Bloqueios de dimensionamento")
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
                for status in memorial.status_dimensionamento_condutores
            ),
        )
    )


def _append_limitations(
    lines: list[str],
    memorial: InitialCalculationMemorial,
) -> None:
    lines.extend(["## 8. Hipóteses e limitações", ""])
    lines.append("### Hipóteses adotadas")
    lines.append("")
    lines.extend(f"- {format_report_sentence(item)}" for item in memorial.hipoteses)
    lines.append("")
    lines.append("### Limitações do MVP")
    lines.append("")
    lines.extend(
        f"- {format_report_sentence(item)}" for item in memorial.limitacoes_mvp
    )
    lines.append("")


def _append_conclusion(lines: list[str]) -> None:
    lines.extend(
        [
            "## 9. Conclusão preliminar",
            "",
            (
                "O memorial organiza os resultados determinísticos disponíveis para "
                "revisão técnica. A entrega ainda não representa projeto executivo "
                "nem substitui validação profissional."
            ),
            "",
        ]
    )


def _append_references(
    lines: list[str],
    memorial: InitialCalculationMemorial,
) -> None:
    lines.extend(["## Apêndice A - Referências internas", ""])
    for reference in memorial.referencias_internas:
        lines.append(
            "- "
            f"{reference.codigo}: {format_report_sentence(reference.titulo)} "
            f"({reference.fonte}; {reference.versao})."
        )
    lines.append("")


def _append_ledgers(lines: list[str], ledgers: tuple[CalculationLedger, ...]) -> None:
    lines.extend(["## Apêndice B - Calculation Ledger", ""])
    lines.append(
        "O Calculation Ledger abaixo preserva entradas, fórmulas, regras internas, "
        "resultados e justificativas técnicas dos cálculos determinísticos."
    )
    lines.append("")
    for ledger in ledgers:
        lines.append(
            f"### {escape_markdown_user_text(format_report_sentence(ledger.contexto))}"
        )
        lines.append("")
        for step in ledger.passos:
            _append_step(lines, step)
        lines.append("")


def _append_step(lines: list[str], step: CalculationStep) -> None:
    title = escape_markdown_user_text(format_report_sentence(step.titulo))
    lines.append(f"- Passo: {title}.")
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


def _status_label(status: ConductorSizingMemorialStatus) -> str:
    if status.status == ConductorSizingMemorialStatusType.BLOQUEADO:
        return "Pendente"
    if status.status == ConductorSizingMemorialStatusType.PREPARADO:
        return "Preparado"
    return "Dimensionado preliminar"


def _format_ledger_value(value: LedgerValue) -> str:
    if value.unidade is not None:
        return format_quantity_by_unit(value)
    if isinstance(value.valor, str):
        return format_code_label(value.valor)
    return format_quantity_by_unit(value)
