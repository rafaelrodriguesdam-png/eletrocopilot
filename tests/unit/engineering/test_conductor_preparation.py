"""Tests for conductor sizing preparation."""

from decimal import Decimal
from typing import cast

import pytest

from eletrocopilot.domain.entities import Ambiente, CriteriosInstalacaoCondutor, Projeto
from eletrocopilot.domain.enums import (
    MaterialCondutor,
    MetodoInstalacao,
    NumeroCondutoresCarregados,
    TipoAmbiente,
    TipoInstalacao,
    TipoIsolacao,
)
from eletrocopilot.domain.value_objects import AreaM2, PerimetroM, TensaoV
from eletrocopilot.engineering.circuits import dividir_circuitos_residenciais
from eletrocopilot.engineering.conductors import preparar_dimensionamento_condutor
from eletrocopilot.engineering.currents import (
    CircuitCurrentResult,
    calcular_correntes_divisao_circuitos,
)
from eletrocopilot.engineering.exceptions import EngineeringCalculationError


def _criterios() -> CriteriosInstalacaoCondutor:
    return CriteriosInstalacaoCondutor(
        material=MaterialCondutor.COBRE,
        tipo_isolacao=TipoIsolacao.PVC,
        metodo_instalacao=MetodoInstalacao.ELETRODUTO_EMBUTIDO,
        numero_condutores_carregados=NumeroCondutoresCarregados.DOIS,
        tipo_instalacao=TipoInstalacao.INTERNA,
        temperatura_ambiente_c=Decimal("30"),
        agrupamento_circuitos=1,
        criterios_normativos_aplicaveis=(
            "capacidade de conducao",
            "secao minima",
        ),
    )


def _corrente_circuito() -> CircuitCurrentResult:
    ambiente = Ambiente(
        nome="Sala",
        tipo=TipoAmbiente.SALA,
        area_m2=AreaM2(Decimal("12")),
        perimetro_m=PerimetroM(Decimal("14")),
    )
    projeto = Projeto(
        nome="Casa",
        ambientes=[ambiente],
        tensao_padrao_v=TensaoV(Decimal("127")),
    )
    divisao = dividir_circuitos_residenciais(projeto)
    correntes = calcular_correntes_divisao_circuitos(divisao)
    return correntes.circuitos[0]


def test_associa_criterios_a_corrente_do_circuito() -> None:
    corrente = _corrente_circuito()
    criterios = _criterios()

    result = preparar_dimensionamento_condutor(corrente, criterios)

    assert result.corrente_circuito == corrente
    assert result.criterios == criterios
    assert result.secao_condutor_selecionada_mm2 is None


def test_preparacao_nao_seleciona_cabo() -> None:
    result = preparar_dimensionamento_condutor(_corrente_circuito(), _criterios())

    assert result.secao_condutor_selecionada_mm2 is None
    assert result.ledger.passos[0].resultado is not None
    assert result.ledger.passos[0].resultado.valor == "nao calculada nesta fase"


def test_ledger_registra_criterios_e_corrente() -> None:
    result = preparar_dimensionamento_condutor(_corrente_circuito(), _criterios())
    step = result.ledger.passos[0]

    assert step.entradas
    assert step.formula is not None
    assert step.formula.expressao == "sem selecao de secao nesta fase"
    assert step.regras_aplicadas
    assert step.regras_aplicadas[0].codigo == "ECOP-CONDUCTOR-SIZING-PREPARATION"
    assert step.resultado is not None
    assert "Nenhuma bitola foi selecionada" in step.justificativa_tecnica


def test_rejeita_corrente_invalida() -> None:
    with pytest.raises(EngineeringCalculationError, match="CircuitCurrentResult"):
        preparar_dimensionamento_condutor(
            cast(CircuitCurrentResult, object()),
            _criterios(),
        )


def test_rejeita_criterios_invalidos() -> None:
    with pytest.raises(EngineeringCalculationError, match="CriteriosInstalacao"):
        preparar_dimensionamento_condutor(
            _corrente_circuito(),
            cast(CriteriosInstalacaoCondutor, object()),
        )
