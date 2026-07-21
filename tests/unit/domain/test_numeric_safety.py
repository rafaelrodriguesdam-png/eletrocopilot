"""Tests for the shared operational Decimal safety policy."""

from decimal import Decimal, localcontext

import pytest

from eletrocopilot.domain.numeric_safety import (
    MAX_AMBIENT_TEMPERATURE_C,
    MAX_LOAD_QUANTITY,
    MIN_AMBIENT_TEMPERATURE_C,
    SAFE_DECIMAL_MAX_FIXED_CHARACTERS,
    SAFE_DECIMAL_MAX_SIGNIFICANT_DIGITS,
    DecimalSafetyError,
    DecimalSafetyReason,
    LoadQuantitySafetyError,
    LoadQuantitySafetyReason,
    coerce_safe_decimal,
    safe_decimal_fixed_length,
    safe_decimal_to_fixed_string,
    validate_load_quantity,
    validate_positive_safe_decimal,
    validate_safe_decimal_range,
)


@pytest.mark.parametrize("value", [None, True, False, [], {}, "nao-numerico"])
def test_rejects_invalid_decimal_values(value: object) -> None:
    with pytest.raises(DecimalSafetyError) as exc_info:
        coerce_safe_decimal(value)

    assert exc_info.value.reason == DecimalSafetyReason.INVALID_NUMBER


@pytest.mark.parametrize(
    "value",
    [
        Decimal("NaN"),
        Decimal("Infinity"),
        Decimal("-Infinity"),
        float("nan"),
        float("inf"),
        float("-inf"),
        "NaN",
        "Infinity",
        "-Infinity",
    ],
)
def test_rejects_non_finite_decimal_values(value: object) -> None:
    with pytest.raises(DecimalSafetyError) as exc_info:
        coerce_safe_decimal(value)

    assert exc_info.value.reason == DecimalSafetyReason.NON_FINITE


@pytest.mark.parametrize(
    "value",
    [
        Decimal("1e13"),
        Decimal("1e-13"),
        Decimal("1e308"),
        Decimal("1e999999999"),
        Decimal("1e-999999999"),
        Decimal("0e-999999999"),
        Decimal("1.2345678901234567890123456789"),
    ],
)
def test_rejects_values_outside_computational_policy(value: Decimal) -> None:
    with pytest.raises(DecimalSafetyError) as exc_info:
        coerce_safe_decimal(value)

    assert exc_info.value.reason == DecimalSafetyReason.UNSAFE_COMPUTATIONAL_RANGE


@pytest.mark.parametrize(
    "value",
    [
        Decimal("0"),
        Decimal("1e-12"),
        Decimal("-1e-12"),
        Decimal("1e12"),
        Decimal("-1e12"),
        Decimal("9.999999999999999999999999999e12"),
        Decimal("1.234567890123456789012345678"),
        Decimal("1.000000000000000000000000000e-12"),
        "127",
        "12.5",
        127,
        12.5,
    ],
)
def test_accepts_normal_values_and_exact_policy_boundaries(value: object) -> None:
    result = coerce_safe_decimal(value)

    assert isinstance(result, Decimal)
    assert result.is_finite()


def test_rejects_stored_exponent_outside_policy_even_with_safe_adjusted_value() -> None:
    value = Decimal("1.0000000000000000000000000000e-12")

    assert value.adjusted() == -12
    with pytest.raises(DecimalSafetyError) as exc_info:
        coerce_safe_decimal(value)

    assert exc_info.value.reason == DecimalSafetyReason.UNSAFE_COMPUTATIONAL_RANGE


def test_estimates_extreme_fixed_representation_without_materializing_it() -> None:
    extreme = Decimal("1e-999999999")
    extreme_zero = Decimal("0e-999999999")

    assert safe_decimal_fixed_length(extreme) == 1_000_000_001
    assert safe_decimal_fixed_length(extreme_zero) == 1_000_000_001
    with pytest.raises(DecimalSafetyError):
        safe_decimal_to_fixed_string(extreme)
    with pytest.raises(DecimalSafetyError):
        safe_decimal_to_fixed_string(extreme_zero)


