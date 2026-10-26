"""Presentation read model for descriptive manual phase balancing."""

from __future__ import annotations

from dataclasses import dataclass

from eletrocopilot.domain.enums import FaseAlimentacao
from eletrocopilot.engineering.balancing import (
    PhaseBalanceSuggestion,
    ResidentialPhaseMetricsReproducibleResult,
)
from eletrocopilot.infrastructure.reports.formatting import format_current_a

_PHASE_LABELS = {
    FaseAlimentacao.FASE_1: "F1",
    FaseAlimentacao.FASE_2: "F2",
    FaseAlimentacao.FASE_3: "F3",
}


@dataclass(frozen=True, slots=True)
class StreamlitPhaseCurrentView:
    """One already calculated phase current prepared for presentation."""

    fase: str
    corrente: str


@dataclass(frozen=True, slots=True)
class StreamlitPhasePairDifferenceView:
    """One already calculated phase-current difference for presentation."""

    fases: str
    diferenca: str


@dataclass(frozen=True, slots=True)
class StreamlitPhaseCurrentComparisonView:
    """Engine-calculated phase current before and after a proposal."""

    fase: str
    antes: str
    depois: str


@dataclass(frozen=True, slots=True)
class StreamlitManualPhaseBalanceView:
    """Read-only presentation model for the current manual phase plan."""

    correntes_fases: tuple[StreamlitPhaseCurrentView, ...]
    corrente_minima: str
    corrente_maxima: str
    amplitude: str
    fases_minimas: str
    fases_maximas: str
    diferencas_pares: tuple[StreamlitPhasePairDifferenceView, ...]
    circuitos_pendentes: tuple[str, ...]
    state_digest: str


@dataclass(frozen=True, slots=True)
class StreamlitPhaseBalanceSuggestionView:
    """Read-only suggestion prepared by the engineering layer."""

    status: str
    method: str
    optimality_notice: str
    changes: tuple[tuple[str, str, str], ...]
    current_comparison: tuple[StreamlitPhaseCurrentComparisonView, ...] = ()


def build_streamlit_manual_phase_balance_view(
    resultado: ResidentialPhaseMetricsReproducibleResult,
) -> StreamlitManualPhaseBalanceView:
    """Convert deterministic phase metrics into a read-only UI model."""

    if not isinstance(resultado, ResidentialPhaseMetricsReproducibleResult):
        raise TypeError("resultado deve ser ResidentialPhaseMetricsReproducibleResult.")

    metricas = resultado.metricas

    return StreamlitManualPhaseBalanceView(
        correntes_fases=tuple(
            StreamlitPhaseCurrentView(
                fase=_PHASE_LABELS[item.fase],
                corrente=format_current_a(item.corrente),
            )
            for item in resultado.correntes_por_fase.fases
        ),
        corrente_minima=format_current_a(metricas.corrente_minima),
        corrente_maxima=format_current_a(metricas.corrente_maxima),
        amplitude=format_current_a(metricas.amplitude),
        fases_minimas=" + ".join(
            _PHASE_LABELS[fase] for fase in metricas.fases_minimas
        ),
        fases_maximas=" + ".join(
            _PHASE_LABELS[fase] for fase in metricas.fases_maximas
        ),
        diferencas_pares=tuple(
            StreamlitPhasePairDifferenceView(
                fases=(
                    f"{_PHASE_LABELS[item.fase_a]} - " f"{_PHASE_LABELS[item.fase_b]}"
                ),
                diferenca=format_current_a(item.diferenca),
            )
            for item in metricas.diferencas_pares
        ),
        circuitos_pendentes=metricas.circuitos_pendentes,
        state_digest=resultado.estado_reproduzivel.state_digest,
    )


def build_streamlit_phase_balance_suggestion_view(
    suggestion: PhaseBalanceSuggestion,
) -> StreamlitPhaseBalanceSuggestionView:
    """Convert an already calculated suggestion without recalculating it."""

    if not isinstance(suggestion, PhaseBalanceSuggestion):
        raise TypeError("suggestion deve ser PhaseBalanceSuggestion.")
    return StreamlitPhaseBalanceSuggestionView(
        status=suggestion.status,
        method=suggestion.method,
        optimality_notice=(
            "Solução ótima pela busca exata."
            if suggestion.is_optimal
            else "Sugestão heurística; não há alegação de solução ótima."
        ),
        current_comparison=(
            tuple(
                StreamlitPhaseCurrentComparisonView(
                    fase=_PHASE_LABELS[phase],
                    antes=format_current_a(current),
                    depois=format_current_a(dict(suggestion.phase_currents)[phase]),
                )
                for phase, current in suggestion.baseline_phase_currents
            )
            if suggestion.baseline_phase_currents is not None
            else ()
        ),
        changes=tuple(
            (
                item.identificacao_circuito,
                _PHASE_LABELS[item.fase_atual] if item.fase_atual else "Pendente",
                _PHASE_LABELS[item.fase_sugerida],
            )
            for item in suggestion.assignments
            if item.fase_atual != item.fase_sugerida
        ),
    )


__all__ = [
    "StreamlitManualPhaseBalanceView",
    "StreamlitPhaseBalanceSuggestionView",
    "StreamlitPhaseCurrentComparisonView",
    "StreamlitPhaseCurrentView",
    "StreamlitPhasePairDifferenceView",
    "build_streamlit_manual_phase_balance_view",
    "build_streamlit_phase_balance_suggestion_view",
]
