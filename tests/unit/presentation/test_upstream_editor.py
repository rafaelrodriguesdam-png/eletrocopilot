"""Pure editor transitions and electrical-output isolation."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import Any
from unittest.mock import patch

import pytest

from eletrocopilot.domain.entities import LigacaoCircuito
from eletrocopilot.domain.enums import FaseAlimentacao as F
from eletrocopilot.engineering.circuits import (
    AssociacaoLigacaoCircuito,
    PlanoLigacoesCircuitos,
    criar_plano_ligacoes_circuitos,
)
from eletrocopilot.engineering.voltage_drop.upstream import (
    UpstreamVoltageDropDeclaration,
    UpstreamVoltageDropSource,
    UpstreamVoltageDropState,
    construir_contexto_queda_montante,
    consultar_queda_montante,
)
from eletrocopilot.presentation.streamlit.demo import build_residential_demo_input
from eletrocopilot.presentation.streamlit.flow import (
    StreamlitFlowResult,
    StreamlitResultState,
    build_streamlit_input_signature,
    determine_streamlit_result_state,
    execute_streamlit_mvp_flow,
)
from eletrocopilot.presentation.streamlit.upstream_editor import (
    remove_upstream_input,
    save_upstream_input,
)

ID = "CIR-ILU-01"


def _fixture() -> tuple[StreamlitFlowResult, PlanoLigacoesCircuitos, dict[str, Any]]:
    flow = execute_streamlit_mvp_flow(build_residential_demo_input())
    division = flow.divisao_circuitos
    supply = division.projeto.sistema_alimentacao
    assert supply is not None
    plan = criar_plano_ligacoes_circuitos(
        divisao=division,
        sistema=supply,
        associacoes=(
            AssociacaoLigacaoCircuito(ID, LigacaoCircuito((F.FASE_1,), True)),
        ),
    )
    context = construir_contexto_queda_montante(
        division, plano=plan, identificacao_circuito=ID
    )
    fields = dict(
        plan=plan,
        identifier=ID,
        reviewed_signature=context.assinatura_contexto,
        confirmed=True,
        drop_text="0",
        origin="Origem fictícia",
        destination="Quadro fictício",
        source_type=UpstreamVoltageDropSource.MEDICAO,
        source="Fonte fictícia",
        revision="1",
        date_text="2026-11-29",
        justification="Teste fictício",
    )
    return flow, plan, fields


def test_save_zero_replace_and_remove_invalidate_results() -> None:
    flow, plan, fields = _fixture()
    project = build_residential_demo_input()
    with patch(
        "eletrocopilot.engineering.voltage_drop.connections.calcular_queda_tensao",
        side_effect=AssertionError("no electrical calculation"),
    ):
        initial = save_upstream_input((), flow.divisao_circuitos, **fields)
        assert initial[0].queda_v == 0
        changed = save_upstream_input(
            initial, flow.divisao_circuitos, **(fields | {"drop_text": "1,25"})
        )
        assert len(changed) == 1 and changed[0].queda_v == Decimal("1.25")
        assert initial[0].queda_v == 0
        assert (
            consultar_queda_montante(ID, changed, flow.divisao_circuitos, plano=plan)
            is UpstreamVoltageDropState.ATUAL
        )
        assert remove_upstream_input(changed, ID) == ()
    generated = build_streamlit_input_signature(project)
    saved = build_streamlit_input_signature(replace(project, quedas_montante=initial))
    assert (
        determine_streamlit_result_state(
            result=flow, current_signature=saved, generated_signature=generated
        )
        is StreamlitResultState.DESATUALIZADOS
    )
    assert (
        determine_streamlit_result_state(
            result=flow, current_signature=generated, generated_signature=saved
        )
        is StreamlitResultState.DESATUALIZADOS
    )


@pytest.mark.parametrize(
    "field,value",
    [
        ("drop_text", ""),
        ("drop_text", "-1"),
        ("drop_text", "NaN"),
        ("drop_text", "Infinity"),
        ("drop_text", "1e99"),
        ("confirmed", False),
        ("reviewed_signature", "a" * 64),
        ("source_type", None),
        ("source", " "),
        ("revision", ""),
        ("origin", ""),
        ("destination", ""),
        ("justification", ""),
        ("date_text", ""),
        ("date_text", "2026-02-29"),
        ("date_text", "20261129"),
        ("plan", None),
    ],
)
def test_invalid_edit_preserves_saved_entry(field: str, value: object) -> None:
    flow, _, fields = _fixture()
    original = save_upstream_input((), flow.divisao_circuitos, **fields)
    with pytest.raises(ValueError):
        save_upstream_input(
            original, flow.divisao_circuitos, **(fields | {field: value})
        )
    assert original[0].queda_v == 0 and original[0].fonte == "Fonte fictícia"


def test_high_drop_remains_visible_for_review() -> None:
    flow, plan, fields = _fixture()
    values = save_upstream_input(
        (), flow.divisao_circuitos, **(fields | {"drop_text": "300"})
    )
    assert values[0].queda_v == Decimal("300")
    assert (
        consultar_queda_montante(ID, values, flow.divisao_circuitos, plano=plan)
        is UpstreamVoltageDropState.REVISAR
    )


def test_old_confirmation_cannot_move_to_changed_phase() -> None:
    flow, plan, fields = _fixture()
    values = save_upstream_input((), flow.divisao_circuitos, **fields)
    supply = flow.divisao_circuitos.projeto.sistema_alimentacao
    assert supply is not None
    changed_plan = criar_plano_ligacoes_circuitos(
        divisao=flow.divisao_circuitos,
        sistema=supply,
        associacoes=(
            AssociacaoLigacaoCircuito(ID, LigacaoCircuito((F.FASE_2,), True)),
        ),
    )
    assert changed_plan != plan
    with pytest.raises(ValueError, match="Contexto alterado"):
        save_upstream_input(
            values, flow.divisao_circuitos, **(fields | {"plan": changed_plan})
        )
    assert (
        consultar_queda_montante(ID, values, flow.divisao_circuitos, plano=changed_plan)
        is UpstreamVoltageDropState.REVISAR
    )
    current = construir_contexto_queda_montante(
        flow.divisao_circuitos, plano=changed_plan, identificacao_circuito=ID
    )
    reviewed = save_upstream_input(
        values,
        flow.divisao_circuitos,
        **(
            fields
            | {"plan": changed_plan, "reviewed_signature": current.assinatura_contexto}
        ),
    )
    assert reviewed[0].contexto == current


def test_orphan_can_be_removed_without_affecting_other_records() -> None:
    flow, _, fields = _fixture()
    (entry,) = save_upstream_input((), flow.divisao_circuitos, **fields)
    orphan: UpstreamVoltageDropDeclaration = replace(
        entry, contexto=replace(entry.contexto, identificacao_circuito="CIR-ORFAO")
    )
    assert remove_upstream_input((entry, orphan), "CIR-ORFAO") == (entry,)
    assert remove_upstream_input((entry,), "CIR-ORFAO") == (entry,)
