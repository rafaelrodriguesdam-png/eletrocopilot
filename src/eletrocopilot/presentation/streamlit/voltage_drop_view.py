"""Explicit input editor and read-only voltage-drop presentation."""

from __future__ import annotations

import hashlib
import json
from decimal import ROUND_HALF_EVEN, Decimal, localcontext
from typing import cast

import streamlit as st

from eletrocopilot.domain.enums import MaterialCondutor
from eletrocopilot.engineering.circuits import PlanoLigacoesCircuitos
from eletrocopilot.engineering.circuits.connections import (
    criar_assinatura_composicao_circuito,
)
from eletrocopilot.engineering.voltage_drop import (
    VoltageDropHypothesis,
)
from eletrocopilot.infrastructure.reports.voltage_drop_document import (
    VOLTAGE_DROP_PDF_FILE_NAME,
)
from eletrocopilot.infrastructure.reports.voltage_drop_pdf import build_voltage_drop_pdf
from eletrocopilot.presentation.error_handling import (
    PresentationOperation,
    log_unexpected_presentation_error,
    safe_unexpected_error_message,
)
from eletrocopilot.presentation.streamlit.csv_export import STREAMLIT_CSV_MIME_TYPE
from eletrocopilot.presentation.streamlit.flow import (
    StreamlitCircuitLengthInput,
    StreamlitFlowResult,
)
from eletrocopilot.presentation.streamlit.json_voltage_drop import (
    JsonVoltageDropParametersModel,
    build_voltage_drop_parameters_json_data,
)
from eletrocopilot.presentation.streamlit.voltage_drop_csv import (
    VOLTAGE_DROP_CSV_FILE_NAME,
    export_voltage_drop_csv,
)
from eletrocopilot.presentation.streamlit.voltage_drop_document import (
    build_voltage_drop_document,
)
from eletrocopilot.presentation.streamlit.voltage_drop_flow import (
    evaluate_streamlit_voltage_drop,
)
from eletrocopilot.presentation.streamlit.voltage_drop_inputs import (
    StreamlitVoltageDropParametersInput,
)
from eletrocopilot.presentation.streamlit.voltage_drop_labels import (
    VOLTAGE_DROP_COMPARISON_LABELS,
    VOLTAGE_DROP_REASON_LABELS,
    VOLTAGE_DROP_STATE_LABELS,
)

_MAX_SETTINGS = 503


def _decimal_text(value: Decimal) -> str:
    return format(value, "f").replace(".", ",")


def _summary_decimal_text(value: Decimal) -> str:
    """Round only display text; keep small nonzero values distinguishable."""
    if value != 0 and value.copy_abs() < Decimal("0.0001"):
        return "Entre -0,0001 e 0" if value < 0 else "< 0,0001"
    with localcontext() as context:
        context.rounding = ROUND_HALF_EVEN
        return format(value if value != 0 else Decimal(0), ".4f").replace(".", ",")


