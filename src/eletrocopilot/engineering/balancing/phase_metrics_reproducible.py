"""Reproducible orchestration of descriptive residential phase metrics."""

from __future__ import annotations

from dataclasses import dataclass

from eletrocopilot.domain.entities import SistemaAlimentacao
from eletrocopilot.engineering.balancing.phase_currents import (
    PhaseCurrentAggregationResult,
    agregar_correntes_por_fase,
)
from eletrocopilot.engineering.balancing.phase_imbalance import (
    PhaseImbalanceMetrics,
    calcular_metricas_desequilibrio_fases,
)
from eletrocopilot.engineering.circuits.connections import PlanoLigacoesCircuitos
from eletrocopilot.engineering.circuits.residential import CircuitDivisionResult
from eletrocopilot.engineering.currents.connection_plan import (
    CircuitConnectionPlanCurrentResult,
)
from eletrocopilot.engineering.currents.connection_reproducible import (
    calcular_correntes_plano_ligacoes_reproduziveis,
)
from eletrocopilot.engineering.provenance.models import (
    CalculationFingerprint,
    ProvenanceValidationError,
)
from eletrocopilot.engineering.provenance.residential_connections import (
    ResidentialReproducibleState,
)


@dataclass(frozen=True, slots=True)
class ResidentialPhaseMetricsReproducibleResult:
    """Derived phase metrics tied to one existing reproducible connection state."""

    correntes: CircuitConnectionPlanCurrentResult
    correntes_por_fase: PhaseCurrentAggregationResult
    metricas: PhaseImbalanceMetrics
    estado_reproduzivel: ResidentialReproducibleState


def calcular_metricas_desequilibrio_fases_reproduziveis(
    divisao: CircuitDivisionResult,
    *,
    plano: PlanoLigacoesCircuitos,
    calculation_fingerprint: CalculationFingerprint,
) -> ResidentialPhaseMetricsReproducibleResult:
    """Calculate currents, aggregation and metrics under one reproducible state."""

    resultado_correntes = calcular_correntes_plano_ligacoes_reproduziveis(
        divisao,
        plano=plano,
        calculation_fingerprint=calculation_fingerprint,
    )

    sistema = divisao.projeto.sistema_alimentacao
    if not isinstance(sistema, SistemaAlimentacao):
        raise ProvenanceValidationError(
            "projeto deve expor sistema_alimentacao explicitamente."
        )

    correntes_por_fase = agregar_correntes_por_fase(
        divisao,
        plano=plano,
        sistema=sistema,
        resultado_correntes=resultado_correntes.correntes,
    )

    metricas = calcular_metricas_desequilibrio_fases(correntes_por_fase)

    return ResidentialPhaseMetricsReproducibleResult(
        correntes=resultado_correntes.correntes,
        correntes_por_fase=correntes_por_fase,
        metricas=metricas,
        estado_reproduzivel=resultado_correntes.estado_reproduzivel,
    )


__all__ = [
    "ResidentialPhaseMetricsReproducibleResult",
    "calcular_metricas_desequilibrio_fases_reproduziveis",
]
