"""Deterministic current calculation algorithms."""

from eletrocopilot.engineering.currents.residential import (
    CircuitCurrentCalculationResult,
    CircuitCurrentResult,
    CircuitVoltageResolution,
    calcular_corrente_circuito,
    calcular_correntes_divisao_circuitos,
)

__all__ = [
    "CircuitCurrentCalculationResult",
    "CircuitCurrentResult",
    "CircuitVoltageResolution",
    "calcular_corrente_circuito",
    "calcular_correntes_divisao_circuitos",
]
