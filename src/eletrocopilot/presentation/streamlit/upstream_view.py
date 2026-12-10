"""UI for declared upstream voltage drop, independent of segment calculations."""

from __future__ import annotations

from collections.abc import Callable
from decimal import Decimal

import streamlit as st

from eletrocopilot.engineering.circuits import (
    CircuitDivisionResult,
    PlanoLigacoesCircuitos,
)
from eletrocopilot.engineering.exceptions import EngineeringCalculationError
from eletrocopilot.engineering.provenance.canonical import canonical_sha256
from eletrocopilot.engineering.voltage_drop.upstream import (
    UpstreamVoltageDropContext,
    UpstreamVoltageDropDeclaration,
    UpstreamVoltageDropSource,
    UpstreamVoltageDropState,
    construir_contexto_queda_montante,
    consultar_quedas_montante,
)
from eletrocopilot.presentation.streamlit.upstream_editor import (
    remove_upstream_input,
    save_upstream_input,
)
from eletrocopilot.presentation.streamlit.upstream_inputs import (
    build_upstream_input_data,
    validate_upstream_inputs,
)

_STATE_LABELS = {
    UpstreamVoltageDropState.NAO_INFORMADO: "Não informado",
    UpstreamVoltageDropState.ATUAL: "Entrada atual",
    UpstreamVoltageDropState.REVISAR: "Requer revisão",
    UpstreamVoltageDropState.CIRCUITO_AUSENTE: "Circuito ausente",
}
_SOURCE_LABELS = {
    UpstreamVoltageDropSource.MEDICAO: "Medição",
    UpstreamVoltageDropSource.CALCULO_EXTERNO: "Cálculo externo",
    UpstreamVoltageDropSource.ESTIMATIVA_INFORMADA: "Estimativa informada",
}
_TEXT_FIELDS = {
    "origem_percurso": "Origem do percurso externo",
    "destino_percurso": "Destino do percurso (quadro)",
    "fonte": "Fonte da informação",
    "revisao_fonte": "Revisão da fonte",
    "justificativa_uso": "Justificativa de uso",
}


def _decimal_text(value: Decimal) -> str:
    return format(value, "f").replace(".", ",")


def _context_text(context: UpstreamVoltageDropContext) -> str:
    phases = [p.value.replace("fase_", "F") for p in context.ligacao.fases_utilizadas]
    if context.ligacao.neutro_utilizado:
        phases.append("N")
    return (
        " + ".join(phases) + " — " + _decimal_text(context.tensao_referencia_v) + " V"
    )


def reset_upstream_editor(state_key: str) -> None:
    """Invalidate old drafts on project replacement and circuit selection."""
    key = state_key + "_editor_generation"
    st.session_state[key] = int(st.session_state.get(key, 0)) + 1


def _commit(
    state_key: str,
    values: tuple[UpstreamVoltageDropDeclaration, ...],
    message: str,
    notify: Callable[[str, str], None],
) -> None:
    st.session_state[state_key] = values
    reset_upstream_editor(state_key)
    notify("success", message + " Gere os resultados novamente.")
    st.rerun()


