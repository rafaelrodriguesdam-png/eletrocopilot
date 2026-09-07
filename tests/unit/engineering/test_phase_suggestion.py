"""Tests for deterministic, review-only monophase balance suggestions."""

from __future__ import annotations

from decimal import Decimal

import pytest

from eletrocopilot.domain.enums import FaseAlimentacao
from eletrocopilot.engineering.balancing import (
    EXACT_CIRCUIT_LIMIT,
    BalanceableCircuit,
    suggest_monophase_balance,
)
from eletrocopilot.engineering.exceptions import EngineeringCalculationError

PHASES = (FaseAlimentacao.FASE_1, FaseAlimentacao.FASE_2)


def _circuit(
    identifier: str, current: str, phase: FaseAlimentacao | None = None
) -> BalanceableCircuit:
    return BalanceableCircuit(identifier, Decimal(current), phase)


def test_exact_suggestion_minimizes_maximum_and_preserves_manual_input() -> None:
    circuits = (
        _circuit("C2", "7", FaseAlimentacao.FASE_1),
        _circuit("C1", "5", FaseAlimentacao.FASE_1),
    )

    result = suggest_monophase_balance(circuits, available_phases=PHASES)

    assert result.method == "exact"
    assert result.is_optimal is True
    assert result.status == "suggested"
    assert result.proposal_key == (Decimal("7"), Decimal("2"), Decimal("2"))
    assert tuple(item.identificacao_circuito for item in result.assignments) == (
        "C1",
        "C2",
    )
    assert circuits[0].fase_atual is FaseAlimentacao.FASE_1


def test_exact_tie_break_is_canonical_and_independent_of_input_order() -> None:
    first = suggest_monophase_balance(
        (_circuit("B", "1"), _circuit("A", "1")), available_phases=PHASES
    )
    second = suggest_monophase_balance(
        (_circuit("A", "1"), _circuit("B", "1")), available_phases=PHASES
    )

    assert first.assignments == second.assignments
    assert tuple(item.fase_sugerida for item in first.assignments) == (
        FaseAlimentacao.FASE_1,
        FaseAlimentacao.FASE_2,
    )


def test_complete_manual_plan_with_equal_score_reports_no_improvement() -> None:
    result = suggest_monophase_balance(
        (
            _circuit("A", "4", FaseAlimentacao.FASE_1),
            _circuit("B", "4", FaseAlimentacao.FASE_2),
        ),
        available_phases=PHASES,
    )

    assert result.status == "no_improvement"
    assert result.baseline_key == result.proposal_key


def test_more_than_exact_limit_uses_identified_deterministic_heuristic() -> None:
    circuits = tuple(
        _circuit(f"C{index:02}", str(index + 1))
        for index in range(EXACT_CIRCUIT_LIMIT + 1)
    )

    first = suggest_monophase_balance(circuits, available_phases=PHASES)
    second = suggest_monophase_balance(circuits, available_phases=PHASES)

    assert first.method == "heuristic"
    assert first.is_optimal is False
    assert first.assignments == second.assignments


def test_rejects_noncanonical_or_unavailable_manual_phase() -> None:
    with pytest.raises(EngineeringCalculationError, match="ordem canonica"):
        suggest_monophase_balance(
            (_circuit("A", "1"),),
            available_phases=(FaseAlimentacao.FASE_2, FaseAlimentacao.FASE_1),
        )

    with pytest.raises(EngineeringCalculationError, match="indisponivel"):
        suggest_monophase_balance(
            (_circuit("A", "1", FaseAlimentacao.FASE_3),),
            available_phases=PHASES,
        )