def test_all_accepted_boundary_values_serialize_and_support_decimal_operations() -> (
    None
):
    maximum = Decimal("9.999999999999999999999999999e12")
    minimum = Decimal("1e-12")

    for value in (maximum, minimum, -maximum, -minimum):
        serialized = safe_decimal_to_fixed_string(value)
        assert len(serialized) <= SAFE_DECIMAL_MAX_FIXED_CHARACTERS
        assert Decimal(serialized) == value
        assert value.normalize().is_finite()
        assert value.quantize(Decimal("0.01")).is_finite()

    with localcontext() as context:
        context.prec = SAFE_DECIMAL_MAX_SIGNIFICANT_DIGITS
        total = maximum + maximum
        product = maximum * maximum
        assert total.is_finite()
        assert product.is_finite()
        assert product.quantize(Decimal("0.01")).is_finite()


def test_positive_and_field_range_failures_have_distinct_reasons() -> None:
    with pytest.raises(DecimalSafetyError) as non_positive:
        validate_positive_safe_decimal(Decimal("0"))
    with pytest.raises(DecimalSafetyError) as below_minimum:
        validate_safe_decimal_range(
            Decimal("-50.1"),
            minimum=MIN_AMBIENT_TEMPERATURE_C,
            maximum=MAX_AMBIENT_TEMPERATURE_C,
        )
    with pytest.raises(DecimalSafetyError) as above_maximum:
        validate_safe_decimal_range(
            Decimal("100.1"),
            minimum=MIN_AMBIENT_TEMPERATURE_C,
            maximum=MAX_AMBIENT_TEMPERATURE_C,
        )

    assert non_positive.value.reason == DecimalSafetyReason.NOT_POSITIVE
    assert below_minimum.value.reason == DecimalSafetyReason.BELOW_FIELD_MINIMUM
    assert above_maximum.value.reason == DecimalSafetyReason.ABOVE_FIELD_MAXIMUM


@pytest.mark.parametrize(
    "temperature",
    [MIN_AMBIENT_TEMPERATURE_C, MAX_AMBIENT_TEMPERATURE_C],
)
def test_temperature_policy_accepts_inclusive_boundaries(
    temperature: Decimal,
) -> None:
    assert (
        validate_safe_decimal_range(
            temperature,
            minimum=MIN_AMBIENT_TEMPERATURE_C,
            maximum=MAX_AMBIENT_TEMPERATURE_C,
        )
        == temperature
    )


@pytest.mark.parametrize("quantity", [1, MAX_LOAD_QUANTITY - 1, MAX_LOAD_QUANTITY])
def test_load_quantity_policy_accepts_inclusive_operational_interval(
    quantity: int,
) -> None:
    assert validate_load_quantity(quantity) == quantity


@pytest.mark.parametrize(
    ("quantity", "reason"),
    [
        (True, LoadQuantitySafetyReason.INVALID_TYPE),
        (False, LoadQuantitySafetyReason.INVALID_TYPE),
        (1.0, LoadQuantitySafetyReason.INVALID_TYPE),
        ("1", LoadQuantitySafetyReason.INVALID_TYPE),
        (0, LoadQuantitySafetyReason.NOT_POSITIVE),
        (-1, LoadQuantitySafetyReason.NOT_POSITIVE),
        (MAX_LOAD_QUANTITY + 1, LoadQuantitySafetyReason.ABOVE_MAXIMUM),
        (10**12, LoadQuantitySafetyReason.ABOVE_MAXIMUM),
        (10**28, LoadQuantitySafetyReason.ABOVE_MAXIMUM),
        (int("9" * 1000), LoadQuantitySafetyReason.ABOVE_MAXIMUM),
    ],
)
def test_load_quantity_policy_rejects_unsafe_values(
    quantity: object,
    reason: LoadQuantitySafetyReason,
) -> None:
    with pytest.raises(LoadQuantitySafetyError) as exc_info:
        validate_load_quantity(quantity)

    assert exc_info.value.reason == reason
