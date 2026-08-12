"""Deterministic current calculation algorithms."""

from eletrocopilot.engineering.currents.connection_current import (
    calcular_corrente_circuito_por_ligacao,
)
from eletrocopilot.engineering.currents.connection_voltage import (
    CircuitConnectionVoltageKind,
    CircuitConnectionVoltageResolution,
    resolver_tensao_ligacao_circuito,
)
from eletrocopilot.engineering.currents.residential import (
    CircuitCurrentCalculationResult,
    CircuitCurrentResult,
    CircuitVoltageResolution,
    calcular_corrente_circuito,
    calcular_correntes_divisao_circuitos,
)

__all__ = [
    "CircuitConnectionVoltageKind",
    "CircuitConnectionVoltageResolution",
    "CircuitCurrentCalculationResult",
    "CircuitCurrentResult",
    "CircuitVoltageResolution",
    "calcular_corrente_circuito",
    "calcular_corrente_circuito_por_ligacao",
    "calcular_correntes_divisao_circuitos",
    "resolver_tensao_ligacao_circuito",
]
