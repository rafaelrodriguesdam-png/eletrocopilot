"""Operational safety policy for decimal values received at system boundaries.

The limits in this module protect parsing, arithmetic and fixed-point
serialization. They are not electrical design limits and do not represent
requirements from ABNT NBR 5410.
"""

from __future__ import annotations

from decimal import Decimal, InvalidOperation
from enum import StrEnum

SAFE_DECIMAL_MAX_SIGNIFICANT_DIGITS = 28
SAFE_DECIMAL_MIN_EXPONENT = -39
SAFE_DECIMAL_MAX_EXPONENT = 12
SAFE_DECIMAL_MIN_ADJUSTED_EXPONENT = -12
SAFE_DECIMAL_MAX_ADJUSTED_EXPONENT = 12
SAFE_DECIMAL_MAX_FIXED_CHARACTERS = 64
MAX_LOAD_QUANTITY = 1_000_000

MIN_AMBIENT_TEMPERATURE_C = Decimal("-50")
MAX_AMBIENT_TEMPERATURE_C = Decimal("100")


class DecimalSafetyReason(StrEnum):
    """Reason why a decimal value failed the operational policy."""

    INVALID_NUMBER = "invalid_number"
    NON_FINITE = "non_finite"
    UNSAFE_COMPUTATIONAL_RANGE = "unsafe_computational_range"
    NOT_POSITIVE = "not_positive"
    BELOW_FIELD_MINIMUM = "below_field_minimum"
    ABOVE_FIELD_MAXIMUM = "above_field_maximum"


class DecimalSafetyError(ValueError):
    """Raised when a value violates a classified decimal safety constraint."""

    def __init__(self, reason: DecimalSafetyReason) -> None:
        self.reason = reason
        super().__init__(_reason_message(reason))


class LoadQuantitySafetyReason(StrEnum):
    """Reason why a declared load quantity failed the operational policy."""

    INVALID_TYPE = "invalid_type"
    NOT_POSITIVE = "not_positive"
    ABOVE_MAXIMUM = "above_maximum"


class LoadQuantitySafetyError(ValueError):
    """Raised when a load quantity violates an operational safety constraint."""

    def __init__(self, reason: LoadQuantitySafetyReason) -> None:
        self.reason = reason
        super().__init__(_load_quantity_reason_message(reason))


def coerce_safe_decimal(value: object) -> Decimal:
    """Coerce a supported scalar to a finite, computationally safe Decimal."""

    if isinstance(value, bool) or not isinstance(value, Decimal | int | float | str):
        raise DecimalSafetyError(DecimalSafetyReason.INVALID_NUMBER)

    try:
        decimal_value = value if isinstance(value, Decimal) else Decimal(str(value))
    except (InvalidOperation, ValueError) as exc:
        raise DecimalSafetyError(DecimalSafetyReason.INVALID_NUMBER) from exc

    if not decimal_value.is_finite():
        raise DecimalSafetyError(DecimalSafetyReason.NON_FINITE)
    if not _is_within_operational_limits(decimal_value):
        raise DecimalSafetyError(DecimalSafetyReason.UNSAFE_COMPUTATIONAL_RANGE)
    return decimal_value


def validate_positive_safe_decimal(value: object) -> Decimal:
    """Return a safe decimal that is strictly greater than zero."""

    decimal_value = coerce_safe_decimal(value)
    if decimal_value <= Decimal("0"):
        raise DecimalSafetyError(DecimalSafetyReason.NOT_POSITIVE)
    return decimal_value


def validate_safe_decimal_range(
    value: object,
    *,
    minimum: Decimal,
    maximum: Decimal,
) -> Decimal:
    """Return a safe decimal inside an inclusive field-specific interval."""

    decimal_value = coerce_safe_decimal(value)
    if decimal_value < minimum:
        raise DecimalSafetyError(DecimalSafetyReason.BELOW_FIELD_MINIMUM)
    if decimal_value > maximum:
        raise DecimalSafetyError(DecimalSafetyReason.ABOVE_FIELD_MAXIMUM)
    return decimal_value


