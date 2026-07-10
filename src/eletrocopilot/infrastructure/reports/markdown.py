"""Markdown rendering for structured memorials."""

from __future__ import annotations

from decimal import Decimal

from eletrocopilot.engineering.memorial.calculation_ledger import (
    CalculationLedger,
    CalculationStep,
    LedgerValue,
    QuantityLike,
)
from eletrocopilot.engineering.memorial.initial import (
    ConductorSizingMemorialStatusType,
    InitialCalculationMemorial,
)


def renderizar_memorial_markdown(memorial: InitialCalculationMemorial) -> str:
    """Render an initial calculation memorial as Markdown text."""

    if not isinstance(memorial, InitialCalculationMemorial):
        msg = "memorial deve ser InitialCalculationMemorial."
        raise TypeError(msg)

    lines: list[str] = [
        "# Memorial de Calculo Inicial",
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
            f"- {memorial.aviso_copiloto}",
            "- Validacao profissional e obrigatoria.",
            "- Este memorial nao afirma conformidade completa com a NBR 5410.",
            "- PDF ainda nao foi implementado.",
            f"- {memorial.aviso_dados_protegidos}",
            "",
        ]
    )


def _append_scope(lines: list[str]) -> None:
    lines.extend(
        [
            "## Escopo do Documento",
            "",
            "- Contrato textual para futuras saidas de PDF e interface.",
            "- Nao gera arquivos.",
            "- Nao usa IA para calculos.",
            "- Nao acessa banco de dados.",
            "- Nao acessa interface.",
            "- Nao dimensiona disjuntores.",
            "- Nao calcula queda de tensao.",
            (
                "- Nao implementa DR, DPS, eletrodutos, diagrama unifilar "
                "ou planta eletrica."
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
            f"- Edicao: {memorial.norma_base.edicao}.",
            f"- Versao corrigida: {memorial.norma_base.versao_corrigida}.",
            f"- Identificacao: {memorial.norma_base.identificacao}.",
            f"- Uso: {memorial.norma_base.uso}.",
            f"- Limitacao: {memorial.norma_base.limitacao}.",
            "",
        ]
    )


def _append_project(lines: list[str], memorial: InitialCalculationMemorial) -> None:
    lines.extend(
        [
            "## Identificacao do Projeto",
            "",
            f"- Nome: {memorial.projeto.nome}.",
            f"- Tipo: {memorial.projeto.tipo.value}.",
            (
                "- Tensao padrao: "
                f"{_format_optional_quantity(memorial.projeto.tensao_padrao_v)}."
            ),
            "",
        ]
    )


def _append_environments(
    lines: list[str],
    memorial: InitialCalculationMemorial,
) -> None:
    lines.extend(["## Ambientes", ""])
    for item in memorial.ambientes:
        ambiente = item.ambiente
        lines.append(
            "- "
            f"{ambiente.nome}: tipo={ambiente.tipo.value}, "
            f"area={_format_quantity(ambiente.area_m2)}, "
            f"perimetro={_format_optional_quantity(ambiente.perimetro_m)}."
        )
    lines.append("")

    lines.extend(["## Cargas Cadastradas", ""])
    if not memorial.cargas:
        lines.append("- Nenhuma carga declarada.")
    for load_item in memorial.cargas:
        carga = load_item.carga
        lines.append(
            "- "
            f"{carga.nome} ({load_item.ambiente.nome}): tipo={carga.tipo.value}, "
            f"potencia unitaria={_format_quantity(carga.potencia_va)}, "
            f"quantidade={carga.quantidade}, "
            f"potencia total={_format_quantity(carga.potencia_total_va())}, "
            f"tensao={_format_optional_quantity(carga.tensao_v)}."
        )
    lines.append("")


def _append_load_forecast(
    lines: list[str],
    memorial: InitialCalculationMemorial,
) -> None:
    lines.extend(["## Previsao de Carga", ""])
    for result in memorial.previsao_carga.ambientes:
        specific_power = (
            _format_quantity(result.potencia_cargas_especificas)
            if result.potencia_cargas_especificas is not None
            else "nao declarada"
        )
        lines.append(
            "- "
            f"{result.ambiente.nome}: iluminacao="
            f"{_format_quantity(result.potencia_iluminacao)}, "
            f"TUG={result.quantidade_tug} ponto(s) / "
            f"{_format_quantity(result.potencia_tug)}, "
            f"TUE/equipamentos={specific_power}, "
            f"total={_format_quantity(result.potencia_total)}."
        )
    total_project = _format_quantity(memorial.previsao_carga.potencia_total)
    lines.append(f"- Total do projeto: {total_project}.")
    lines.append("")


def _append_circuits(
    lines: list[str],
    memorial: InitialCalculationMemorial,
) -> None:
    lines.extend(["## Divisao Logica de Circuitos", ""])
    for circuito in memorial.divisao_circuitos.circuitos:
        ambientes = ", ".join(ambiente.nome for ambiente in circuito.ambientes)
        lines.append(
            "- "
            f"{circuito.identificacao}: tipo={circuito.tipo.value}, "
            f"ambientes={ambientes}, "
            f"potencia={_format_quantity(circuito.potencia_total)}."
        )
    lines.append("")


def _append_currents(
    lines: list[str],
    memorial: InitialCalculationMemorial,
) -> None:
    lines.extend(["## Corrente por Circuito", ""])
    for corrente in memorial.correntes_circuitos.circuitos:
        lines.append(
            "- "
            f"{corrente.identificacao}: potencia="
            f"{_format_quantity(corrente.potencia_total)}, "
            f"tensao={_format_quantity(corrente.tensao)}, "
            f"corrente={_format_quantity(corrente.corrente)}, "
            f"origem_tensao={corrente.origem_tensao}."
        )
    lines.append("")


def _append_conductors(
    lines: list[str],
    memorial: InitialCalculationMemorial,
) -> None:
    lines.extend(["## Condutores", ""])
    lines.append("### Criterios de Instalacao")
    lines.append("")
    for preparacao in memorial.preparacoes_condutores:
        criterios = preparacao.criterios
        lines.append(
            "- "
            f"{preparacao.corrente_circuito.identificacao}: "
            f"material={criterios.material.value}, "
            f"isolacao={criterios.tipo_isolacao.value}, "
            f"metodo={criterios.metodo_instalacao.value}, "
            "condutores_carregados="
            f"{criterios.numero_condutores_carregados.value}, "
            f"tipo_instalacao={criterios.tipo_instalacao.value}, "
            f"temperatura={criterios.temperatura_ambiente_c} C."
        )
    lines.append("")
    lines.append("### Status do Dimensionamento")
    lines.append("")
    for status in memorial.status_dimensionamento_condutores:
        label = _status_label(status.status)
        lines.append(
            "- "
            f"{status.identificacao_circuito}: {label}; "
            f"motivo={status.motivo}; mensagem={status.mensagem}."
        )
    lines.append("")


def _append_limitations(
    lines: list[str],
    memorial: InitialCalculationMemorial,
) -> None:
    lines.extend(["## Hipoteses e Limitacoes", ""])
    lines.append("### Hipoteses")
    lines.append("")
    lines.extend(f"- {item}" for item in memorial.hipoteses)
    lines.append("")
    lines.append("### Limitacoes do MVP")
    lines.append("")
    lines.extend(f"- {item}" for item in memorial.limitacoes_mvp)
    lines.append("")


def _append_references(
    lines: list[str],
    memorial: InitialCalculationMemorial,
) -> None:
    lines.extend(["## Referencias Internas", ""])
    for reference in memorial.referencias_internas:
        lines.append(
            "- "
            f"{reference.codigo}: {reference.titulo} "
            f"({reference.fonte}; {reference.versao})."
        )
    lines.append("")


def _append_ledgers(lines: list[str], ledgers: tuple[CalculationLedger, ...]) -> None:
    lines.extend(["## Calculation Ledger", ""])
    for ledger in ledgers:
        lines.append(f"### {ledger.contexto}")
        lines.append("")
        for step in ledger.passos:
            _append_step(lines, step)
        lines.append("")


def _append_step(lines: list[str], step: CalculationStep) -> None:
    lines.append(f"- Passo: {step.titulo}.")
    if step.formula is not None:
        lines.append(f"  - Formula: `{step.formula.expressao}`.")
    if step.resultado is not None:
        lines.append(f"  - Resultado: {_format_ledger_value(step.resultado)}.")
    if step.regras_aplicadas:
        rules = ", ".join(rule.codigo for rule in step.regras_aplicadas)
        lines.append(f"  - Regras/referencias: {rules}.")
    lines.append(f"  - Justificativa: {step.justificativa_tecnica}")


def _status_label(status: ConductorSizingMemorialStatusType) -> str:
    if status == ConductorSizingMemorialStatusType.BLOQUEADO:
        return "bloqueado"
    if status == ConductorSizingMemorialStatusType.PREPARADO:
        return "preparado"
    return "dimensionado preliminar"


def _format_optional_quantity(quantity: QuantityLike | None) -> str:
    if quantity is None:
        return "nao informado"
    return _format_quantity(quantity)


def _format_quantity(quantity: QuantityLike) -> str:
    return f"{_format_decimal(quantity.valor)} {quantity.unidade}".strip()


def _format_ledger_value(value: LedgerValue) -> str:
    formatted = _format_decimal(value.valor)
    if value.unidade is not None:
        return f"{formatted} {value.unidade}"
    return formatted


def _format_decimal(value: Decimal | str) -> str:
    if isinstance(value, str):
        return value
    return format(value, "f")
