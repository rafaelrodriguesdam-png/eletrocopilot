"""Convert the same ready evaluation as the table/CSV into a plain report input."""

from __future__ import annotations

from decimal import Decimal

from eletrocopilot.engineering.memorial.calculation_ledger import CalculationStep
from eletrocopilot.infrastructure.reports.voltage_drop_document import (
    VoltageDropDocument,
    VoltageDropReportCircuit,
    VoltageDropReportSection,
)
from eletrocopilot.presentation.streamlit.voltage_drop_csv import (
    VOLTAGE_DROP_CSV_HEADERS,
    _outcome_data,
)
from eletrocopilot.presentation.streamlit.voltage_drop_flow import (
    StreamlitVoltageDropEvaluation,
)


def _text(value: Decimal | str | None) -> str:
    if isinstance(value, Decimal):
        return format(value, "f").replace(".", ",")
    return value if value is not None else "Não informado"


def build_voltage_drop_document(
    project_name: str, evaluation: StreamlitVoltageDropEvaluation
) -> VoltageDropDocument:
    """Copy effective values without applying CSV escaping or invoking the engine."""
    circuits = []
    for outcome in sorted(evaluation.circuitos, key=lambda x: x.identificacao_circuito):
        # The shared ready-record projection supplies the exact same labels and
        # full Decimal strings. It neither writes CSV nor neutralizes PDF text.
        data = _outcome_data(outcome)
        summary = tuple(
            (key, data.get(key, "Não disponível"))
            for key in VOLTAGE_DROP_CSV_HEADERS[2:7]
        )
        effective: tuple[tuple[str, str], ...] = ()
        steps: tuple[VoltageDropReportSection, ...] = ()
        if outcome.resultado is not None:
            effective = tuple(
                (
                    key,
                    data.get(key)
                    or (
                        "Não se aplica"
                        if key == "Justificativa de X zero"
                        else "Não informado"
                    ),
                )
                for key in VOLTAGE_DROP_CSV_HEADERS[7:32]
            )
            steps = tuple(_step(step) for step in outcome.resultado.ledger.passos)
        circuits.append(
            VoltageDropReportCircuit(
                outcome.identificacao_circuito, summary, effective, steps
            )
        )
    return VoltageDropDocument(
        project_name, tuple(circuits), tuple(sorted(evaluation.parametros_orfaos))
    )


def _step(step: CalculationStep) -> VoltageDropReportSection:
    fields = [("Justificativa técnica", step.justificativa_tecnica)]
    if step.formula is not None:
        fields.extend(
            (
                ("Expressão", step.formula.expressao),
                ("Variáveis", ", ".join(step.formula.variaveis) or "Não informado"),
                ("Descrição da fórmula", _text(step.formula.descricao)),
            )
        )
    else:
        fields.append(("Fórmula", "Não se aplica"))
    for value in step.entradas:
        fields.extend(
            (
                ("Entrada: " + value.nome, _text(value.valor)),
                ("Unidade: " + value.nome, value.unidade or "Não se aplica"),
                ("Descrição: " + value.nome, _text(value.descricao)),
            )
        )
    if step.resultado is not None:
        value = step.resultado
        fields.extend(
            (
                ("Resultado: " + value.nome, _text(value.valor)),
                ("Unidade do resultado", value.unidade or "Não se aplica"),
                ("Descrição do resultado", _text(value.descricao)),
            )
        )
    else:
        fields.append(("Resultado", "Não se aplica"))
    for rule in step.regras_aplicadas:
        fields.extend(
            (
                ("Código da referência", rule.codigo),
                ("Fonte da referência", rule.fonte),
                ("Título da referência", _text(rule.titulo)),
                ("Versão da referência", _text(rule.versao)),
                ("Edição da fonte", _text(rule.edicao_fonte)),
                ("Justificativa da referência", _text(rule.justificativa)),
            )
        )
    fields.append(("Observações", _text(step.observacoes)))
    return VoltageDropReportSection(step.titulo, tuple(fields))
