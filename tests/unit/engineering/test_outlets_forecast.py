"""Tests for residential TUG forecast."""

from decimal import Decimal
from typing import cast

import pytest

from eletrocopilot.domain.enums import TipoAmbiente
from eletrocopilot.domain.value_objects import AreaM2, PerimetroM, PotenciaVA
from eletrocopilot.engineering.exceptions import EngineeringCalculationError
from eletrocopilot.engineering.memorial import CalculationLedger
from eletrocopilot.engineering.outlets import (
    calcular_potencia_minima_tug,
    calcular_quantidade_minima_tug,
)


def test_quantidade_tug_banheiro_tem_um_ponto_minimo_sem_perimetro() -> None:
    result = calcular_quantidade_minima_tug(
        tipo_ambiente=TipoAmbiente.BANHEIRO,
        area=AreaM2(Decimal("4")),
        perimetro=None,
    )

    assert result.quantidade == 1
    assert len(result.ledger.passos) == 1
    assert result.ledger.passos[0].regras_aplicadas[0].codigo == "NBR5410-9.5.2.2.1"


def test_quantidade_tug_cozinha_usa_fracao_de_perimetro() -> None:
    result = calcular_quantidade_minima_tug(
        tipo_ambiente=TipoAmbiente.COZINHA,
        area=AreaM2(Decimal("8")),
        perimetro=PerimetroM(Decimal("7.1")),
    )

    assert result.quantidade == 3


@pytest.mark.parametrize(
    "tipo_ambiente",
    [
        TipoAmbiente.COPA,
        TipoAmbiente.COPA_COZINHA,
        TipoAmbiente.COZINHA_AREA_SERVICO,
        TipoAmbiente.ANALOGO_COZINHA_SERVICO,
        TipoAmbiente.LAVANDERIA,
    ],
)
def test_quantidade_tug_novos_ambientes_de_cozinha_e_servico(
    tipo_ambiente: TipoAmbiente,
) -> None:
    result = calcular_quantidade_minima_tug(
        tipo_ambiente=tipo_ambiente,
        area=AreaM2(Decimal("8")),
        perimetro=PerimetroM(Decimal("7")),
    )

    assert result.quantidade == 2


def test_quantidade_tug_cozinha_respeita_limite_exato_de_perimetro() -> None:
    exact = calcular_quantidade_minima_tug(
        tipo_ambiente=TipoAmbiente.COZINHA,
        area=AreaM2(Decimal("8")),
        perimetro=PerimetroM(Decimal("7")),
    )
    above = calcular_quantidade_minima_tug(
        tipo_ambiente=TipoAmbiente.COZINHA,
        area=AreaM2(Decimal("8")),
        perimetro=PerimetroM(Decimal("7.01")),
    )

    assert exact.quantidade == 2
    assert above.quantidade == 3


@pytest.mark.parametrize(
    "tipo_ambiente",
    [TipoAmbiente.COZINHA_AREA_SERVICO, TipoAmbiente.ANALOGO_COZINHA_SERVICO],
)
def test_novos_tipos_usam_politica_de_cozinha_e_servico(
    tipo_ambiente: TipoAmbiente,
) -> None:
    quantity = calcular_quantidade_minima_tug(
        tipo_ambiente=tipo_ambiente,
        area=AreaM2(Decimal("8")),
        perimetro=PerimetroM(Decimal("7")),
    )
    power = calcular_potencia_minima_tug(
        tipo_ambiente=tipo_ambiente,
        quantidade_tug=2,
    )

    assert quantity.quantidade == 2
    assert power.potencia == PotenciaVA(Decimal("1200"))


def test_quantidade_tug_sala_usa_perimetro_geral() -> None:
    result = calcular_quantidade_minima_tug(
        tipo_ambiente=TipoAmbiente.SALA,
        area=AreaM2(Decimal("12")),
        perimetro=PerimetroM(Decimal("14")),
    )

    assert result.quantidade == 3


def test_quantidade_tug_geral_respeita_limites_de_area_e_perimetro() -> None:
    small = calcular_quantidade_minima_tug(
        tipo_ambiente=TipoAmbiente.SALA,
        area=AreaM2(Decimal("6")),
        perimetro=None,
    )
    exact = calcular_quantidade_minima_tug(
        tipo_ambiente=TipoAmbiente.SALA,
        area=AreaM2(Decimal("6.01")),
        perimetro=PerimetroM(Decimal("10")),
    )
    above = calcular_quantidade_minima_tug(
        tipo_ambiente=TipoAmbiente.SALA,
        area=AreaM2(Decimal("6.01")),
        perimetro=PerimetroM(Decimal("10.01")),
    )

    assert small.quantidade == 1
    assert exact.quantidade == 2
    assert above.quantidade == 3


def test_quantidade_tug_ambiente_geral_pequeno_tem_um_ponto() -> None:
    result = calcular_quantidade_minima_tug(
        tipo_ambiente=TipoAmbiente.OUTRO,
        area=AreaM2(Decimal("6")),
        perimetro=None,
    )

    assert result.quantidade == 1


def test_quantidade_tug_exige_perimetro_quando_necessario() -> None:
    with pytest.raises(EngineeringCalculationError):
        calcular_quantidade_minima_tug(
            tipo_ambiente=TipoAmbiente.COZINHA,
            area=AreaM2(Decimal("8")),
            perimetro=None,
        )


