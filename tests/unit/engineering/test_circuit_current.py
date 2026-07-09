"""Tests for residential circuit apparent-current calculations."""

from dataclasses import replace
from decimal import Decimal
from typing import cast

import pytest

from eletrocopilot.domain.entities import Ambiente, Carga, Projeto
from eletrocopilot.domain.enums import TipoAmbiente, TipoCarga, TipoCircuito
from eletrocopilot.domain.value_objects import (
    AreaM2,
    CorrenteA,
    PerimetroM,
    PotenciaVA,
    TensaoV,
)
from eletrocopilot.engineering.circuits import (
    CircuitDivisionResult,
    SuggestedCircuit,
    dividir_circuitos_residenciais,
)
from eletrocopilot.engineering.currents import (
    calcular_corrente_circuito,
    calcular_correntes_divisao_circuitos,
)
from eletrocopilot.engineering.exceptions import EngineeringCalculationError


def _sala() -> Ambiente:
    return Ambiente(
        nome="Sala",
        tipo=TipoAmbiente.SALA,
        area_m2=AreaM2(Decimal("12")),
        perimetro_m=PerimetroM(Decimal("14")),
    )


def _cozinha(*, cargas: list[Carga] | None = None) -> Ambiente:
    return Ambiente(
        nome="Cozinha",
        tipo=TipoAmbiente.COZINHA,
        area_m2=AreaM2(Decimal("8")),
        perimetro_m=PerimetroM(Decimal("7")),
        cargas=cargas or [],
    )


def _circuit_by_type(
    circuitos: tuple[SuggestedCircuit, ...],
    tipo: TipoCircuito,
) -> SuggestedCircuit:
    return next(circuito for circuito in circuitos if circuito.tipo == tipo)


def _current_by_type(
    divisao: CircuitDivisionResult,
    tipo: TipoCircuito,
) -> Decimal:
    result = calcular_correntes_divisao_circuitos(divisao)
    current = next(item for item in result.circuitos if item.tipo == tipo)
    return current.corrente.valor


def test_calcula_corrente_circuito_iluminacao_com_tensao_padrao() -> None:
    projeto = Projeto(
        nome="Casa",
        ambientes=[_sala()],
        tensao_padrao_v=TensaoV(Decimal("127")),
    )
    divisao = dividir_circuitos_residenciais(projeto)

    corrente = _current_by_type(divisao, TipoCircuito.ILUMINACAO)

    assert corrente == Decimal("160") / Decimal("127")


def test_calcula_corrente_circuito_tug_com_tensao_padrao() -> None:
    projeto = Projeto(
        nome="Casa",
        ambientes=[_sala()],
        tensao_padrao_v=TensaoV(Decimal("127")),
    )
    divisao = dividir_circuitos_residenciais(projeto)

    corrente = _current_by_type(divisao, TipoCircuito.TOMADAS_USO_GERAL)

    assert corrente == Decimal("300") / Decimal("127")


def test_calcula_corrente_circuito_tue_com_tensao_da_carga() -> None:
    carga = Carga(
        nome="Chuveiro",
        tipo=TipoCarga.TUE,
        potencia_va=PotenciaVA(Decimal("5500")),
        tensao_v=TensaoV(Decimal("220")),
    )
    projeto = Projeto(nome="Casa", ambientes=[_cozinha(cargas=[carga])])
    divisao = dividir_circuitos_residenciais(projeto)
    circuito = next(
        item for item in divisao.circuitos if item.tipo == TipoCircuito.USO_ESPECIFICO
    )

    result = calcular_corrente_circuito(circuito)

    assert result.identificacao == "CIR-ESP-01"
    assert result.corrente == CorrenteA(Decimal("25"))
    assert result.origem_tensao == "cargas_associadas"


def test_calcula_corrente_com_tensao_direta_do_circuito() -> None:
    projeto = Projeto(nome="Casa", ambientes=[_sala()])
    divisao = dividir_circuitos_residenciais(projeto)
    circuito = replace(
        _circuit_by_type(divisao.circuitos, TipoCircuito.ILUMINACAO),
        tensao_v=TensaoV(Decimal("220")),
    )

    result = calcular_corrente_circuito(circuito)

    assert result.corrente.valor == Decimal("160") / Decimal("220")
    assert result.origem_tensao == "circuito"


def test_rejeita_circuito_sem_tensao_suficiente() -> None:
    projeto = Projeto(nome="Casa", ambientes=[_sala()])
    divisao = dividir_circuitos_residenciais(projeto)
    circuito = _circuit_by_type(divisao.circuitos, TipoCircuito.ILUMINACAO)

    with pytest.raises(EngineeringCalculationError, match="tensao insuficiente"):
        calcular_corrente_circuito(circuito)


def test_rejeita_tensoes_divergentes_de_cargas_associadas() -> None:
    carga_127 = Carga(
        nome="Tomada 127",
        tipo=TipoCarga.TUG,
        potencia_va=PotenciaVA(Decimal("100")),
        tensao_v=TensaoV(Decimal("127")),
    )
    carga_220 = Carga(
        nome="Tomada 220",
        tipo=TipoCarga.TUG,
        potencia_va=PotenciaVA(Decimal("100")),
        tensao_v=TensaoV(Decimal("220")),
    )
    projeto = Projeto(nome="Casa", ambientes=[_sala()])
    sala = projeto.ambientes[0]
    sala.adicionar_carga(carga_127)
    sala.adicionar_carga(carga_220)
    divisao = dividir_circuitos_residenciais(projeto)
    circuito = _circuit_by_type(divisao.circuitos, TipoCircuito.TOMADAS_USO_GERAL)

    with pytest.raises(EngineeringCalculationError, match="divergentes"):
        calcular_corrente_circuito(circuito)


def test_ledger_registra_formula_substituicao_resultado_e_referencia() -> None:
    projeto = Projeto(
        nome="Casa",
        ambientes=[_sala()],
        tensao_padrao_v=TensaoV(Decimal("127")),
    )
    divisao = dividir_circuitos_residenciais(projeto)
    circuito = _circuit_by_type(divisao.circuitos, TipoCircuito.ILUMINACAO)

    result = calcular_corrente_circuito(
        circuito,
        tensao_padrao_projeto=TensaoV(Decimal("127")),
    )
    step = result.ledger.passos[0]

    assert step.formula is not None
    assert step.formula.expressao == "I = S / U"
    assert any(input_.nome == "substituicao" for input_ in step.entradas)
    assert step.resultado is not None
    assert step.resultado.valor == Decimal("160") / Decimal("127")
    assert step.regras_aplicadas[0].codigo == "ECOP-CIRCUIT-APPARENT-CURRENT"
    assert "nao seleciona" in step.justificativa_tecnica


def test_calculo_da_divisao_agrega_ledgers_dos_circuitos() -> None:
    projeto = Projeto(
        nome="Casa",
        ambientes=[_sala()],
        tensao_padrao_v=TensaoV(Decimal("127")),
    )
    divisao = dividir_circuitos_residenciais(projeto)

    result = calcular_correntes_divisao_circuitos(divisao)

    assert len(result.circuitos) == len(divisao.circuitos)
    assert len(result.ledger.passos) == len(divisao.circuitos)


def test_rejeita_entrada_invalida() -> None:
    with pytest.raises(EngineeringCalculationError, match="SuggestedCircuit"):
        calcular_corrente_circuito(cast(SuggestedCircuit, object()))

    with pytest.raises(EngineeringCalculationError, match="CircuitDivisionResult"):
        calcular_correntes_divisao_circuitos(cast(CircuitDivisionResult, object()))
