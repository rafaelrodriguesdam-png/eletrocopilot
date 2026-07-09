"""Preparation and future deterministic conductor sizing algorithms."""

from eletrocopilot.engineering.conductors.preparation import (
    ConductorSizingPreparationResult,
    preparar_dimensionamento_condutor,
)
from eletrocopilot.engineering.conductors.residential import (
    PreliminaryConductorSizingResult,
    dimensionar_condutor_preliminar,
)

__all__ = [
    "ConductorSizingPreparationResult",
    "PreliminaryConductorSizingResult",
    "dimensionar_condutor_preliminar",
    "preparar_dimensionamento_condutor",
]
