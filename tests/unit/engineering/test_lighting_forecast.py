"""Tests for residential lighting load forecast."""

from decimal import Decimal

from eletrocopilot.domain.value_objects import AreaM2, PotenciaVA
from eletrocopilot.engineering.lighting import calcular_potencia_minima_iluminacao
from eletrocopilot.engineering.memorial import CalculationLedger


def test_iluminacao_area_ate_seis_metros_recebe_potencia_base() -> None:
    result = calcular_potencia_minima_iluminacao(AreaM2(Decimal("6")))

    assert result.potencia == PotenciaVA(Decimal("100"))
    assert len(result.ledger.passos) == 1
    assert result.ledger.passos[0].resultado is not None
    assert result.ledger.passos[0].resultado.valor == Decimal("100")


def test_iluminacao_nao_conta_bloco_adicional_incompleto() -> None:
    result = calcular_potencia_minima_iluminacao(AreaM2(Decimal("9.99")))

    assert result.potencia == PotenciaVA(Decimal("100"))


def test_iluminacao_conta_bloco_no_limite_exato() -> None:
    result = calcular_potencia_minima_iluminacao(AreaM2(Decimal("10")))

    assert result.potencia == PotenciaVA(Decimal("160"))


def test_iluminacao_conta_blocos_adicionais_inteiros() -> None:
    result = calcular_potencia_minima_iluminacao(AreaM2(Decimal("14")))

    assert result.potencia == PotenciaVA(Decimal("220"))


def test_iluminacao_preserva_ledger_recebido() -> None:
    ledger = CalculationLedger(contexto="Ambiente teste")

    result = calcular_potencia_minima_iluminacao(
        AreaM2(Decimal("10")),
        ledger=ledger,
    )

    assert result.ledger.id == ledger.id
    assert len(result.ledger.passos) == 1
    assert result.ledger.passos[0].regras_aplicadas[0].codigo == "NBR5410-9.5.2.1.2"


def test_ledger_iluminacao_registra_todos_os_parametros_da_formula() -> None:
    result = calcular_potencia_minima_iluminacao(AreaM2(Decimal("10")))
    step = result.ledger.passos[0]
    inputs = {item.nome: item for item in step.entradas}

    assert inputs["potencia adicional por bloco"].valor == Decimal("60")
    assert inputs["quantidade de blocos adicionais inteiros"].valor == Decimal("1")
    assert step.formula is not None
    assert "floor" in step.formula.expressao
    assert step.resultado is not None
    assert step.regras_aplicadas
    assert step.justificativa_tecnica