def render_voltage_drop_panel(
    result: StreamlitFlowResult,
    plan: PlanoLigacoesCircuitos | None,
    lengths: tuple[StreamlitCircuitLengthInput, ...],
    settings: tuple[StreamlitVoltageDropParametersInput, ...],
    *,
    state_key: str,
) -> None:
    """Called only after the app has checked the generated flow's freshness."""
    if not result.divisao_circuitos.circuitos:
        return
    with st.expander("Queda de tensão do trecho — modelo acadêmico"):
        st.caption(
            "Estimativa do quadro até a carga equivalente concentrada no fim do "
            "percurso de ida. Somente 1F+N ou 2F sem neutro, com dois condutores "
            "iguais, sem paralelismo e corrente senoidal atrasada ou em fase. "
            "Não representa queda acumulada da instalação, atendimento à NBR 5410 "
            "ou seleção de cabo final. R e X devem corresponder às "
            "condições declaradas."
        )
        message = st.session_state.pop(state_key + "_message", None)
        if message:
            st.success(message)
        _render_editor(result, settings, state_key)
        evaluation = evaluate_streamlit_voltage_drop(result, plan, lengths, settings)
        rows = []
        for outcome in evaluation.circuitos:
            estimate = outcome.resultado
            rows.append(
                {
                    "Circuito": outcome.identificacao_circuito,
                    "Situação da queda": VOLTAGE_DROP_STATE_LABELS[
                        outcome.estado.value
                    ],
                    "Queda estimada (V)": (
                        _summary_decimal_text(estimate.queda_v) if estimate else "—"
                    ),
                    "Queda estimada (%)": (
                        _summary_decimal_text(estimate.queda_percentual)
                        if estimate
                        else "—"
                    ),
                    "Comparação do trecho": (
                        VOLTAGE_DROP_COMPARISON_LABELS[estimate.estado]
                        if estimate
                        else "—"
                    ),
                    "Orientação": VOLTAGE_DROP_REASON_LABELS.get(
                        outcome.motivo, outcome.motivo
                    ),
                }
            )
        st.dataframe(rows, hide_index=True, width="stretch")
        st.download_button(
            "Baixar queda de tensão dos trechos CSV",
            data=export_voltage_drop_csv(evaluation),
            file_name=VOLTAGE_DROP_CSV_FILE_NAME,
            mime=STREAMLIT_CSV_MIME_TYPE,
            on_click="ignore",
        )
        try:
            pdf_data = build_voltage_drop_pdf(
                build_voltage_drop_document(result.projeto.nome, evaluation)
            )
        except Exception as exc:
            operation = PresentationOperation.EXPORT_VOLTAGE_DROP_PDF
            log_unexpected_presentation_error(operation, exc)
            st.error(safe_unexpected_error_message(operation))
        else:
            st.download_button(
                "Baixar memorial de queda dos trechos PDF",
                data=pdf_data,
                file_name=VOLTAGE_DROP_PDF_FILE_NAME,
                mime="application/pdf",
                on_click="ignore",
            )
        st.caption(
            "A comparação usa o valor interno antes do arredondamento. "
            "A tabela mostra aproximações com quatro casas decimais. Valores "
            "completos estão na memória, no CSV e no PDF. Situação e comparação "
            "usam a precisão integral, mesmo quando os resumos parecem iguais. "
            "Somente entradas salvas são usadas. "
            "Dados ausentes "
            "não são substituídos por zero. Resultados são refeitos com as entradas "
            "atuais. O CSV deste painel inclui a estimativa e suas entradas efetivas. "
            "O JSON salva somente entradas. O PDF próprio inclui a memória. "
            "Os demais CSVs e o memorial geral "
            "não incluem esta estimativa."
        )
        available = tuple(
            item.identificacao_circuito
            for item in evaluation.circuitos
            if item.resultado is not None
        )
        if not available:
            return
        selected_memory = st.selectbox("Circuito para memória da queda", available)
        for outcome in evaluation.circuitos:
            if outcome.identificacao_circuito != selected_memory:
                continue
            estimate = outcome.resultado
            if estimate is None:
                continue
            st.markdown("**Memória do trecho**")
            st.text(outcome.identificacao_circuito)
            st.text("Queda estimada: " + _summary_decimal_text(estimate.queda_v) + " V")
            st.text(
                "Queda percentual: "
                + _summary_decimal_text(estimate.queda_percentual)
                + " %"
            )
            st.text(VOLTAGE_DROP_COMPARISON_LABELS[estimate.estado])
            if outcome.corrente is not None:
                st.text(
                    "Corrente conforme ligação: "
                    + _summary_decimal_text(outcome.corrente.corrente.valor)
                    + " A"
                )
            st.caption(
                "Valores resumidos para leitura. Consulte a memória completa "
                "para conferir a precisão integral e as referências."
            )
            with st.expander("Ver memória e valores completos"):
                st.text("Modelo: " + estimate.modelo)
                st.text("Hipótese declarada: " + estimate.entrada.justificativa_modelo)
                current = outcome.corrente
                if current is not None:
                    st.text(
                        "Origem da corrente e tensão: plano manual atual; "
                        + _decimal_text(current.corrente.valor)
                        + " A; "
                        + _decimal_text(current.tensao.valor)
                        + " V."
                    )
                declared = next(
                    item
                    for item in settings
                    if item.identificacao_circuito == outcome.identificacao_circuito
                )
                for row in _parameter_rows(declared):
                    st.text(row["Parâmetro"] + ": " + row["Valor declarado"])
                st.text(
                    "Percurso de ida: "
                    + _decimal_text(estimate.entrada.comprimento.valor)
                    + " m"
                )
                st.text(
                    "Fases: "
                    + ", ".join(
                        phase.value
                        for phase in estimate.entrada.ligacao.fases_utilizadas
                    )
                    + "; neutro: "
                    + ("sim" if estimate.entrada.ligacao.neutro_utilizado else "não")
                )
                for step in estimate.ledger.passos:
                    st.text(step.titulo)
                    if step.formula is not None:
                        st.code(step.formula.expressao, language=None, wrap_lines=True)
                    st.text(step.justificativa_tecnica)
                    for item in step.entradas:
                        text = (
                            _decimal_text(item.valor)
                            if isinstance(item.valor, Decimal)
                            else item.valor
                        )
                        st.text(item.nome + ": " + text + " " + (item.unidade or ""))
                    if step.resultado is not None:
                        value = step.resultado
                        st.text(
                            value.nome
                            + ": "
                            + (
                                _decimal_text(value.valor)
                                if isinstance(value.valor, Decimal)
                                else value.valor
                            )
                            + " "
                            + (value.unidade or "")
                        )
                    for rule in step.regras_aplicadas:
                        st.text("Referência da memória: " + rule.fonte)
                    if step.observacoes:
                        st.text(
                            VOLTAGE_DROP_COMPARISON_LABELS[estimate.estado]
                            if step.observacoes == estimate.estado.value
                            else step.observacoes
                        )


