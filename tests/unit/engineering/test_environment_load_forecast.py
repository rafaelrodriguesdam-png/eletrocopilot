"""Tests for residential environment load forecast orchestration."""

from decimal import Decimal

import pytest

from eletrocopilot.domain.entities import Ambiente, Carga, Projeto
from eletrocopilot.domain.enums import TipoAmbiente, TipoCarga
from eletrocopilot.domain.value_objects import AreaM2, PerimetroM, PotenciaVA
from eletrocopilot.engineering.exceptions import EngineeringCalculationError
from eletrocopilot.engineering.load_forecast import (
    calcular_previsao_carga_ambiente,
    calcular_previsao_carga_projeto,
)


def test_previsao_carga_ambiente_sala() -> None:
    ambiente = Ambiente(
        nome="Sala",
        tipo=TipoAmbiente.SALA,
        area_m2=AreaM2(Decimal("12")),
        perimetro_m=PerimetroM(Decimal("14")),
    )

    result = calcular_previsao_carga_ambiente(ambiente)

    assert result.ambiente == ambiente
    assert result.potencia_iluminacao == PotenciaVA(Decimal("160"))
    assert result.quantidade_tug == 3
    assert result.potencia_tug == PotenciaVA(Decimal("300"))
    assert result.potencia_cargas_especificas is None
    assert result.potencia_total == PotenciaVA(Decimal("460"))
    assert len(result.ledger.passos) == 4


def test_previsao_carga_ambiente_cozinha() -> None:
    ambiente = Ambiente(
        nome="Cozinha",
        tipo=TipoAmbiente.COZINHA,
        area_m2=AreaM2(Decimal("8")),
        perimetro_m=PerimetroM(Decimal("7")),
    )

    result = calcular_previsao_carga_ambiente(ambiente)

    assert result.potencia_iluminacao == PotenciaVA(Decimal("100"))
    assert result.quantidade_tug == 2
    assert result.potencia_tug == PotenciaVA(Decimal("1200"))
    assert result.potencia_cargas_especificas is None
    assert result.potencia_total == PotenciaVA(Decimal("1300"))
    assert result.ledger.passos[-1].resultado is not None
    assert result.ledger.passos[-1].resultado.valor == Decimal("1300")


def test_previsao_carga_ambiente_inclui_tue_declarada() -> None:
    ambiente = Ambiente(
        nome="Sala climatizada",
        tipo=TipoAmbiente.SALA,
        area_m2=AreaM2(Decimal("12")),
        perimetro_m=PerimetroM(Decimal("14")),
        cargas=[
            Carga(
                nome="Ar condicionado",
                tipo=TipoCarga.TUE,
                potencia_va=PotenciaVA(Decimal("1200")),
                quantidade=2,
            )
        ],
    )

    result = calcular_previsao_carga_ambiente(ambiente)

    assert result.potencia_iluminacao == PotenciaVA(Decimal("160"))
    assert result.potencia_tug == PotenciaVA(Decimal("300"))
    assert result.potencia_cargas_especificas == PotenciaVA(Decimal("2400"))
    assert result.potencia_total == PotenciaVA(Decimal("2860"))
    assert len(result.ledger.passos) == 6
    assert result.ledger.passos[-1].formula is not None
    assert result.ledger.passos[-1].formula.expressao == (
        "P_total = P_iluminacao + P_tug + P_especificas"
    )


def test_previsao_tem_ledger_completo_e_distingue_regra_interna() -> None:
    ambiente = Ambiente(
        nome="Sala",
        tipo=TipoAmbiente.SALA,
        area_m2=AreaM2(Decimal("12")),
        perimetro_m=PerimetroM(Decimal("14")),
    )

    result = calcular_previsao_carga_ambiente(ambiente)

    for step in result.ledger.passos:
        assert step.entradas
        assert step.formula is not None
        assert step.regras_aplicadas
        assert step.resultado is not None
        assert step.justificativa_tecnica

    aggregation_rule = result.ledger.passos[-1].regras_aplicadas[0]
    assert aggregation_rule.codigo == "ECOP-LOAD-FORECAST-AGGREGATION"
    assert aggregation_rule.fonte == "EletroCopilot"


def test_previsao_carga_projeto_soma_ambientes_sem_circuitos() -> None:
    sala = Ambiente(
        nome="Sala",
        tipo=TipoAmbiente.SALA,
        area_m2=AreaM2(Decimal("12")),
        perimetro_m=PerimetroM(Decimal("14")),
    )
    cozinha = Ambiente(
        nome="Cozinha",
        tipo=TipoAmbiente.COZINHA,
        area_m2=AreaM2(Decimal("8")),
        perimetro_m=PerimetroM(Decimal("7")),
    )
    projeto = Projeto(nome="Casa", ambientes=[sala, cozinha])

    result = calcular_previsao_carga_projeto(projeto)

    assert result.projeto == projeto
    assert len(result.ambientes) == 2
    assert result.potencia_total == PotenciaVA(Decimal("1760"))
    assert result.ledger.passos[-1].regras_aplicadas[0].codigo == (
        "ECOP-PROJECT-LOAD-FORECAST-AGGREGATION"
    )


def test_previsao_carga_projeto_rejeita_projeto_sem_ambientes() -> None:
    projeto = Projeto(nome="Casa vazia")

    with pytest.raises(EngineeringCalculationError, match="ao menos um ambiente"):
        calcular_previsao_carga_projeto(projeto)
