"""Tests for the project-specific canonical format version 1."""

from decimal import Decimal, localcontext

import pytest

from eletrocopilot.engineering.provenance import (
    CanonicalizationError,
    canonical_decimal,
    canonical_json_bytes,
    canonical_sha256,
)


@pytest.mark.parametrize(
    "value",
    [Decimal("10"), Decimal("10.0"), Decimal("10.00"), Decimal("1E+1")],
)
def test_equivalent_decimals_have_one_fixed_representation(value: Decimal) -> None:
    assert canonical_decimal(value) == "10"
    assert canonical_json_bytes({"value": value}) == b'{"value":"10"}'


@pytest.mark.parametrize("value", [Decimal("0"), Decimal("-0"), Decimal("-0.00")])
def test_signed_decimal_zero_is_canonical_zero(value: Decimal) -> None:
    assert canonical_decimal(value) == "0"


def test_safe_negative_decimal_remains_supported() -> None:
    assert canonical_decimal(Decimal("-12.50")) == "-12.5"


def test_decimal_canonicalization_does_not_depend_on_context_precision() -> None:
    value = Decimal("123456789.123456789")

    with localcontext() as context:
        context.prec = 3
        result = canonical_decimal(value)

    assert result == "123456789.123456789"


def test_bool_is_not_silently_treated_as_integer() -> None:
    assert canonical_json_bytes(True) == b"true"
    assert canonical_json_bytes(1) == b"1"
    assert canonical_sha256(True) != canonical_sha256(1)


@pytest.mark.parametrize("value", [1.0, float("nan"), float("inf")])
def test_float_is_rejected(value: float) -> None:
    with pytest.raises(CanonicalizationError, match="float"):
        canonical_json_bytes(value)


@pytest.mark.parametrize(
    "value",
    [Decimal("NaN"), Decimal("Infinity"), Decimal("-Infinity"), Decimal("1E+13")],
)
def test_non_finite_or_unsafe_decimal_is_rejected(value: Decimal) -> None:
    with pytest.raises(CanonicalizationError, match="Decimal"):
        canonical_json_bytes(value)


def test_mapping_key_order_does_not_change_canonical_bytes_or_hash() -> None:
    first = {"beta": Decimal("2.0"), "alpha": Decimal("1.00")}
    second = {"alpha": Decimal("1"), "beta": Decimal("2")}

    assert canonical_json_bytes(first) == canonical_json_bytes(second)
    assert canonical_sha256(first) == canonical_sha256(second)


def test_unordered_sets_are_materialized_deterministically() -> None:
    first = {"types": frozenset({"tug", "tue", "iluminacao"})}
    second = {"types": frozenset({"iluminacao", "tug", "tue"})}

    assert canonical_json_bytes(first) == canonical_json_bytes(second)
    assert canonical_json_bytes(first) == (b'{"types":["iluminacao","tue","tug"]}')


def test_sequence_order_is_preserved() -> None:
    assert canonical_sha256(["sala", "cozinha"]) != canonical_sha256(
        ["cozinha", "sala"]
    )


def test_mapping_keys_must_be_plain_strings() -> None:
    with pytest.raises(CanonicalizationError, match="chaves"):
        canonical_json_bytes({1: "value"})


def test_unsupported_value_is_rejected() -> None:
    with pytest.raises(CanonicalizationError, match="tipo nao suportado"):
        canonical_json_bytes(object())


def test_unicode_is_encoded_as_utf8_without_ascii_escaping() -> None:
    assert canonical_json_bytes({"nome": "Cozinha"}) == b'{"nome":"Cozinha"}'
    assert canonical_json_bytes({"nome": "área"}).decode("utf-8") == '{"nome":"área"}'
