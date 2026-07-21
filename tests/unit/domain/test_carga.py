"""Tests for Carga entity."""

from decimal import Decimal
from typing import cast

import pytest

from eletrocopilot.domain.entities.carga import Carga
from eletrocopilot.domain.enums import TipoCarga
from eletrocopilot.domain.exceptions import DomainValidationError
from eletrocopilot.domain.numeric_safety import MAX_LOAD_QUANTITY
from eletrocopilot.domain.value_objects import PotenciaVA, TensaoV


def test_cria_carga_valida() -> None:
    carga = Carga(
        nome="  Iluminacao sala  ",
        tipo=TipoCarga.ILUMINACAO,
        potencia_va=PotenciaVA(Decimal("100")),
        quantidade=2,
        tensao_v=TensaoV(Decimal("127")),
    )

    assert carga.nome == "Iluminacao sala"
    assert carga.tipo == TipoCarga.ILUMINACAO
    assert carga.potencia_va == PotenciaVA(Decimal("100"))
    assert carga.quantidade == 2
    assert carga.tensao_v == TensaoV(Decimal("127"))


def test_potencia_va_representa_potencia_aparente_unitaria() -> None:
    carga = Carga(
        nome="Ar condicionado",
        tipo=TipoCarga.TUE,
        potencia_va=PotenciaVA(Decimal("1200")),
        quantidade=3,
    )

    assert carga.potencia_va == PotenciaVA(Decimal("1200"))
    assert carga.quantidade == 3
    assert carga.potencia_total_va() == PotenciaVA(Decimal("3600"))


def test_taxonomia_inclui_equipamento_especifico() -> None:
    assert TipoCarga.EQUIPAMENTO_ESPECIFICO.value == "equipamento_especifico"


def test_rejeita_nome_vazio() -> None:
    with pytest.raises(DomainValidationError):
        Carga(nome=" ", tipo=TipoCarga.TUG, potencia_va=PotenciaVA(Decimal("100")))


def test_rejeita_potencia_nao_positiva() -> None:
    with pytest.raises(DomainValidationError):
        Carga(nome="Tomada", tipo=TipoCarga.TUG, potencia_va=PotenciaVA(Decimal("0")))


def test_rejeita_potencia_decimal_crua_no_dominio() -> None:
    with pytest.raises(DomainValidationError):
        Carga(
            nome="Tomada",
            tipo=TipoCarga.TUG,
            potencia_va=Decimal("100"),  # type: ignore[arg-type]
        )


def test_rejeita_quantidade_nao_positiva() -> None:
    with pytest.raises(DomainValidationError):
        Carga(
            nome="Tomada",
            tipo=TipoCarga.TUG,
            potencia_va=PotenciaVA(Decimal("100")),
            quantidade=0,
        )


def test_rejeita_tipo_invalido() -> None:
    with pytest.raises(DomainValidationError):
        Carga(
            nome="Carga",
            tipo=cast(TipoCarga, "invalido"),
            potencia_va=PotenciaVA(Decimal("100")),
        )


def test_aceita_limite_operacional_de_quantidade() -> None:
    carga = Carga(
        nome="Carga",
        tipo=TipoCarga.TUE,
        potencia_va=PotenciaVA(Decimal("100")),
        quantidade=MAX_LOAD_QUANTITY,
    )

    assert carga.quantidade == MAX_LOAD_QUANTITY
    assert carga.potencia_total_va() == PotenciaVA(Decimal("100000000"))


@pytest.mark.parametrize(
    "quantity",
    [
        MAX_LOAD_QUANTITY + 1,
        10**12,
        10**28,
        int("9" * 1000),
        True,
        False,
        1.0,
        "1",
        -1,
    ],
)
def test_rejeita_quantidade_fora_da_politica_operacional(quantity: object) -> None:
    with pytest.raises(DomainValidationError):
        Carga(
            nome="Carga",
            tipo=TipoCarga.TUE,
            potencia_va=PotenciaVA(Decimal("100")),
            quantidade=quantity,  # type: ignore[arg-type]
        )
