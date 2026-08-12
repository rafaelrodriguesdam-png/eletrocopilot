"""Tests for apparent current calculated from explicit circuit connections."""

from dataclasses import replace
from decimal import Decimal
from typing import cast

import pytest

from eletrocopilot.domain.entities import (
    Ambiente,
    Carga,
    LigacaoCircuito,
    Projeto,
    SistemaAlimentacao,
)
from eletrocopilot.domain.enums import (
    FaseAlimentacao,
    OrigemDadosAlimentacao,
    TipoAmbiente,
    TipoCarga,
    TipoCircuito,
)
from eletrocopilot.domain.value_objects import (
    AreaM2,
    CorrenteA,
    PerimetroM,
    PotenciaVA,
    TensaoV,
)
from eletrocopilot.engineering.circuits import (
    SuggestedCircuit,
    dividir_circuitos_residenciais,
)
from eletrocopilot.engineering.currents import (
    calcular_corrente_circuito_por_ligacao,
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


def _sistema_127_220() -> SistemaAlimentacao:
    return SistemaAlimentacao(
        fases_disponiveis=(
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_2,
            FaseAlimentacao.FASE_3,
        ),
        neutro_disponivel=True,
        tensao_fase_neutro_v=TensaoV(Decimal("127")),
        tensao_fase_fase_v=TensaoV(Decimal("220")),
        origem_dados=OrigemDadosAlimentacao.DECLARADA_USUARIO,
    )


def _lighting_circuit() -> SuggestedCircuit:
    projeto = Projeto(
        nome="Casa",
        ambientes=[_sala()],
    )
    divisao = dividir_circuitos_residenciais(projeto)
    return next(
        circuito
        for circuito in divisao.circuitos
        if circuito.tipo == TipoCircuito.ILUMINACAO
    )


def _specific_220_circuit() -> SuggestedCircuit:
    carga = Carga(
        nome="Chuveiro",
        tipo=TipoCarga.TUE,
        potencia_va=PotenciaVA(Decimal("5500")),
        tensao_v=TensaoV(Decimal("220")),
    )
    projeto = Projeto(
        nome="Casa",
        ambientes=[_cozinha(cargas=[carga])],
    )
    divisao = dividir_circuitos_residenciais(projeto)
    return next(
        circuito
        for circuito in divisao.circuitos
        if circuito.tipo == TipoCircuito.USO_ESPECIFICO
    )


def test_calcula_corrente_1f_n_com_tensao_fase_neutro() -> None:
    circuito = _lighting_circuit()
    ligacao = LigacaoCircuito(
        fases_utilizadas=(FaseAlimentacao.FASE_2,),
        neutro_utilizado=True,
    )

    result = calcular_corrente_circuito_por_ligacao(
        circuito,
        ligacao=ligacao,
        sistema=_sistema_127_220(),
    )

    assert result.tensao == TensaoV(Decimal("127"))
    assert result.corrente == CorrenteA(Decimal("160") / Decimal("127"))
    assert result.origem_tensao == "ligacao_sistema_alimentacao"


def test_calcula_corrente_2f_sem_neutro_com_tensao_fase_fase() -> None:
    circuito = _lighting_circuit()
    ligacao = LigacaoCircuito(
        fases_utilizadas=(
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_3,
        ),
        neutro_utilizado=False,
    )

    result = calcular_corrente_circuito_por_ligacao(
        circuito,
        ligacao=ligacao,
        sistema=_sistema_127_220(),
    )

    assert result.tensao == TensaoV(Decimal("220"))
    assert result.corrente == CorrenteA(Decimal("160") / Decimal("220"))


def test_aceita_carga_220_em_ligacao_2f_sem_neutro() -> None:
    circuito = _specific_220_circuit()
    ligacao = LigacaoCircuito(
        fases_utilizadas=(
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_2,
        ),
        neutro_utilizado=False,
    )

    result = calcular_corrente_circuito_por_ligacao(
        circuito,
        ligacao=ligacao,
        sistema=_sistema_127_220(),
    )

    assert result.tensao == TensaoV(Decimal("220"))
    assert result.corrente == CorrenteA(Decimal("25"))


def test_rejeita_carga_220_em_ligacao_1f_n_127() -> None:
    circuito = _specific_220_circuit()
    ligacao = LigacaoCircuito(
        fases_utilizadas=(FaseAlimentacao.FASE_1,),
        neutro_utilizado=True,
    )

    with pytest.raises(
        EngineeringCalculationError,
        match="diverge de tensao declarada",
    ):
        calcular_corrente_circuito_por_ligacao(
            circuito,
            ligacao=ligacao,
            sistema=_sistema_127_220(),
        )


def test_rejeita_tensao_direta_do_circuito_incompativel() -> None:
    circuito = replace(
        _lighting_circuit(),
        tensao_v=TensaoV(Decimal("220")),
    )
    ligacao = LigacaoCircuito(
        fases_utilizadas=(FaseAlimentacao.FASE_1,),
        neutro_utilizado=True,
    )

    with pytest.raises(
        EngineeringCalculationError,
        match="diverge de tensao declarada",
    ):
        calcular_corrente_circuito_por_ligacao(
            circuito,
            ligacao=ligacao,
            sistema=_sistema_127_220(),
        )


def test_rejeita_corrente_trifasica_sem_assumir_sqrt3() -> None:
    circuito = _lighting_circuit()
    ligacao = LigacaoCircuito(
        fases_utilizadas=(
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_2,
            FaseAlimentacao.FASE_3,
        ),
        neutro_utilizado=False,
    )

    with pytest.raises(
        EngineeringCalculationError,
        match="trifasica",
    ):
        calcular_corrente_circuito_por_ligacao(
            circuito,
            ligacao=ligacao,
            sistema=_sistema_127_220(),
        )


def test_rejeita_topologia_trifasica_antes_de_validar_tensao_declarada() -> None:
    circuito = replace(
        _lighting_circuit(),
        tensao_v=TensaoV(Decimal("127")),
    )
    ligacao = LigacaoCircuito(
        fases_utilizadas=(
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_2,
            FaseAlimentacao.FASE_3,
        ),
        neutro_utilizado=False,
    )

    with pytest.raises(
        EngineeringCalculationError,
        match="trifasica",
    ):
        calcular_corrente_circuito_por_ligacao(
            circuito,
            ligacao=ligacao,
            sistema=_sistema_127_220(),
        )


def test_ledger_registra_ligacao_tensao_formula_e_resultado() -> None:
    circuito = _lighting_circuit()
    ligacao = LigacaoCircuito(
        fases_utilizadas=(FaseAlimentacao.FASE_1,),
        neutro_utilizado=True,
    )

    result = calcular_corrente_circuito_por_ligacao(
        circuito,
        ligacao=ligacao,
        sistema=_sistema_127_220(),
    )
    step = result.ledger.passos[0]
    inputs = {item.nome: item for item in step.entradas}

    assert step.formula is not None
    assert step.formula.expressao == "I = S / U"
    assert inputs["topologia de ligacao"].valor == "1F+N"
    assert inputs["fases utilizadas"].valor == FaseAlimentacao.FASE_1.value
    assert inputs["neutro utilizado"].valor == "sim"
    assert inputs["tipo de tensao"].valor == "fase_neutro"
    assert inputs["tensao resolvida pela ligacao"].valor == Decimal("127")
    assert step.resultado is not None
    assert step.resultado.valor == Decimal("160") / Decimal("127")
    assert step.regras_aplicadas[0].codigo == ("ECOP-CIRCUIT-APPARENT-CURRENT")
    assert "nao calcula corrente trifasica" in step.justificativa_tecnica


def test_rejeita_circuito_invalido() -> None:
    ligacao = LigacaoCircuito(
        fases_utilizadas=(FaseAlimentacao.FASE_1,),
        neutro_utilizado=True,
    )

    with pytest.raises(
        EngineeringCalculationError,
        match="SuggestedCircuit",
    ):
        calcular_corrente_circuito_por_ligacao(
            cast(SuggestedCircuit, object()),
            ligacao=ligacao,
            sistema=_sistema_127_220(),
        )
