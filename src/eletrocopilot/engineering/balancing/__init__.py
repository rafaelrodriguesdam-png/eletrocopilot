"""Deterministic descriptive phase-current aggregation."""

from eletrocopilot.engineering.balancing.phase_currents import (
    PhaseCurrent,
    PhaseCurrentAggregationResult,
    agregar_correntes_por_fase,
)

__all__ = [
    "PhaseCurrent",
    "PhaseCurrentAggregationResult",
    "agregar_correntes_por_fase",
]