def test_potencia_tug_cozinha_aplica_primeiros_pontos_maiores() -> None:
    result = calcular_potencia_minima_tug(
        tipo_ambiente=TipoAmbiente.COZINHA,
        quantidade_tug=4,
    )

    assert result.potencia == PotenciaVA(Decimal("1900"))
    assert len(result.ledger.passos) == 1
    assert result.ledger.passos[0].resultado is not None
    assert result.ledger.passos[0].resultado.valor == Decimal("1900")


def test_potencia_tug_ativa_criterio_alternativo_acima_de_seis_pontos() -> None:
    result = calcular_potencia_minima_tug(
        tipo_ambiente=TipoAmbiente.COZINHA,
        quantidade_tug=4,
        covered_environment_points_total=7,
    )

    assert result.potencia == PotenciaVA(Decimal("1400"))
    step_inputs = {item.nome: item for item in result.ledger.passos[0].entradas}
    assert step_inputs["limite de primeiros pontos de maior potencia"].valor == Decimal(
        "2"
    )
    assert step_inputs["criterio alternativo de potencia aplicado"].valor == "sim"


def test_potencia_tug_nao_ativa_criterio_alternativo_com_seis_pontos() -> None:
    result = calcular_potencia_minima_tug(
        tipo_ambiente=TipoAmbiente.COZINHA,
        quantidade_tug=4,
        covered_environment_points_total=6,
    )

    assert result.potencia == PotenciaVA(Decimal("1900"))
    step_inputs = {item.nome: item for item in result.ledger.passos[0].entradas}
    assert step_inputs["limite de primeiros pontos de maior potencia"].valor == Decimal(
        "3"
    )
    assert step_inputs["criterio alternativo de potencia aplicado"].valor == "nao"


@pytest.mark.parametrize("total", [0, -1, 1.5, True])
def test_potencia_tug_rejeita_total_de_pontos_abrangidos_invalido(
    total: object,
) -> None:
    with pytest.raises(EngineeringCalculationError):
        calcular_potencia_minima_tug(
            tipo_ambiente=TipoAmbiente.COZINHA,
            quantidade_tug=4,
            covered_environment_points_total=cast(int, total),
        )


@pytest.mark.parametrize(
    "tipo_ambiente",
    [
        TipoAmbiente.COPA,
        TipoAmbiente.COPA_COZINHA,
        TipoAmbiente.LAVANDERIA,
    ],
)
def test_potencia_tug_novos_ambientes_de_cozinha_e_servico(
    tipo_ambiente: TipoAmbiente,
) -> None:
    result = calcular_potencia_minima_tug(
        tipo_ambiente=tipo_ambiente,
        quantidade_tug=2,
    )

    assert result.potencia == PotenciaVA(Decimal("1200"))


def test_potencia_tug_demais_ambientes_usa_potencia_padrao() -> None:
    result = calcular_potencia_minima_tug(
        tipo_ambiente=TipoAmbiente.SALA,
        quantidade_tug=4,
    )

    assert result.potencia == PotenciaVA(Decimal("400"))


def test_potencia_tug_rejeita_quantidade_zero() -> None:
    with pytest.raises(EngineeringCalculationError):
        calcular_potencia_minima_tug(
            tipo_ambiente=TipoAmbiente.SALA,
            quantidade_tug=0,
        )


def test_tug_preserva_ledger_recebido_entre_quantidade_e_potencia() -> None:
    ledger = CalculationLedger(contexto="Ambiente teste")
    quantity = calcular_quantidade_minima_tug(
        tipo_ambiente=TipoAmbiente.SALA,
        area=AreaM2(Decimal("12")),
        perimetro=PerimetroM(Decimal("14")),
        ledger=ledger,
    )
    power = calcular_potencia_minima_tug(
        tipo_ambiente=TipoAmbiente.SALA,
        quantidade_tug=quantity.quantidade,
        ledger=quantity.ledger,
    )

    assert power.ledger.id == ledger.id
    assert len(power.ledger.passos) == 2


def test_ledger_tug_registra_criterio_e_formula_efetivamente_aplicados() -> None:
    quantity = calcular_quantidade_minima_tug(
        tipo_ambiente=TipoAmbiente.COZINHA,
        area=AreaM2(Decimal("8")),
        perimetro=PerimetroM(Decimal("7.1")),
    )
    quantity_step = quantity.ledger.passos[0]
    quantity_inputs = {item.nome: item for item in quantity_step.entradas}

    assert (
        quantity_inputs["criterio de quantidade"].valor == "perimetro_cozinha_servico"
    )
    assert quantity_step.formula is not None
    assert "ceil" in quantity_step.formula.expressao

    power = calcular_potencia_minima_tug(
        tipo_ambiente=TipoAmbiente.COZINHA,
        quantidade_tug=4,
    )
    power_step = power.ledger.passos[0]
    power_inputs = {item.nome: item for item in power_step.entradas}

    assert power_inputs["pontos de maior potencia"].valor == Decimal("3")
    assert power_inputs["pontos de potencia padrao"].valor == Decimal("1")
    assert power_step.formula is not None
    assert "Q_maior" in power_step.formula.expressao