def render_upstream_panel(
    division: CircuitDivisionResult,
    plan: PlanoLigacoesCircuitos | None,
    values: tuple[UpstreamVoltageDropDeclaration, ...],
    *,
    state_key: str,
    notify: Callable[[str, str], None],
) -> None:
    """Render only for a generated, current circuit division."""
    with st.expander("Queda a montante informada", expanded=False):
        st.caption(
            "Registre informação externa sobre o percurso anterior ao quadro. "
            "Ausência não significa zero. Não usada no cálculo de trecho; "
            "não representa conformidade normativa."
        )
        try:
            validate_upstream_inputs(values)
        except ValueError:
            st.error("Coleção de declarações inválida. Revise o projeto importado.")
            return
        stored = {item.contexto.identificacao_circuito: item for item in values}
        current_ids = {c.identificacao for c in division.circuitos}
        ids = sorted(current_ids | set(stored))
        if not ids:
            st.info("Nenhum circuito ou declaração disponível.")
            return
        # One row per current circuit or stored orphan. No electrical calculation.
        states = consultar_quedas_montante(values, division, plano=plan)
        if set(states) != set(ids):
            st.error("Divisão de circuitos inválida. Gere os resultados novamente.")
            return
        st.dataframe(
            [
                {
                    "Circuito": identifier,
                    "Situação a montante": _STATE_LABELS[states[identifier]],
                    "Queda informada (V)": (
                        _decimal_text(stored[identifier].queda_v)
                        if identifier in stored
                        else "—"
                    ),
                }
                for identifier in ids
            ],
            hide_index=True,
        )
        # A project reload gets a new selector identity; selecting another circuit
        # also advances the form generation, even when returning to the first.
        generation_key = state_key + "_editor_generation"
        project_key = state_key + "_project_generation"
        generation = int(st.session_state.get(generation_key, 0))
        selected = st.selectbox(
            "Circuito para queda a montante",
            ids,
            index=None,
            key=f"{state_key}_select_{st.session_state.get(project_key, 0)}",
            on_change=reset_upstream_editor,
            args=(state_key,),
        )
        if selected is None or selected not in ids:
            return
        saved = stored.get(selected)
        st.text(_STATE_LABELS[states[selected]])
        if saved is not None:
            st.markdown("**Declaração salva (origem externa)**")
            st.text("Queda informada: " + _decimal_text(saved.queda_v) + " V")
            st.text("Ligação e tensão salvas: " + _context_text(saved.contexto))
            st.text("Tipo: " + _SOURCE_LABELS[saved.tipo_informacao])
            st.text("Data: " + saved.data_referencia.isoformat())
            for field, label in _TEXT_FIELDS.items():
                # A disabled text area wraps long literal provenance on phones.
                st.text_area(
                    label + " (salvo)",
                    value=str(getattr(saved, field)),
                    disabled=True,
                    key=f"{state_key}_stored_{generation}_{selected}_{field}",
                )
        try:
            context = construir_contexto_queda_montante(
                division, plano=plan, identificacao_circuito=selected
            )
        except EngineeringCalculationError:
            context = None
        token = canonical_sha256(
            {
                "generation": generation,
                "circuit": selected,
                "context": context.assinatura_contexto if context else None,
                "saved": build_upstream_input_data(saved) if saved else None,
            }
        )
        if saved is not None and st.button(
            "Remover declaração a montante", key=f"upstream_remove_{token}"
        ):
            _commit(
                state_key,
                remove_upstream_input(values, selected),
                "Declaração a montante removida.",
                notify,
            )
            return
        if context is None:
            st.info(
                "Para cadastrar ou revisar, é necessário um circuito presente "
                "com ligação manual atual 1F+N ou 2F sem neutro. "
                "O registro salvo pode ser consultado ou removido."
            )
            return
        st.text("Ligação e tensão atuais: " + _context_text(context))
        if saved is not None and saved.contexto != context:
            st.warning(
                "O contexto mudou. Revise os dados e informe novamente a "
                "declaração; não há transferência automática para a nova ligação."
            )
        previous = saved if saved is not None and saved.contexto == context else None
        with st.form(f"upstream_form_{token}"):
            drop = st.text_input(
                "Queda a montante (V)",
                value=_decimal_text(previous.queda_v) if previous else "",
                max_chars=64,
                key=f"upstream_drop_{token}",
            )
            types = tuple(UpstreamVoltageDropSource)
            source_type = st.selectbox(
                "Tipo da informação a montante",
                types,
                index=types.index(previous.tipo_informacao) if previous else None,
                format_func=lambda item: _SOURCE_LABELS[item],
                key=f"upstream_type_{token}",
            )
            texts = {
                field: st.text_input(
                    label,
                    value=str(getattr(previous, field)) if previous else "",
                    max_chars=120,
                    key=f"upstream_{field}_{token}",
                )
                for field, label in _TEXT_FIELDS.items()
            }
            date_text = st.text_input(
                "Data de referência (AAAA-MM-DD)",
                value=previous.data_referencia.isoformat() if previous else "",
                max_chars=10,
                key=f"upstream_date_{token}",
            )
            confirmed = st.checkbox(
                "Confirmo que revisei o contexto atual desta declaração",
                value=False,
                key=f"upstream_confirm_{token}",
            )
            save = st.form_submit_button("Salvar declaração a montante")
        if not save:
            return
        try:
            updated = save_upstream_input(
                values,
                division,
                plan=plan,
                identifier=selected,
                reviewed_signature=context.assinatura_contexto,
                confirmed=confirmed,
                drop_text=drop,
                origin=texts["origem_percurso"],
                destination=texts["destino_percurso"],
                source_type=source_type,
                source=texts["fonte"],
                revision=texts["revisao_fonte"],
                date_text=date_text,
                justification=texts["justificativa_uso"],
            )
        except ValueError:
            st.error(
                "Declaração não salva. Confirme o contexto, informe volts "
                "finitos não negativos, data válida, tipo e todos os textos. "
                "Revise também o limite de registros."
            )
            return
        _commit(state_key, updated, "Declaração a montante salva.", notify)
