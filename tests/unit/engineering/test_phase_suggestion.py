"""Tests for deterministic, review-only monophase balance suggestions."""

from __future__ import annotations

from decimal import Decimal, localcontext
from itertools import product
from typing import Any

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


def _oracle_score(
    circuits: tuple[BalanceableCircuit, ...],
    assignment: tuple[FaseAlimentacao, ...],
    phases: tuple[FaseAlimentacao, ...],
    fixed_phase_currents: tuple[tuple[FaseAlimentacao, Decimal], ...],
) -> tuple[Decimal, Decimal, Decimal]:
    totals = {phase: dict(fixed_phase_currents)[phase] for phase in phases}
    for circuit, phase in zip(circuits, assignment, strict=True):
        totals[phase] += circuit.corrente
    values = tuple(totals[phase] for phase in phases)
    maximum, minimum = max(values), min(values)
    pair_sum = sum(
        (
            abs(values[left] - values[right])
            for left in range(len(values))
            for right in range(left + 1, len(values))
        ),
        Decimal("0"),
    )
    return maximum, maximum - minimum, pair_sum


def _oracle_exact_result(
    circuits: tuple[BalanceableCircuit, ...],
    phases: tuple[FaseAlimentacao, ...],
    fixed_phase_currents: tuple[tuple[FaseAlimentacao, Decimal], ...],
) -> tuple[tuple[FaseAlimentacao, ...], tuple[Decimal, Decimal, Decimal]]:
    ordered = tuple(sorted(circuits, key=lambda item: item.identificacao))
    winner: (
        tuple[
            tuple[tuple[Decimal, Decimal, Decimal], tuple[str, ...]],
            tuple[FaseAlimentacao, ...],
        ]
        | None
    ) = None
    for assignment in product(phases, repeat=len(ordered)):
        key = (
            _oracle_score(ordered, assignment, phases, fixed_phase_currents),
            tuple(phase.value for phase in assignment),
        )
        if winner is None or key < winner[0]:
            winner = (key, assignment)
    assert winner is not None
    return winner[1], winner[0][0]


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


@pytest.mark.parametrize(
    "fixed",
    [
        (),
        ((PHASES[0], Decimal("0")),),
        ((PHASES[1], Decimal("0")), (PHASES[0], Decimal("0"))),
        ((PHASES[0], Decimal("NaN")), (PHASES[1], Decimal("0"))),
        ((PHASES[0], Decimal("Infinity")), (PHASES[1], Decimal("0"))),
        ((PHASES[0], Decimal("-1")), (PHASES[1], Decimal("0"))),
        ((PHASES[0], 1.0), (PHASES[1], Decimal("0"))),
    ],
)
def test_rejects_invalid_fixed_phase_base(fixed: Any) -> None:
    with pytest.raises(EngineeringCalculationError):
        suggest_monophase_balance(
            (_circuit("C1", "1", PHASES[0]),),
            available_phases=PHASES,
            fixed_phase_currents=fixed,
        )


def test_fixed_base_keeps_decimal_precision_under_low_ambient_context() -> None:
    with localcontext() as context:
        context.prec = 3
        result = suggest_monophase_balance(
            (_circuit("C1", "0.0000000001", PHASES[0]),),
            available_phases=PHASES,
            fixed_phase_currents=(
                (PHASES[0], Decimal("100000000000000000000")),
                (PHASES[1], Decimal("100000000000000000000")),
            ),
        )
    assert result.phase_currents == (
        (PHASES[0], Decimal("100000000000000000000.0000000001")),
        (PHASES[1], Decimal("100000000000000000000")),
    )
    assert result.proposal_key[1] == Decimal("0.0000000001")


def test_exact_suggestion_includes_fixed_two_phase_base_in_full_plan_score() -> None:
    phases = (
        FaseAlimentacao.FASE_1,
        FaseAlimentacao.FASE_2,
        FaseAlimentacao.FASE_3,
    )
    fixed = (
        (FaseAlimentacao.FASE_1, Decimal("15")),
        (FaseAlimentacao.FASE_2, Decimal("15")),
        (FaseAlimentacao.FASE_3, Decimal("0")),
    )
    circuits = (
        _circuit("LOAD-9A", "9", FaseAlimentacao.FASE_1),
        _circuit("LOAD-8A", "8", FaseAlimentacao.FASE_1),
    )
    oracle_assignment, oracle_key = _oracle_exact_result(circuits, phases, fixed)

    result = suggest_monophase_balance(
        circuits,
        available_phases=phases,
        fixed_phase_currents=fixed,
    )
    permuted = suggest_monophase_balance(
        tuple(reversed(circuits)),
        available_phases=phases,
        fixed_phase_currents=fixed,
    )

    assert tuple(item.fase_sugerida for item in result.assignments) == oracle_assignment
    assert (
        result.proposal_key
        == oracle_key
        == (
            Decimal("17"),
            Decimal("2"),
            Decimal("4"),
        )
    )
    ordered_circuits = tuple(sorted(circuits, key=lambda item: item.identificacao))
    baseline_assignment = tuple(
        phase
        for circuit in ordered_circuits
        if (phase := circuit.fase_atual) is not None
    )
    assert result.baseline_key == _oracle_score(
        ordered_circuits,
        baseline_assignment,
        phases,
        fixed,
    )
    assert result.phase_currents == (
        (FaseAlimentacao.FASE_1, Decimal("15")),
        (FaseAlimentacao.FASE_2, Decimal("15")),
        (FaseAlimentacao.FASE_3, Decimal("17")),
    )
    assert result == permuted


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

    fixed = ((PHASES[0], Decimal("15")), (PHASES[1], Decimal("15")))
    at_exact_limit = suggest_monophase_balance(
        circuits[:EXACT_CIRCUIT_LIMIT],
        available_phases=PHASES,
        fixed_phase_currents=fixed,
    )
    first = suggest_monophase_balance(
        circuits, available_phases=PHASES, fixed_phase_currents=fixed
    )
    second = suggest_monophase_balance(
        circuits, available_phases=PHASES, fixed_phase_currents=fixed
    )

    assert at_exact_limit.method == "exact"
    assert at_exact_limit.is_optimal is True
    assert first.method == "heuristic"
    assert first.is_optimal is False
    assert first.assignments == second.assignments
    ordered = tuple(sorted(circuits, key=lambda item: item.identificacao))
    assert first.phase_currents == tuple(
        (
            phase,
            dict(fixed)[phase]
            + sum(
                (
                    circuit.corrente
                    for circuit, assignment in zip(
                        ordered,
                        (item.fase_sugerida for item in first.assignments),
                        strict=True,
                    )
                    if assignment is phase
                ),
                Decimal("0"),
            ),
        )
        for phase in PHASES
    )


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
