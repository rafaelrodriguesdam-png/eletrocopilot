"""Physical quantity value objects.

These value objects validate only physical and structural constraints. They do
not implement ABNT NBR 5410 rules, commercial catalog restrictions, or design
criteria.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from typing import ClassVar

from eletrocopilot.domain.exceptions import DomainValidationError


@dataclass(frozen=True, slots=True)
class _DecimalQuantity:
    """Base immutable decimal quantity with unit metadata."""

    valor: Decimal

    nome: ClassVar[str] = "grandeza"
    unidade: ClassVar[str] = ""
    permite_zero: ClassVar[bool] = False
    valor_maximo: ClassVar[Decimal | None] = None

    def __post_init__(self) -> None:
        decimal_value = _coerce_decimal(self.valor, self.nome)
        self._validate_lower_bound(decimal_value)
        self._validate_upper_bound(decimal_value)
        object.__setattr__(self, "valor", decimal_value)

    def __str__(self) -> str:
        return f"{self.valor} {self.unidade}".strip()

    def as_decimal(self) -> Decimal:
        """Return the underlying decimal value."""

        return self.valor

    @classmethod
    def _validate_lower_bound(cls, value: Decimal) -> None:
        if cls.permite_zero:
            if value < 0:
                msg = f"{cls.nome} nao pode ser negativo."
                raise DomainValidationError(msg)
            return

        if value <= 0:
            msg = f"{cls.nome} deve ser maior que zero."
            raise DomainValidationError(msg)

    @classmethod
    def _validate_upper_bound(cls, value: Decimal) -> None:
        if cls.valor_maximo is not None and value > cls.valor_maximo:
            msg = f"{cls.nome} deve ser menor ou igual a {cls.valor_maximo}."
            raise DomainValidationError(msg)


class AreaM2(_DecimalQuantity):
    """Area in square meters."""

    nome: ClassVar[str] = "area"
    unidade: ClassVar[str] = "m2"


class PerimetroM(_DecimalQuantity):
    """Perimeter in meters."""

    nome: ClassVar[str] = "perimetro"
    unidade: ClassVar[str] = "m"


class ComprimentoM(_DecimalQuantity):
    """Length in meters."""

    nome: ClassVar[str] = "comprimento"
    unidade: ClassVar[str] = "m"


class PotenciaVA(_DecimalQuantity):
    """Apparent power in volt-amperes."""

    nome: ClassVar[str] = "potencia aparente"
    unidade: ClassVar[str] = "VA"


class PotenciaW(_DecimalQuantity):
    """Active power in watts."""

    nome: ClassVar[str] = "potencia ativa"
    unidade: ClassVar[str] = "W"


class TensaoV(_DecimalQuantity):
    """Electrical voltage in volts."""

    nome: ClassVar[str] = "tensao"
    unidade: ClassVar[str] = "V"


class CorrenteA(_DecimalQuantity):
    """Electrical current in amperes.

    Zero is allowed because a measured or calculated current can be absent
    before loads are associated. Design-specific minimums belong elsewhere.
    """

    nome: ClassVar[str] = "corrente"
    unidade: ClassVar[str] = "A"
    permite_zero: ClassVar[bool] = True


class BitolaCondutorMM2(_DecimalQuantity):
    """Conductor cross-sectional area in square millimeters.

    The value is not restricted to commercial or normative sections in this
    phase.
    """

    nome: ClassVar[str] = "bitola do condutor"
    unidade: ClassVar[str] = "mm2"


class QuedaTensaoPercentual(_DecimalQuantity):
    """Voltage drop expressed as a percentage from 0 to 100."""

    nome: ClassVar[str] = "queda de tensao percentual"
    unidade: ClassVar[str] = "%"
    permite_zero: ClassVar[bool] = True
    valor_maximo: ClassVar[Decimal | None] = Decimal("100")


def _coerce_decimal(value: object, field_name: str) -> Decimal:
    if isinstance(value, bool):
        msg = f"{field_name} deve ser numerico."
        raise DomainValidationError(msg)

    try:
        decimal_value = value if isinstance(value, Decimal) else Decimal(str(value))
    except (InvalidOperation, ValueError) as exc:
        msg = f"{field_name} deve ser numerico."
        raise DomainValidationError(msg) from exc

    if not decimal_value.is_finite():
        msg = f"{field_name} deve ser finito."
        raise DomainValidationError(msg)

    return decimal_value
