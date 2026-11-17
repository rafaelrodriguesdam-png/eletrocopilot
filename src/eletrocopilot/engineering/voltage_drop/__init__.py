"""Isolated deterministic voltage-drop kernel for declared two-wire circuits."""

from eletrocopilot.engineering.voltage_drop.residential import (
    FORMULA_SOURCE,
    MODEL_VERSION,
    DeclaredVoltageDropLimit,
    VoltageDropCableParameters,
    VoltageDropHypothesis,
    VoltageDropInput,
    VoltageDropResult,
    VoltageDropStatus,
    calcular_queda_tensao,
)

__all__ = [
    "FORMULA_SOURCE",
    "MODEL_VERSION",
    "DeclaredVoltageDropLimit",
    "VoltageDropCableParameters",
    "VoltageDropHypothesis",
    "VoltageDropInput",
    "VoltageDropResult",
    "VoltageDropStatus",
    "calcular_queda_tensao",
]
