"""Isolated deterministic voltage-drop kernel for declared two-wire circuits."""

from eletrocopilot.engineering.voltage_drop.connections import (
    CircuitVoltageDropDeclaration,
    CircuitVoltageDropOutcome,
    CircuitVoltageDropPlanResult,
    CircuitVoltageDropState,
    avaliar_queda_tensao_circuitos,
    queda_tensao_circuitos_esta_atualizada,
)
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
    "CircuitVoltageDropDeclaration",
    "CircuitVoltageDropOutcome",
    "CircuitVoltageDropPlanResult",
    "CircuitVoltageDropState",
    "DeclaredVoltageDropLimit",
    "VoltageDropCableParameters",
    "VoltageDropHypothesis",
    "VoltageDropInput",
    "VoltageDropResult",
    "VoltageDropStatus",
    "avaliar_queda_tensao_circuitos",
    "calcular_queda_tensao",
    "queda_tensao_circuitos_esta_atualizada",
]