def _render_editor(
    result: StreamlitFlowResult,
    settings: tuple[StreamlitVoltageDropParametersInput, ...],
    state_key: str,
) -> None:
    signatures = {
        item.identificacao: criar_assinatura_composicao_circuito(item)
        for item in result.divisao_circuitos.circuitos
    }
    stored = {item.identificacao_circuito: item for item in settings}
    orphans = stored.keys() - signatures.keys()
    if orphans:
        st.warning(
            "Há parâmetros de circuitos ausentes, preservados no "
            "JSON até remoção explícita."
        )
        st.text(", ".join(sorted(orphans)))
        if st.button("Remover parâmetros de circuitos ausentes"):
            _save(
                state_key,
                tuple(item for key, item in stored.items() if key not in orphans),
                "Parâmetros ausentes removidos.",
            )
    selected = st.selectbox(
        "Circuito para parâmetros de queda", options=tuple(signatures)
    )
    if selected is None:
        return
    signature = signatures[selected]
    saved = stored.get(selected)
    stale = saved is not None and saved.assinatura_composicao != signature
    if stale:
        st.warning(
            "Composição alterada: informe novamente os parâmetros "
            "revisados. Os dados anteriores permanecem no JSON "
            "até salvar ou remover."
        )
        assert saved is not None
        st.dataframe(_parameter_rows(saved), hide_index=True, width="stretch")
    data = (
        build_voltage_drop_parameters_json_data(saved)
        if saved is not None and not stale
        else {}
    )
    cable = cast(dict[str, object], data.get("parametros", {}))
    limit = cast(dict[str, object], data.get("limite") or {})
    # Changes, imports and removal refresh widget identities on the same circuit.
    token = hashlib.sha256(
        json.dumps(
            [
                selected,
                signature,
                build_voltage_drop_parameters_json_data(saved) if saved else None,
            ],
            sort_keys=True,
        ).encode()
    ).hexdigest()
    with st.form("voltage_drop_" + token):
        st.caption(
            "Preencha com a documentação do cabo ou exemplo "
            "acadêmico identificado. Não há correção automática "
            "de temperatura ou frequência."
        )
        material = st.selectbox(
            "Material do cabo de referência",
            options=tuple(MaterialCondutor),
            index=(
                tuple(MaterialCondutor).index(MaterialCondutor(str(cable["material"])))
                if "material" in cable
                else None
            ),
        )
        numeric_labels = {
            "resistencia_ohm_km": "Resistência por condutor R (Ω/km)",
            "reatancia_ohm_km": "Reatância por condutor X (Ω/km)",
            "secao_mm2": "Seção do cabo de referência (mm²)",
            "temperatura_condutor_c": "Temperatura do condutor (°C)",
            "frequencia_hz": "Frequência dos parâmetros (Hz)",
        }
        cable_values: dict[str, object] = {}
        for key, label in numeric_labels.items():
            cable_values[key] = (
                st.text_input(label, value=str(cable.get(key, "")), max_chars=60)
                .strip()
                .replace(",", ".")
            )
        text_labels = {
            "identificacao_cabo": "Identificação do cabo de referência",
            "disposicao": "Disposição dos condutores",
            "fonte": "Fonte dos parâmetros R e X",
            "revisao_fonte": "Revisão da fonte dos parâmetros",
            "justificativa_reatancia_zero": (
                "Justificativa para X igual a zero (quando aplicável)"
            ),
        }
        for key, label in text_labels.items():
            cable_values[key] = st.text_input(
                label, value=str(cable.get(key) or ""), max_chars=120
            ).strip()
        cos_phi = (
            st.text_input(
                "Fator de deslocamento cos φ",
                value=str(data.get("cos_phi", "")),
                max_chars=60,
            )
            .strip()
            .replace(",", ".")
        )
        confirmed = st.checkbox(
            (
                "Confirmo dois condutores iguais, carga concentrada e "
                "regime senoidal compatível"
            ),
            value=bool(data),
        )
        justification = st.text_input(
            "Justificativa da hipótese para este circuito",
            value=str(data.get("justificativa_modelo", "")),
            max_chars=120,
        )
        use_limit = st.checkbox(
            "Comparar com limite declarado para este trecho", value=bool(limit)
        )
        st.caption(
            "Limite opcional, sem valor padrão. Preencha os três "
            "campos apenas se optar pela comparação; "
            "a queda a montante não é presumida zero."
        )
        limit_value = (
            st.text_input(
                "Limite declarado do trecho (%)",
                value=str(limit.get("percentual", "")),
                max_chars=60,
            )
            .strip()
            .replace(",", ".")
        )
        reference = st.text_input(
            "Referência do limite declarado",
            value=str(limit.get("referencia", "")),
            max_chars=120,
        )
        scope = st.text_input(
            "Justificativa do limite para o trecho",
            value=str(limit.get("justificativa_trecho", "")),
            max_chars=120,
        )
        save = st.form_submit_button("Salvar parâmetros de queda")
        remove = st.form_submit_button(
            "Remover parâmetros de queda", disabled=saved is None
        )
    if remove:
        stored.pop(selected, None)
        _save(state_key, tuple(stored.values()), "Parâmetros removidos.")
    if not save:
        return
    if not confirmed:
        st.error("Confirme explicitamente as hipóteses antes de salvar.")
        return
    if saved is None and len(stored) >= _MAX_SETTINGS:
        st.error("Remova parâmetros de circuitos ausentes para liberar espaço.")
        return
    cable_values["material"] = material
    cable_values["justificativa_reatancia_zero"] = (
        cable_values["justificativa_reatancia_zero"] or None
    )
    try:
        item = JsonVoltageDropParametersModel.model_validate(
            {
                "identificacao_circuito": selected,
                "assinatura_composicao": signature,
                "parametros": cable_values,
                "cos_phi": cos_phi,
                "hipotese": (
                    VoltageDropHypothesis.TWO_EQUAL_CONDUCTORS_SINUSOIDAL_END_LOAD
                ),
                "justificativa_modelo": justification,
                "limite": (
                    {
                        "percentual": limit_value,
                        "referencia": reference,
                        "justificativa_trecho": scope,
                    }
                    if use_limit
                    else None
                ),
            }
        ).to_input()
    except ValueError:
        st.error(
            "Parâmetros inválidos. Revise os campos e unidades; nenhum dado foi salvo."
        )
        st.caption(
            "Use números finitos. R, seção e frequência devem ser positivos; "
            "X deve ser maior ou igual a zero. X igual a zero exige justificativa. "
            "Informe cos φ maior que zero e até 1, e temperatura acima de "
            "-273,15 °C. Preencha material, identificação, disposição, fonte, "
            "revisão e justificativa da hipótese. Se optar pela comparação, "
            "informe limite maior que zero e menor que 100%, com referência "
            "e justificativa do trecho."
        )
        return
    stored[selected] = item
    _save(state_key, tuple(stored.values()), "Parâmetros de queda salvos.")


