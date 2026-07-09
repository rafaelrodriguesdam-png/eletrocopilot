"""Deterministic outlet algorithms."""

from eletrocopilot.engineering.outlets.residential import (
    TugPowerResult,
    TugQuantityResult,
    calcular_potencia_minima_tug,
    calcular_quantidade_minima_tug,
)

__all__ = [
    "TugPowerResult",
    "TugQuantityResult",
    "calcular_potencia_minima_tug",
    "calcular_quantidade_minima_tug",
]
