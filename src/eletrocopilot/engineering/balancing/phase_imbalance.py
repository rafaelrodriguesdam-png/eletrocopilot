"""Deterministic descriptive phase-current imbalance metrics."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, localcontext

from eletrocopilot.domain.enums import FaseAlimentacao
from eletrocopilot.domain.value_objects import CorrenteA
from eletrocopilot.engineering.balancing.phase_currents import (
    PhaseCurrent,
    PhaseCurrentAggregationResult,
)
from eletrocopilot.engineering.exceptions import EngineeringCalculationError
from eletrocopilot.engineering.memorial import CalculationLedger


@dataclass(frozen=True, slots=True)
class PhaseCurrentPairDifference:
    """Absolute current difference between two declared supply phases."""

    fase_a: FaseAlimentacao
    fase_b: FaseAlimentacao
    diferenca: CorrenteA


@dataclass(frozen=True, slots=True)
class PhaseImbalanceMetrics:
    """Purely descriptive current metrics for the available phases."""

    corrente_minima: CorrenteA
    corrente_maxima: CorrenteA
    amplitude: CorrenteA
    fases_minimas: tuple[FaseAlimentacao, ...]
    fases_maximas: tuple[FaseAlimentacao, ...]
    diferencas_pares: tuple[PhaseCurrentPairDifference, ...]
    circuitos_pendentes: tuple[str, ...]
    ledger: CalculationLedger


def calcular_metricas_desequilibrio_fases(
    resultado: PhaseCurrentAggregationResult,
) -> PhaseImbalanceMetrics:
    """Calculate descriptive metrics from an already aggregated phase result."""

    _validate_aggregation_result(resultado)

    values = tuple(item.corrente.valor for item in resultado.fases)
    minimum = min(values)
    maximum = max(values)
    precision = _calculate_difference_precision(values)

    with localcontext() as context:
        context.prec = max(context.prec, precision)

        amplitude_value = maximum - minimum

        pair_differences = tuple(
            PhaseCurrentPairDifference(
                fase_a=resultado.fases[index_a].fase,
                fase_b=resultado.fases[index_b].fase,
                diferenca=CorrenteA(
                    abs(
                        resultado.fases[index_a].corrente.valor
                        - resultado.fases[index_b].corrente.valor
                    )
                ),
            )
            for index_a in range(len(resultado.fases))
            for index_b in range(index_a + 1, len(resultado.fases))
        )

    minimum_phases = tuple(
        item.fase for item in resultado.fases if item.corrente.valor == minimum
    )
    maximum_phases = tuple(
        item.fase for item in resultado.fases if item.corrente.valor == maximum
    )

    return PhaseImbalanceMetrics(
        corrente_minima=CorrenteA(minimum),
        corrente_maxima=CorrenteA(maximum),
        amplitude=CorrenteA(amplitude_value),
        fases_minimas=minimum_phases,
        fases_maximas=maximum_phases,
        diferencas_pares=pair_differences,
        circuitos_pendentes=resultado.circuitos_pendentes,
        ledger=CalculationLedger(
            contexto="Metricas descritivas de desequilibrio entre fases"
        ),
    )


def _validate_aggregation_result(resultado: object) -> None:
    if not isinstance(resultado, PhaseCurrentAggregationResult):
        raise EngineeringCalculationError(
            "resultado deve ser PhaseCurrentAggregationResult."
        )

    if not isinstance(resultado.fases, tuple):
        raise EngineeringCalculationError("fases agregadas devem ser uma tupla.")
    if not resultado.fases:
        raise EngineeringCalculationError(
            "resultado agregado deve possuir pelo menos uma fase."
        )

    actual_phases: list[FaseAlimentacao] = []
    for item in resultado.fases:
        if not isinstance(item, PhaseCurrent):
            raise EngineeringCalculationError("itens de fase devem ser PhaseCurrent.")
        if not isinstance(item.fase, FaseAlimentacao):
            raise EngineeringCalculationError("fase agregada invalida.")
        if not isinstance(item.corrente, CorrenteA):
            raise EngineeringCalculationError("corrente de fase invalida.")
        actual_phases.append(item.fase)

    if len(set(actual_phases)) != len(actual_phases):
        raise EngineeringCalculationError("resultado possui fases duplicadas.")

    canonical = tuple(
        fase
        for fase in (
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_2,
            FaseAlimentacao.FASE_3,
        )
        if fase in actual_phases
    )
    if tuple(actual_phases) != canonical:
        raise EngineeringCalculationError(
            "fases agregadas devem seguir a ordem canonica."
        )

    pending = resultado.circuitos_pendentes
    if not isinstance(pending, tuple):
        raise EngineeringCalculationError("circuitos pendentes devem ser uma tupla.")
    if any(not isinstance(identifier, str) or not identifier for identifier in pending):
        raise EngineeringCalculationError(
            "identificacoes pendentes devem ser textos nao vazios."
        )
    if len(set(pending)) != len(pending):
        raise EngineeringCalculationError(
            "circuitos pendentes possuem identificacoes duplicadas."
        )


def _finite_decimal_exponent(value: Decimal) -> int:
    exponent = value.as_tuple().exponent
    if not isinstance(exponent, int):
        raise EngineeringCalculationError("corrente deve possuir valor decimal finito.")
    return exponent


def _calculate_difference_precision(values: tuple[Decimal, ...]) -> int:
    minimum_exponent = min(_finite_decimal_exponent(value) for value in values)
    maximum_adjusted = max(value.adjusted() for value in values)
    carry_digits = len(str(len(values)))
    exact_precision = maximum_adjusted - minimum_exponent + carry_digits + 1
    return max(28, exact_precision)


__all__ = [
    "PhaseCurrentPairDifference",
    "PhaseImbalanceMetrics",
    "calcular_metricas_desequilibrio_fases",
]