def validate_load_quantity(value: object) -> int:
    """Return a load quantity inside the non-normative operational interval."""

    if isinstance(value, bool) or not isinstance(value, int):
        raise LoadQuantitySafetyError(LoadQuantitySafetyReason.INVALID_TYPE)
    if value <= 0:
        raise LoadQuantitySafetyError(LoadQuantitySafetyReason.NOT_POSITIVE)
    if value > MAX_LOAD_QUANTITY:
        raise LoadQuantitySafetyError(LoadQuantitySafetyReason.ABOVE_MAXIMUM)
    return value


def safe_decimal_to_fixed_string(value: object) -> str:
    """Serialize a safe decimal in the existing fixed-point JSON format."""

    decimal_value = coerce_safe_decimal(value)
    return format(decimal_value, "f")


def safe_decimal_fixed_length(value: Decimal) -> int:
    """Estimate ``format(value, "f")`` length without materializing the text."""

    sign_length = 1 if value.is_signed() else 0
    decimal_tuple = value.as_tuple()
    digits_length = len(decimal_tuple.digits)
    exponent = int(decimal_tuple.exponent)
    if value.is_zero():
        return sign_length + (1 if exponent >= 0 else 2 - exponent)
    if exponent >= 0:
        return sign_length + digits_length + exponent
    if digits_length + exponent > 0:
        return sign_length + digits_length + 1
    return sign_length + 2 - exponent


def _is_within_operational_limits(value: Decimal) -> bool:
    decimal_tuple = value.as_tuple()
    exponent = int(decimal_tuple.exponent)
    adjusted_exponent = value.adjusted()
    return (
        _significant_digit_count(decimal_tuple.digits)
        <= SAFE_DECIMAL_MAX_SIGNIFICANT_DIGITS
        and SAFE_DECIMAL_MIN_EXPONENT <= exponent <= SAFE_DECIMAL_MAX_EXPONENT
        and SAFE_DECIMAL_MIN_ADJUSTED_EXPONENT
        <= adjusted_exponent
        <= SAFE_DECIMAL_MAX_ADJUSTED_EXPONENT
        and safe_decimal_fixed_length(value) <= SAFE_DECIMAL_MAX_FIXED_CHARACTERS
    )


def _significant_digit_count(digits: tuple[int, ...]) -> int:
    first_non_zero = next((index for index, digit in enumerate(digits) if digit), None)
    if first_non_zero is None:
        return 1

    last_non_zero = len(digits) - 1
    while digits[last_non_zero] == 0:
        last_non_zero -= 1
    return last_non_zero - first_non_zero + 1


def _reason_message(reason: DecimalSafetyReason) -> str:
    messages = {
        DecimalSafetyReason.INVALID_NUMBER: "valor deve ser numerico.",
        DecimalSafetyReason.NON_FINITE: "valor deve ser finito.",
        DecimalSafetyReason.UNSAFE_COMPUTATIONAL_RANGE: (
            "valor esta fora da faixa computacional segura."
        ),
        DecimalSafetyReason.NOT_POSITIVE: "valor deve ser maior que zero.",
        DecimalSafetyReason.BELOW_FIELD_MINIMUM: (
            "valor esta abaixo do minimo permitido para o campo."
        ),
        DecimalSafetyReason.ABOVE_FIELD_MAXIMUM: (
            "valor esta acima do maximo permitido para o campo."
        ),
    }
    return messages[reason]


def _load_quantity_reason_message(reason: LoadQuantitySafetyReason) -> str:
    messages = {
        LoadQuantitySafetyReason.INVALID_TYPE: (
            "quantidade da carga deve ser um numero inteiro, nao booleano."
        ),
        LoadQuantitySafetyReason.NOT_POSITIVE: (
            "quantidade da carga deve ser maior que zero."
        ),
        LoadQuantitySafetyReason.ABOVE_MAXIMUM: (
            "quantidade da carga excede o limite operacional de "
            f"{MAX_LOAD_QUANTITY}."
        ),
    }
    return messages[reason]