def _save(
    state_key: str,
    settings: tuple[StreamlitVoltageDropParametersInput, ...],
    message: str,
) -> None:
    st.session_state[state_key] = settings
    st.session_state[state_key + "_message"] = message
    st.rerun()


def _parameter_rows(item: StreamlitVoltageDropParametersInput) -> list[dict[str, str]]:
    cable = item.parametros
    values = {
        "Cabo de referência": cable.identificacao_cabo,
        "Material": cable.material.value,
        "Seção de referência (mm²)": _decimal_text(cable.secao.valor),
        "R por condutor (Ω/km)": _decimal_text(cable.resistencia_ohm_km),
        "X por condutor (Ω/km)": _decimal_text(cable.reatancia_ohm_km),
        "Temperatura do condutor (°C)": _decimal_text(cable.temperatura_condutor_c),
        "Frequência (Hz)": _decimal_text(cable.frequencia_hz),
        "Disposição": cable.disposicao,
        "Fonte dos parâmetros": cable.fonte,
        "Revisão da fonte": cable.revisao_fonte,
        "Justificativa de X zero": cable.justificativa_reatancia_zero
        or "Não declarada",
        "cos φ": _decimal_text(item.cos_phi),
        "Justificativa da hipótese": item.justificativa_modelo,
        "Limite do trecho (%)": (
            _decimal_text(item.limite.percentual) if item.limite else "Não declarado"
        ),
    }
    if item.limite is not None:
        values["Referência do limite"] = item.limite.referencia
        values["Justificativa do limite no trecho"] = item.limite.justificativa_trecho
    return [
        {"Parâmetro": key, "Valor declarado": value} for key, value in values.items()
    ]
