"""Deterministic, review-only suggestions for monophase circuit balancing."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, localcontext
from itertools import product

from eletrocopilot.domain.enums import FaseAlimentacao
from eletrocopilot.engineering.balancing.phase_metrics_reproducible import (
    ResidentialPhaseMetricsReproducibleResult,
)
from eletrocopilot.engineering.exceptions import EngineeringCalculationError

EXACT_CIRCUIT_LIMIT = 12


@dataclass(frozen=True, slots=True)
class BalanceableCircuit:
    """One already-calculated monophase circuit eligible for a suggestion."""

    identificacao: str
    corrente: Decimal
    fase_atual: FaseAlimentacao | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.identificacao, str) or not self.identificacao:
            raise EngineeringCalculationError("identificacao de circuito invalida.")
        if not isinstance(self.corrente, Decimal) or not self.corrente.is_finite():
            raise EngineeringCalculationError("corrente de circuito invalida.")
        if self.corrente < Decimal("0"):
            raise EngineeringCalculationError(
                "corrente de circuito nao pode ser negativa."
            )
        if self.fase_atual is not None and not isinstance(
            self.fase_atual, FaseAlimentacao
        ):
            raise EngineeringCalculationError("fase atual de circuito invalida.")


@dataclass(frozen=True, slots=True)
class SuggestedPhaseAssignment:
    """One review-only phase proposal; it never mutates a manual plan."""

    identificacao_circuito: str
    fase_atual: FaseAlimentacao | None
    fase_sugerida: FaseAlimentacao


@dataclass(frozen=True, slots=True)
class PhaseBalanceSuggestion:
    """Reproducible result of a non-persistent phase balance suggestion."""

    status: str
    method: str
    is_optimal: bool
    assignments: tuple[SuggestedPhaseAssignment, ...]
    baseline_key: tuple[Decimal, Decimal, Decimal] | None
    proposal_key: tuple[Decimal, Decimal, Decimal]
    phase_currents: tuple[tuple[FaseAlimentacao, Decimal], ...]
    baseline_phase_currents: tuple[tuple[FaseAlimentacao, Decimal], ...] | None = None
    source_state_digest: str | None = None
    source_connection_plan_digest: str | None = None


def suggest_monophase_balance(
    circuits: tuple[BalanceableCircuit, ...],
    *,
    available_phases: tuple[FaseAlimentacao, ...],
    fixed_phase_currents: tuple[tuple[FaseAlimentacao, Decimal], ...] | None = None,
) -> PhaseBalanceSuggestion:
    """Suggest a deterministic balance without changing any input or plan.

    The result optimizes maximum phase current, amplitude and pair differences,
    in that order, including fixed currents on their declared phases when a
    fixed-current base is supplied.
    Exact enumeration is used through ``EXACT_CIRCUIT_LIMIT``; larger inputs
    use a deterministic greedy placement followed by local moves.
    """

    phases = _validate_input(circuits, available_phases)
    fixed_currents = _validate_fixed_phase_currents(fixed_phase_currents, phases)
    ordered = tuple(sorted(circuits, key=lambda item: item.identificacao))
    score_precision = _exact_addition_precision(
        (*fixed_currents, *(circuit.corrente for circuit in ordered))
    )
    baseline_result = _baseline_result(ordered, phases, fixed_currents, score_precision)
    baseline_key = baseline_result[0] if baseline_result is not None else None

    if len(ordered) <= EXACT_CIRCUIT_LIMIT:
        proposal = _exact_assignments(ordered, phases, fixed_currents, score_precision)
        method, optimal = "exact", True
    else:
        proposal = _heuristic_assignments(
            ordered, phases, fixed_currents, score_precision
        )
        method, optimal = "heuristic", False

    proposal_key, totals = _score(
        proposal, ordered, phases, fixed_currents, score_precision
    )
    status = "suggested"
    if baseline_key is not None and proposal_key >= baseline_key:
        status = "no_improvement"

    assignments = tuple(
        SuggestedPhaseAssignment(
            identificacao_circuito=circuit.identificacao,
            fase_atual=circuit.fase_atual,
            fase_sugerida=proposal[index],
        )
        for index, circuit in enumerate(ordered)
    )
    return PhaseBalanceSuggestion(
        status=status,
        method=method,
        is_optimal=optimal,
        assignments=assignments,
        baseline_key=baseline_key,
        baseline_phase_currents=(
            tuple((phase, baseline_result[1][phase]) for phase in phases)
            if baseline_result is not None
            else None
        ),
        proposal_key=proposal_key,
        phase_currents=tuple((phase, totals[phase]) for phase in phases),
    )


def suggest_reproducible_monophase_balance(
    result: ResidentialPhaseMetricsReproducibleResult,
) -> PhaseBalanceSuggestion:
    """Build a review-only suggestion from an already reproducible result."""

    if not isinstance(result, ResidentialPhaseMetricsReproducibleResult):
        raise TypeError("result deve ser ResidentialPhaseMetricsReproducibleResult.")
    plan = result.estado_reproduzivel.connection_plan
    if plan is None:
        raise EngineeringCalculationError("sugestao exige plano de ligacoes atual.")
    phases = tuple(item.fase for item in result.correntes_por_fase.fases)
    phase_by_circuit = {
        association.identificacao_circuito: association.ligacao.fases_utilizadas[0]
        for association in plan.associacoes
        if len(association.ligacao.fases_utilizadas) == 1
    }
    eligible = tuple(
        BalanceableCircuit(
            identificacao=item.identificacao,
            corrente=item.corrente.valor,
            fase_atual=phase_by_circuit.get(item.identificacao),
        )
        for item in result.correntes.circuitos
        if item.identificacao in phase_by_circuit
    )
    if not eligible:
        raise EngineeringCalculationError(
            "sugestao exige ao menos um circuito monofasico calculado."
        )
    fixed_currents = _fixed_phase_currents_from_result(
        result,
        eligible_circuit_ids={item.identificacao for item in eligible},
        phases=phases,
    )
    suggestion = suggest_monophase_balance(
        eligible,
        available_phases=phases,
        fixed_phase_currents=fixed_currents,
    )
    return PhaseBalanceSuggestion(
        status=suggestion.status,
        method=suggestion.method,
        is_optimal=suggestion.is_optimal,
        assignments=suggestion.assignments,
        baseline_key=suggestion.baseline_key,
        baseline_phase_currents=suggestion.baseline_phase_currents,
        proposal_key=suggestion.proposal_key,
        phase_currents=suggestion.phase_currents,
        source_state_digest=result.estado_reproduzivel.state_digest,
        source_connection_plan_digest=(
            result.estado_reproduzivel.connection_plan_digest
        ),
    )


def _validate_input(
    circuits: tuple[BalanceableCircuit, ...],
    phases: tuple[FaseAlimentacao, ...],
) -> tuple[FaseAlimentacao, ...]:
    if not isinstance(circuits, tuple) or not circuits:
        raise EngineeringCalculationError("circuits deve ser uma tupla nao vazia.")
    if any(not isinstance(circuit, BalanceableCircuit) for circuit in circuits):
        raise EngineeringCalculationError("circuits deve conter BalanceableCircuit.")
    if len({circuit.identificacao for circuit in circuits}) != len(circuits):
        raise EngineeringCalculationError("circuits possui identificacoes duplicadas.")
    if not isinstance(phases, tuple) or not phases:
        raise EngineeringCalculationError(
            "available_phases deve ser uma tupla nao vazia."
        )
    if any(not isinstance(phase, FaseAlimentacao) for phase in phases):
        raise EngineeringCalculationError("available_phases contem fase invalida.")
    if len(set(phases)) != len(phases):
        raise EngineeringCalculationError("available_phases possui fases duplicadas.")
    canonical = tuple(sorted(phases, key=lambda phase: phase.value))
    if phases != canonical:
        raise EngineeringCalculationError(
            "available_phases deve seguir ordem canonica."
        )
    if any(
        circuit.fase_atual is not None and circuit.fase_atual not in phases
        for circuit in circuits
    ):
        raise EngineeringCalculationError("circuito usa fase atual indisponivel.")
    return phases


def _baseline_result(
    circuits: tuple[BalanceableCircuit, ...],
    phases: tuple[FaseAlimentacao, ...],
    fixed_phase_currents: tuple[Decimal, ...],
    score_precision: int,
) -> tuple[tuple[Decimal, Decimal, Decimal], dict[FaseAlimentacao, Decimal]] | None:
    if any(circuit.fase_atual is None for circuit in circuits):
        return None
    assignments: tuple[FaseAlimentacao, ...] = tuple(
        circuit.fase_atual for circuit in circuits if circuit.fase_atual is not None
    )
    return _score(assignments, circuits, phases, fixed_phase_currents, score_precision)


def _exact_assignments(
    circuits: tuple[BalanceableCircuit, ...],
    phases: tuple[FaseAlimentacao, ...],
    fixed_phase_currents: tuple[Decimal, ...],
    score_precision: int,
) -> tuple[FaseAlimentacao, ...]:
    best: tuple[FaseAlimentacao, ...] | None = None
    best_key: tuple[tuple[Decimal, Decimal, Decimal], tuple[str, ...]] | None = None
    for candidate in product(phases, repeat=len(circuits)):
        score, _ = _score(
            candidate, circuits, phases, fixed_phase_currents, score_precision
        )
        key = (score, tuple(phase.value for phase in candidate))
        if best_key is None or key < best_key:
            best, best_key = candidate, key
    assert best is not None
    return best


def _heuristic_assignments(
    circuits: tuple[BalanceableCircuit, ...],
    phases: tuple[FaseAlimentacao, ...],
    fixed_phase_currents: tuple[Decimal, ...],
    score_precision: int,
) -> tuple[FaseAlimentacao, ...]:
    indices = sorted(
        range(len(circuits)),
        key=lambda index: (-circuits[index].corrente, circuits[index].identificacao),
    )
    chosen: list[FaseAlimentacao | None] = [None] * len(circuits)
    for index in indices:
        candidates = []
        for phase in phases:
            chosen[index] = phase
            partial = tuple(item if item is not None else phases[0] for item in chosen)
            candidates.append(
                (
                    _score(
                        partial,
                        circuits,
                        phases,
                        fixed_phase_currents,
                        score_precision,
                    )[0],
                    phase,
                )
            )
        chosen[index] = min(candidates, key=lambda item: (item[0], item[1].value))[1]

    current = tuple(item for item in chosen if item is not None)
    improved = True
    while improved:
        improved = False
        current_key, _ = _score(
            current, circuits, phases, fixed_phase_currents, score_precision
        )
        for index in range(len(circuits)):
            for phase in phases:
                candidate = (*current[:index], phase, *current[index + 1 :])
                candidate_key, _ = _score(
                    candidate,
                    circuits,
                    phases,
                    fixed_phase_currents,
                    score_precision,
                )
                if candidate_key < current_key:
                    current, current_key, improved = candidate, candidate_key, True
    return current


def _score(
    assignments: tuple[FaseAlimentacao, ...],
    circuits: tuple[BalanceableCircuit, ...],
    phases: tuple[FaseAlimentacao, ...],
    fixed_phase_currents: tuple[Decimal, ...],
    score_precision: int,
) -> tuple[tuple[Decimal, Decimal, Decimal], dict[FaseAlimentacao, Decimal]]:
    totals = dict(zip(phases, fixed_phase_currents, strict=True))
    with localcontext() as context:
        context.prec = score_precision
        for circuit, phase in zip(circuits, assignments, strict=True):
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
    return (maximum, maximum - minimum, pair_sum), totals


def _validate_fixed_phase_currents(
    fixed_phase_currents: tuple[tuple[FaseAlimentacao, Decimal], ...] | None,
    phases: tuple[FaseAlimentacao, ...],
) -> tuple[Decimal, ...]:
    if fixed_phase_currents is None:
        return tuple(Decimal("0") for _ in phases)
    if not isinstance(fixed_phase_currents, tuple) or len(fixed_phase_currents) != len(
        phases
    ):
        raise EngineeringCalculationError(
            "fixed_phase_currents deve conter uma corrente por fase disponivel."
        )
    values: list[Decimal] = []
    for expected_phase, item in zip(phases, fixed_phase_currents, strict=True):
        if (
            not isinstance(item, tuple)
            or len(item) != 2
            or item[0] is not expected_phase
        ):
            raise EngineeringCalculationError(
                "fixed_phase_currents deve seguir a ordem canonica das fases."
            )
        current = item[1]
        if not isinstance(current, Decimal) or not current.is_finite():
            raise EngineeringCalculationError(
                "corrente fixa por fase deve ser um valor decimal finito."
            )
        if current < Decimal("0"):
            raise EngineeringCalculationError(
                "corrente fixa por fase nao pode ser negativa."
            )
        values.append(current)
    return tuple(values)


def _fixed_phase_currents_from_result(
    result: ResidentialPhaseMetricsReproducibleResult,
    *,
    eligible_circuit_ids: set[str],
    phases: tuple[FaseAlimentacao, ...],
) -> tuple[tuple[FaseAlimentacao, Decimal], ...]:
    """Sum calculated circuits that the suggestion will keep in place."""

    plan = result.estado_reproduzivel.connection_plan
    if plan is None:
        raise EngineeringCalculationError("plano de ligacoes reproduzivel ausente.")
    phase_by_circuit = {
        association.identificacao_circuito: association.ligacao.fases_utilizadas
        for association in plan.associacoes
    }
    fixed_totals = {phase: Decimal("0") for phase in phases}
    fixed_circuits = tuple(
        circuit
        for circuit in result.correntes.circuitos
        if circuit.identificacao not in eligible_circuit_ids
    )
    currents = tuple(circuit.corrente.valor for circuit in fixed_circuits)
    with localcontext() as context:
        context.prec = _exact_addition_precision(currents)
        for circuit in fixed_circuits:
            circuit_phases = phase_by_circuit.get(circuit.identificacao)
            if circuit_phases is None:
                raise EngineeringCalculationError(
                    "circuito fixo sem ligacao no plano reproduzivel."
                )
            for phase in circuit_phases:
                fixed_totals[phase] += circuit.corrente.valor
    return tuple((phase, fixed_totals[phase]) for phase in phases)


def _exact_addition_precision(values: tuple[Decimal, ...]) -> int:
    if not values:
        return 28
    exponents = tuple(_finite_decimal_exponent(value) for value in values)
    minimum_exponent = min(exponents)
    maximum_adjusted = max(value.adjusted() for value in values)
    carry_digits = len(str(len(values)))
    return max(28, maximum_adjusted - minimum_exponent + carry_digits + 1)


def _finite_decimal_exponent(value: Decimal) -> int:
    exponent = value.as_tuple().exponent
    if not isinstance(exponent, int):
        raise EngineeringCalculationError("corrente deve possuir valor decimal finito.")
    return exponent


__all__ = [
    "EXACT_CIRCUIT_LIMIT",
    "BalanceableCircuit",
    "PhaseBalanceSuggestion",
    "SuggestedPhaseAssignment",
    "suggest_monophase_balance",
    "suggest_reproducible_monophase_balance",
]
