"""Tests for Circuito and QuadroDistribuicao entities."""

from decimal import Decimal

import pytest

from eletrocopilot.domain.entities.carga import Carga
from eletrocopilot.domain.entities.circuito import Circuito
from eletrocopilot.domain.entities.quadro_distribuicao import QuadroDistribuicao
from eletrocopilot.domain.enums import TipoCarga
from eletrocopilot.domain.exceptions import DomainValidationError
from eletrocopilot.domain.value_objects import PotenciaVA


def _carga() -> Carga:
    return Carga(
        nome="Chuveiro",
        tipo=TipoCarga.TUE,
        potencia_va=PotenciaVA(Decimal("5500")),
    )


def test_cria_circuito_valido() -> None:
    carga = _carga()
    circuito = Circuito(nome="Circuito chuveiro", cargas=[carga])

    assert circuito.nome == "Circuito chuveiro"
    assert circuito.cargas == [carga]


def test_circuito_rejeita_carga_duplicada() -> None:
    carga = _carga()

    with pytest.raises(DomainValidationError):
        Circuito(nome="Circuito", cargas=[carga, carga])


def test_cria_quadro_valido_com_circuito() -> None:
    circuito = Circuito(nome="Circuito 1")
    quadro = QuadroDistribuicao(
        nome="QD principal",
        localizacao="Corredor",
        circuitos=[circuito],
    )

    assert quadro.nome == "QD principal"
    assert quadro.localizacao == "Corredor"
    assert quadro.circuitos == [circuito]


def test_quadro_rejeita_circuito_duplicado() -> None:
    circuito = Circuito(nome="Circuito 1")

    with pytest.raises(DomainValidationError):
        QuadroDistribuicao(nome="QD", circuitos=[circuito, circuito])


def test_adiciona_circuito_ao_quadro() -> None:
    quadro = QuadroDistribuicao(nome="QD")
    circuito = Circuito(nome="Circuito 1")

    quadro.adicionar_circuito(circuito)

    assert quadro.circuitos == [circuito]
