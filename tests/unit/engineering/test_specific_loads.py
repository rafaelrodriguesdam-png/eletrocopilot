"""Tests for residential specific-load aggregation."""

from decimal import Decimal
from typing import cast

import pytest

from eletrocopilot.domain.entities import Carga
from eletrocopilot.domain.enums import TipoCarga
from eletrocopilot.domain.value_objects import PotenciaVA, TensaoV
from eletrocopilot.engineering.exceptions import EngineeringCalculationError
from eletrocopilot.engineering.specific_loads import (
    SPECIFIC_LOAD_TYPES,
    calcular_potencia_total_cargas_especificas,
)


def test_calcula_tue_unitaria_sem_tensao() -> None:
    carga = Carga(
        nome="Forno eletrico",
        tipo=TipoCarga.TUE,
        potencia_va=PotenciaVA(Decimal("2500")),
    )

    result = calcular_potencia_total_cargas_especificas([carga])

    assert result.cargas == (carga,)
    assert result.potencia_total == PotenciaVA(Decimal("2500"))
    assert result.ledger.passos[0].entradas[-1].valor == "nao informada"


def test_calcula_multiplas_cargas_especificas() -> None:
    cargas = [
        Carga(
            nome="Ar condicionado",
            tipo=TipoCarga.TUE,
            potencia_va=PotenciaVA(Decimal("1200")),
            quantidade=2,
        ),
        Carga(
            nome="Aquecedor",
            tipo=TipoCarga.EQUIPAMENTO_ESPECIFICO,
            potencia_va=PotenciaVA(Decimal("800")),
        ),
    ]

    result = calcular_potencia_total_cargas_especificas(cargas)

    assert result.potencia_total == PotenciaVA(Decimal("3200"))
    assert len(result.ledger.passos) == 3
    assert result.ledger.passos[-1].resultado is not None
    assert result.ledger.passos[-1].resultado.valor == Decimal("3200")


def test_soma_de_cargas_especificas_independe_da_ordem_com_magnitudes_distintas() -> (
    None
):
    cargas = (
        Carga(
            nome="Carga 1",
            tipo=TipoCarga.TUE,
            potencia_va=PotenciaVA(Decimal("1")),
            quantidade=1,
        ),
        Carga(
            nome="Carga 2",
            tipo=TipoCarga.TUE,
            potencia_va=PotenciaVA(Decimal("1E-12")),
            quantidade=2,
        ),
        Carga(
            nome="Carga 3",
            tipo=TipoCarga.TUE,
            potencia_va=PotenciaVA(Decimal("2E-12")),
            quantidade=42,
        ),
        Carga(
            nome="Carga 4",
            tipo=TipoCarga.TUE,
            potencia_va=PotenciaVA(Decimal("13520819449")),
            quantidade=998146,
        ),
    )

    original = calcular_potencia_total_cargas_especificas(cargas)
    invertido = calcular_potencia_total_cargas_especificas(reversed(cargas))

    assert original.potencia_total == invertido.potencia_total
    assert original.potencia_total.valor == Decimal("13495751849741555.000000000086")


def test_calcula_tue_com_tensao_sem_usar_tensao_na_formula() -> None:
    carga = Carga(
        nome="Chuveiro eletrico",
        tipo=TipoCarga.TUE,
        potencia_va=PotenciaVA(Decimal("5500")),
        tensao_v=TensaoV(Decimal("220")),
    )

    result = calcular_potencia_total_cargas_especificas([carga])
    first_step = result.ledger.passos[0]

    assert result.potencia_total == PotenciaVA(Decimal("5500"))
    assert first_step.formula is not None
    assert first_step.formula.expressao == "P_carga_total = P_unitaria * quantidade"
    assert first_step.entradas[-1].valor == Decimal("220")
    assert first_step.entradas[-1].unidade == "V"


def test_rejeita_lista_vazia() -> None:
    with pytest.raises(EngineeringCalculationError, match="ao menos uma"):
        calcular_potencia_total_cargas_especificas([])


def test_rejeita_item_que_nao_e_carga() -> None:
    with pytest.raises(EngineeringCalculationError, match="apenas instancias"):
        calcular_potencia_total_cargas_especificas([cast(Carga, object())])


def test_rejeita_tipo_de_carga_nao_especifica() -> None:
    carga = Carga(
        nome="TUG bancada",
        tipo=TipoCarga.TUG,
        potencia_va=PotenciaVA(Decimal("600")),
    )

    with pytest.raises(EngineeringCalculationError, match="TUE"):
        calcular_potencia_total_cargas_especificas([carga])


def test_ledger_registra_entradas_formula_regra_resultado_e_justificativa() -> None:
    carga = Carga(
        nome="Maquina dedicada",
        tipo=TipoCarga.EQUIPAMENTO_ESPECIFICO,
        potencia_va=PotenciaVA(Decimal("900")),
        quantidade=2,
    )

    result = calcular_potencia_total_cargas_especificas([carga])

    for step in result.ledger.passos:
        assert step.entradas
        assert step.formula is not None
        assert step.regras_aplicadas
        assert step.resultado is not None
        assert step.justificativa_tecnica

    assert result.ledger.passos[-1].regras_aplicadas[0].codigo == (
        "ECOP-SPECIFIC-LOAD-TOTAL"
    )


def test_taxonomia_de_cargas_especificas_suportadas() -> None:
    assert {
        TipoCarga.TUE,
        TipoCarga.EQUIPAMENTO_ESPECIFICO,
    } == SPECIFIC_LOAD_TYPES
