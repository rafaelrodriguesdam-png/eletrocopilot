"""Deterministic descriptive phase-current aggregation and metrics."""

from eletrocopilot.engineering.balancing.phase_application import (
    PhaseSuggestionApplicationResult,
    apply_phase_balance_suggestion,
)
from eletrocopilot.engineering.balancing.phase_currents import (
    PhaseCurrent,
    PhaseCurrentAggregationResult,
    agregar_correntes_por_fase,
)
from eletrocopilot.engineering.balancing.phase_imbalance import (
    PhaseCurrentPairDifference,
    PhaseImbalanceMetrics,
    calcular_metricas_desequilibrio_fases,
)
from eletrocopilot.engineering.balancing.phase_metrics_reproducible import (
    ResidentialPhaseMetricsReproducibleResult,
    calcular_metricas_desequilibrio_fases_reproduziveis,
)
from eletrocopilot.engineering.balancing.phase_suggestion import (
    EXACT_CIRCUIT_LIMIT,
    BalanceableCircuit,
    PhaseBalanceSuggestion,
    SuggestedPhaseAssignment,
    suggest_monophase_balance,
    suggest_reproducible_monophase_balance,
)

__all__ = [
    "EXACT_CIRCUIT_LIMIT",
    "BalanceableCircuit",
    "PhaseBalanceSuggestion",
    "PhaseCurrent",
    "PhaseCurrentAggregationResult",
    "PhaseCurrentPairDifference",
    "PhaseImbalanceMetrics",
    "PhaseSuggestionApplicationResult",
    "ResidentialPhaseMetricsReproducibleResult",
    "SuggestedPhaseAssignment",
    "agregar_correntes_por_fase",
    "apply_phase_balance_suggestion",
    "calcular_metricas_desequilibrio_fases",
    "calcular_metricas_desequilibrio_fases_reproduziveis",
    "suggest_monophase_balance",
    "suggest_reproducible_monophase_balance",
]
