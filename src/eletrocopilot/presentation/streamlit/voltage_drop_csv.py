"""Input/output snapshot for a ready voltage-drop evaluation; no calculation."""

from __future__ import annotations

from decimal import Decimal

from eletrocopilot.engineering.voltage_drop import FORMULA_SOURCE
from eletrocopilot.engineering.voltage_drop.connections import CircuitVoltageDropOutcome
from eletrocopilot.presentation.streamlit.csv_export import _write_csv
from eletrocopilot.presentation.streamlit.voltage_drop_flow import (
    StreamlitVoltageDropEvaluation,
)
from eletrocopilot.presentation.streamlit.voltage_drop_labels import (
    VOLTAGE_DROP_COMPARISON_LABELS,
    VOLTAGE_DROP_REASON_LABELS,
    VOLTAGE_DROP_STATE_LABELS,
)

VOLTAGE_DROP_CSV_FILE_NAME = "queda-tensao-trechos.csv"
VOLTAGE_DROP_CSV_NOTICE = (
    "Estimativa acadêmica somente do trecho quadro-carga equivalente. "
    "Não representa queda acumulada, conformidade NBR 5410 ou cabo final."
)
VOLTAGE_DROP_CSV_HEADERS = (
    "Registro",
    "Circuito",
    "Situação da queda",
    "Orientação",
    "Queda estimada (V)",
    "Queda estimada (%)",
    "Comparação do trecho",
    "Fases utilizadas",
    "Neutro utilizado",
    "Origem da corrente e tensão",
    "Corrente da ligação (A)",
    "Tensão da ligação (V)",
    "Comprimento de ida (m)",
    "R por condutor (Ω/km)",
    "X por condutor (Ω/km)",
    "Fator de deslocamento cos φ",
    "Material do cabo de referência",
    "Seção de referência (mm²)",
    "Identificação do cabo de referência",
    "Temperatura do condutor (°C)",
    "Frequência dos parâmetros (Hz)",
    "Disposição dos condutores",
    "Fonte dos parâmetros",
    "Revisão da fonte",
    "Justificativa de X zero",
    "Hipótese do modelo",
    "Justificativa da hipótese",
    "Limite declarado do trecho (%)",
    "Referência do limite",
    "Justificativa do limite no trecho",
    "Modelo",
    "Fonte da fórmula",
    "Aviso de escopo",
)


def export_voltage_drop_csv(evaluation: StreamlitVoltageDropEvaluation) -> bytes:
    """Serialize only effective results, with blank numbers for unavailable rows.

    The owning page checks residential freshness before obtaining this ready
    evaluation. This exporter accepts no project, plan, settings or old currents
    from which it could rerun or infer an electrical result.
    """
    rows: list[tuple[object, ...]] = [VOLTAGE_DROP_CSV_HEADERS]
    for outcome in sorted(
        evaluation.circuitos, key=lambda item: item.identificacao_circuito
    ):
        data = _outcome_data(outcome)
        rows.append(tuple(data.get(header, "") for header in VOLTAGE_DROP_CSV_HEADERS))
    for identifier in sorted(evaluation.parametros_orfaos):
        data = {
            "Registro": "Parâmetros de circuito ausente",
            "Circuito": identifier,
            "Situação da queda": "Requer revisão",
            "Orientação": "Circuito fora da divisão atual; parâmetros não aplicados.",
            "Aviso de escopo": VOLTAGE_DROP_CSV_NOTICE,
        }
        rows.append(tuple(data.get(header, "") for header in VOLTAGE_DROP_CSV_HEADERS))
    return _write_csv(rows)


def _outcome_data(outcome: CircuitVoltageDropOutcome) -> dict[str, str]:
    data = {
        "Registro": "Circuito atual",
        "Circuito": outcome.identificacao_circuito,
        "Situação da queda": VOLTAGE_DROP_STATE_LABELS[outcome.estado.value],
        "Orientação": VOLTAGE_DROP_REASON_LABELS.get(outcome.motivo, outcome.motivo),
        "Aviso de escopo": VOLTAGE_DROP_CSV_NOTICE,
    }
    estimate = outcome.resultado
    if estimate is None:
        return data
    entry = estimate.entrada
    cable = entry.parametros
    data.update(
        {
            "Queda estimada (V)": _decimal(estimate.queda_v),
            "Queda estimada (%)": _decimal(estimate.queda_percentual),
            "Comparação do trecho": VOLTAGE_DROP_COMPARISON_LABELS[estimate.estado],
            "Fases utilizadas": " + ".join(
                phase.value.replace("fase_", "F")
                for phase in entry.ligacao.fases_utilizadas
            ),
            "Neutro utilizado": "Sim" if entry.ligacao.neutro_utilizado else "Não",
            "Origem da corrente e tensão": "Plano manual atual",
            "Corrente da ligação (A)": _decimal(entry.corrente.valor),
            "Tensão da ligação (V)": _decimal(entry.tensao.valor),
            "Comprimento de ida (m)": _decimal(entry.comprimento.valor),
            "R por condutor (Ω/km)": _decimal(cable.resistencia_ohm_km),
            "X por condutor (Ω/km)": _decimal(cable.reatancia_ohm_km),
            "Fator de deslocamento cos φ": _decimal(entry.cos_phi),
            "Material do cabo de referência": cable.material.value,
            "Seção de referência (mm²)": _decimal(cable.secao.valor),
            "Identificação do cabo de referência": cable.identificacao_cabo,
            "Temperatura do condutor (°C)": _decimal(cable.temperatura_condutor_c),
            "Frequência dos parâmetros (Hz)": _decimal(cable.frequencia_hz),
            "Disposição dos condutores": cable.disposicao,
            "Fonte dos parâmetros": cable.fonte,
            "Revisão da fonte": cable.revisao_fonte,
            "Justificativa de X zero": cable.justificativa_reatancia_zero or "",
            "Hipótese do modelo": (
                "Dois condutores iguais, carga concentrada e regime senoidal compatível"
            ),
            "Justificativa da hipótese": entry.justificativa_modelo,
            "Modelo": estimate.modelo,
            "Fonte da fórmula": FORMULA_SOURCE,
        }
    )
    if entry.limite is not None:
        data.update(
            {
                "Limite declarado do trecho (%)": _decimal(entry.limite.percentual),
                "Referência do limite": entry.limite.referencia,
                "Justificativa do limite no trecho": entry.limite.justificativa_trecho,
            }
        )
    return data


def _decimal(value: Decimal) -> str:
    """Preserve the engine's full decimal value in Portuguese spreadsheet form."""
    return format(value, "f").replace(".", ",")
