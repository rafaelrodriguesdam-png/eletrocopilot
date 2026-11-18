"""Persisted voltage-drop settings; route lengths remain a separate input."""

from __future__ import annotations

import re
from dataclasses import dataclass
from decimal import Decimal

from eletrocopilot.domain.numeric_safety import coerce_safe_decimal
from eletrocopilot.domain.validation import validate_required_text
from eletrocopilot.engineering.voltage_drop import (
    DeclaredVoltageDropLimit,
    VoltageDropCableParameters,
    VoltageDropHypothesis,
)


@dataclass(frozen=True, slots=True)
class StreamlitVoltageDropParametersInput:
    """Complete settings bound to a reviewed composition, without a second length."""

    identificacao_circuito: str
    assinatura_composicao: str
    parametros: VoltageDropCableParameters
    cos_phi: Decimal
    hipotese: VoltageDropHypothesis
    justificativa_modelo: str
    limite: DeclaredVoltageDropLimit | None = None

    def __post_init__(self) -> None:
        for name in ("identificacao_circuito", "justificativa_modelo"):
            object.__setattr__(
                self, name, validate_required_text(getattr(self, name), name)
            )
        if not isinstance(self.assinatura_composicao, str) or not re.fullmatch(
            r"[0-9a-f]{64}", self.assinatura_composicao
        ):
            raise ValueError("assinatura de composicao invalida.")
        if not isinstance(self.parametros, VoltageDropCableParameters):
            raise ValueError("parametros de cabo invalidos.")
        if not isinstance(self.cos_phi, Decimal):
            raise ValueError("cos_phi deve ser Decimal.")
        coerce_safe_decimal(self.cos_phi)
        if not 0 < self.cos_phi <= 1:
            raise ValueError("cos_phi deve estar entre zero exclusivo e um inclusivo.")
        if not isinstance(self.hipotese, VoltageDropHypothesis):
            raise ValueError("hipotese suportada obrigatoria.")
        if self.limite is not None and not isinstance(
            self.limite, DeclaredVoltageDropLimit
        ):
            raise ValueError("limite declarado invalido.")
