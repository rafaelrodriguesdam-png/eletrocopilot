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


def test_criterio_alternativo_aplica_com_mais_de_seis_pontos() -> None:
    cozinhas = [
        Ambiente(
            nome=f"Cozinha {index}",
            tipo=TipoAmbiente.COZINHA,
            area_m2=AreaM2(Decimal("12")),
            perimetro_m=PerimetroM(Decimal("7.01")),
        )
        for index in range(3)
    ]
    banheiro = Ambiente(
        nome="Banheiro",
        tipo=TipoAmbiente.BANHEIRO,
        area_m2=AreaM2(Decimal("4")),
    )
    projeto = Projeto(nome="Casa", ambientes=[*cozinhas, banheiro])

    result = calcular_previsao_carga_projeto(projeto)

    assert [ambiente.quantidade_tug for ambiente in result.ambientes] == [3, 3, 3, 1]
    assert [ambiente.potencia_tug for ambiente in result.ambientes] == [
        PotenciaVA(Decimal("1300")),
        PotenciaVA(Decimal("1300")),
        PotenciaVA(Decimal("1300")),
        PotenciaVA(Decimal("600")),
    ]
    power_inputs = {
        item.nome: item for item in result.ambientes[0].ledger.passos[2].entradas
    }
    assert power_inputs["total de pontos nos ambientes abrangidos"].valor == Decimal(
        "10"
    )
    assert power_inputs["criterio alternativo de potencia aplicado"].valor == "sim"


def test_criterio_alternativo_de_potencia_nao_aplica_com_seis_tug() -> None:
    ambientes = [
        Ambiente(
            nome=f"Cozinha {index}",
            tipo=TipoAmbiente.COZINHA,
            area_m2=AreaM2(Decimal("8")),
            perimetro_m=PerimetroM(Decimal("7")),
        )
        for index in range(2)
    ]
    ambientes.extend(
        Ambiente(
            nome=f"Banheiro {index}",
            tipo=TipoAmbiente.BANHEIRO,
            area_m2=AreaM2(Decimal("4")),
        )
        for index in range(2)
    )

    result = calcular_previsao_carga_projeto(Projeto(nome="Casa", ambientes=ambientes))

    assert sum(ambiente.quantidade_tug for ambiente in result.ambientes) == 6
    assert [ambiente.potencia_tug for ambiente in result.ambientes] == [
        PotenciaVA(Decimal("1200")),
        PotenciaVA(Decimal("1200")),
        PotenciaVA(Decimal("600")),
        PotenciaVA(Decimal("600")),
    ]


@pytest.mark.parametrize(
    ("bathroom_count", "expected_kitchen_power", "alternative_applied"),
    [(3, "1800", "nao"), (4, "1300", "sim")],
)
def test_banheiros_decidem_limiar_e_sala_nao_entra_no_total_abrangido(
    bathroom_count: int,
    expected_kitchen_power: str,
    alternative_applied: str,
) -> None:
    cozinha = Ambiente(
        nome="Cozinha",
        tipo=TipoAmbiente.COZINHA,
        area_m2=AreaM2(Decimal("8")),
        perimetro_m=PerimetroM(Decimal("7.01")),
    )
    banheiros = [
        Ambiente(
            nome=f"Banheiro {index}",
            tipo=TipoAmbiente.BANHEIRO,
            area_m2=AreaM2(Decimal("4")),
        )
        for index in range(bathroom_count)
    ]
    sala = Ambiente(
        nome="Sala",
        tipo=TipoAmbiente.SALA,
        area_m2=AreaM2(Decimal("12")),
        perimetro_m=PerimetroM(Decimal("14")),
    )

    result = calcular_previsao_carga_projeto(
        Projeto(nome="Casa ficticia", ambientes=[cozinha, *banheiros, sala])
    )

    assert result.ambientes[0].quantidade_tug == 3
    assert result.ambientes[0].potencia_tug == PotenciaVA(
        Decimal(expected_kitchen_power)
    )
    for forecast in result.ambientes[1:-1]:
        assert forecast.quantidade_tug == 1
        assert forecast.potencia_tug == PotenciaVA(Decimal("600"))
    assert result.ambientes[-1].quantidade_tug == 3
    assert result.ambientes[-1].potencia_tug == PotenciaVA(Decimal("300"))
    for forecast in result.ambientes[:-1]:
        inputs = {item.nome: item.valor for item in forecast.ledger.passos[2].entradas}
        assert inputs["total de pontos nos ambientes abrangidos"] == Decimal(
            3 + bathroom_count
        )
        assert (
            inputs["criterio alternativo de potencia aplicado"] == alternative_applied
        )
        assert inputs["limite de primeiros pontos de maior potencia"] == Decimal(
            3 if bathroom_count == 3 else 2
        )


def test_previsao_carga_projeto_rejeita_projeto_sem_ambientes() -> None:
    projeto = Projeto(nome="Casa vazia")

    with pytest.raises(EngineeringCalculationError, match="ao menos um ambiente"):
        calcular_previsao_carga_projeto(projeto)
