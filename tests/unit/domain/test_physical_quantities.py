"""Tests for physical quantity value objects."""

from dataclasses import FrozenInstanceError
from decimal import Decimal
from typing import cast

import pytest

from eletrocopilot.domain.exceptions import DomainValidationError
from eletrocopilot.domain.value_objects import (
    AreaM2,
    BitolaCondutorMM2,
    ComprimentoM,
    CorrenteA,
    PerimetroM,
    PotenciaVA,
    PotenciaW,
    QuedaTensaoPercentual,
    TensaoV,
)


@pytest.mark.parametrize(
    ("quantity_type", "unit"),
    [
        (AreaM2, "m2"),
        (PerimetroM, "m"),
        (ComprimentoM, "m"),
        (PotenciaVA, "VA"),
        (PotenciaW, "W"),
        (TensaoV, "V"),
        (CorrenteA, "A"),
        (BitolaCondutorMM2, "mm2"),
        (QuedaTensaoPercentual, "%"),
    ],
)
def test_cria_grandeza_valida(quantity_type: type[AreaM2], unit: str) -> None:
    quantity = quantity_type(Decimal("10.5"))

    assert quantity.valor == Decimal("10.5")
    assert quantity.unidade == unit
    assert quantity.as_decimal() == Decimal("10.5")
    assert str(quantity) == f"10.5 {unit}"


@pytest.mark.parametrize(
    "quantity_type",
    [
        AreaM2,
        PerimetroM,
        ComprimentoM,
        PotenciaVA,
        PotenciaW,
        TensaoV,
        BitolaCondutorMM2,
    ],
)
def test_grandezas_positivas_rejeitam_zero(quantity_type: type[AreaM2]) -> None:
    with pytest.raises(DomainValidationError):
        quantity_type(Decimal("0"))


@pytest.mark.parametrize(
    "quantity_type",
    [
        AreaM2,
        PerimetroM,
        ComprimentoM,
        PotenciaVA,
        PotenciaW,
        TensaoV,
        CorrenteA,
        BitolaCondutorMM2,
        QuedaTensaoPercentual,
    ],
)
def test_grandezas_rejeitam_valor_negativo(quantity_type: type[AreaM2]) -> None:
    with pytest.raises(DomainValidationError):
        quantity_type(Decimal("-0.1"))


@pytest.mark.parametrize("value", [Decimal("NaN"), Decimal("Infinity")])
def test_rejeita_decimal_nao_finito(value: Decimal) -> None:
    with pytest.raises(DomainValidationError):
        TensaoV(value)


def test_corrente_aceita_zero() -> None:
    corrente = CorrenteA(Decimal("0"))

    assert corrente.valor == Decimal("0")


def test_queda_tensao_percentual_aceita_zero_e_cem() -> None:
    assert QuedaTensaoPercentual(Decimal("0")).valor == Decimal("0")
    assert QuedaTensaoPercentual(Decimal("100")).valor == Decimal("100")


def test_queda_tensao_percentual_rejeita_acima_de_cem() -> None:
    with pytest.raises(DomainValidationError):
        QuedaTensaoPercentual(Decimal("100.01"))


def test_value_object_eh_imutavel() -> None:
    area = AreaM2(Decimal("12"))

    with pytest.raises(FrozenInstanceError):
        area.valor = Decimal("20")  # type: ignore[misc]


def test_value_objects_com_mesmo_valor_e_tipo_sao_iguais() -> None:
    perimetro: object = PerimetroM(Decimal("12"))

    assert AreaM2(Decimal("12")) == AreaM2(Decimal("12"))
    assert AreaM2(Decimal("12")) != perimetro


def test_rejeita_booleano_como_numero() -> None:
    with pytest.raises(DomainValidationError):
        AreaM2(True)  # type: ignore[arg-type]


def test_rejeita_texto_nao_numerico() -> None:
    with pytest.raises(DomainValidationError):
        AreaM2(cast(Decimal, "valor-invalido"))
