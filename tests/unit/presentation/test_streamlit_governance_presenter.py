"""Tests for the read-only Streamlit governance gate presenter."""

from __future__ import annotations

from dataclasses import FrozenInstanceError

import pytest

from eletrocopilot.presentation.streamlit.demo import build_residential_demo_input
from eletrocopilot.presentation.streamlit.flow import execute_streamlit_mvp_flow
from eletrocopilot.presentation.streamlit.governance_presenter import (
    build_streamlit_governance_table_rows,
)


def test_presenter_exposes_historical_gate_checkpoint_without_recalculation() -> None:
    gate = execute_streamlit_mvp_flow(build_residential_demo_input()).governance_gate

    assert gate.status == "requer_revisao_humana"
    assert gate.status_rotulo == "Requer revisão humana"
    assert gate.release_target == "fase-24a"
    assert gate.bloqueadas == 0
    assert gate.pendentes >= 1
    assert gate.aprovadas + gate.pendentes + gate.bloqueadas == len(gate.verificacoes)
    # mensagem deve ser histórica e mencionar revisão humana/professor
    assert (
        "checkpoint" in gate.mensagem.casefold()
        or "histórico" in gate.mensagem.casefold()
    )
    assert "professor" in gate.mensagem.casefold()
    # não deve instruir que a Fase 24A ainda deva aguardar como evento futuro atual
    assert "deve aguardar" not in gate.mensagem.casefold()

    with pytest.raises(FrozenInstanceError):
        gate.status = "alterado"  # type: ignore[misc]


def test_governance_table_is_a_direct_projection() -> None:
    gate = execute_streamlit_mvp_flow(build_residential_demo_input()).governance_gate

    rows = build_streamlit_governance_table_rows(gate.verificacoes)

    assert rows
    assert len(rows) == len(gate.verificacoes)
    assert set(rows[0]) == {"Verificação", "Estado", "Descrição"}
    assert {row["Estado"] for row in rows} <= {
        "Aprovado",
        "Pendente",
        "Bloqueado",
    }
