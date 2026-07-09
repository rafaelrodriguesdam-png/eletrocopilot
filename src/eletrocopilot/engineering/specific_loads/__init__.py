"""Deterministic specific-load algorithms."""

from eletrocopilot.engineering.specific_loads.residential import (
    SPECIFIC_LOAD_TYPES,
    SpecificLoadPowerResult,
    calcular_potencia_total_cargas_especificas,
)

__all__ = [
    "SPECIFIC_LOAD_TYPES",
    "SpecificLoadPowerResult",
    "calcular_potencia_total_cargas_especificas",
]
