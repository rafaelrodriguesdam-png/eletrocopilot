"""Tests for Ambiente entity."""

from decimal import Decimal

import pytest

from eletrocopilot.domain.entities.ambiente import Ambiente
from eletrocopilot.domain.entities.carga import Carga
from eletrocopilot.domain.enums import TipoAmbiente, TipoCarga
from eletrocopilot.domain.exceptions import DomainValidationError
from eletrocopilot.domain.value_objects import AreaM2, PerimetroM, PotenciaVA


def _carga() -> Carga:
    return Carga(
        nome="Tomada sala",
        tipo=TipoCarga.TUG,
        potencia_va=PotenciaVA(Decimal("100")),
    )


def test_cria_ambiente_valido_com_carga() -> None:
    carga = _carga()
    ambiente = Ambiente(
        nome="  Sala  ",
        tipo=TipoAmbiente.SALA,
        area_m2=AreaM2(Decimal("12.5")),
        perimetro_m=PerimetroM(Decimal("14.2")),
        cargas=[carga],
    )

    assert ambiente.nome == "Sala"
    assert ambiente.tipo == TipoAmbiente.SALA
    assert ambiente.area_m2 == AreaM2(Decimal("12.5"))
    assert ambiente.perimetro_m == PerimetroM(Decimal("14.2"))
    assert ambiente.cargas == [carga]


def test_adiciona_carga_ao_ambiente() -> None:
    ambiente = Ambiente(nome="Quarto", area_m2=AreaM2(Decimal("9")))
    carga = _carga()

    ambiente.adicionar_carga(carga)

    assert ambiente.cargas == [carga]


def test_rejeita_area_nao_positiva() -> None:
    with pytest.raises(DomainValidationError):
        Ambiente(nome="Sala", area_m2=AreaM2(Decimal("-1")))


def test_rejeita_area_decimal_crua_no_dominio() -> None:
    with pytest.raises(DomainValidationError):
        Ambiente(nome="Sala", area_m2=Decimal("10"))  # type: ignore[arg-type]


def test_rejeita_carga_duplicada() -> None:
    carga = _carga()

    with pytest.raises(DomainValidationError):
        Ambiente(nome="Sala", area_m2=AreaM2(Decimal("10")), cargas=[carga, carga])


def test_rejeita_adicionar_mesma_carga_duas_vezes() -> None:
    ambiente = Ambiente(nome="Sala", area_m2=AreaM2(Decimal("10")))
    carga = _carga()

    ambiente.adicionar_carga(carga)

    with pytest.raises(DomainValidationError):
        ambiente.adicionar_carga(carga)
