"""Tests for voltage resolution from explicit circuit connections."""

from decimal import Decimal
from typing import cast

import pytest

from eletrocopilot.domain.entities import LigacaoCircuito, SistemaAlimentacao
from eletrocopilot.domain.enums import FaseAlimentacao, OrigemDadosAlimentacao
from eletrocopilot.domain.value_objects import TensaoV
from eletrocopilot.engineering.currents import (
    CircuitConnectionVoltageKind,
    resolver_tensao_ligacao_circuito,
)
from eletrocopilot.engineering.exceptions import EngineeringCalculationError


def _trifasico_com_neutro() -> SistemaAlimentacao:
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


def test_resolve_uma_fase_com_neutro_para_tensao_fase_neutro() -> None:
    ligacao = LigacaoCircuito(
        fases_utilizadas=(FaseAlimentacao.FASE_2,),
        neutro_utilizado=True,
    )

    result = resolver_tensao_ligacao_circuito(
        ligacao=ligacao,
        sistema=_trifasico_com_neutro(),
    )

    assert result.ligacao is ligacao
    assert result.tensao == TensaoV(Decimal("127"))
    assert result.tipo_tensao is CircuitConnectionVoltageKind.FASE_NEUTRO


def test_resolve_duas_fases_sem_neutro_para_tensao_fase_fase() -> None:
    ligacao = LigacaoCircuito(
        fases_utilizadas=(
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_3,
        ),
        neutro_utilizado=False,
    )

    result = resolver_tensao_ligacao_circuito(
        ligacao=ligacao,
        sistema=_trifasico_com_neutro(),
    )

    assert result.tensao == TensaoV(Decimal("220"))
    assert result.tipo_tensao is CircuitConnectionVoltageKind.FASE_FASE


def test_resolve_tres_fases_sem_neutro_para_tensao_fase_fase() -> None:
    ligacao = LigacaoCircuito(
        fases_utilizadas=(
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_2,
            FaseAlimentacao.FASE_3,
        ),
        neutro_utilizado=False,
    )

    result = resolver_tensao_ligacao_circuito(
        ligacao=ligacao,
        sistema=_trifasico_com_neutro(),
    )

    assert result.tensao == TensaoV(Decimal("220"))
    assert result.tipo_tensao is CircuitConnectionVoltageKind.FASE_FASE


@pytest.mark.parametrize(
    "fases",
    [
        (
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_2,
        ),
        (
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_2,
            FaseAlimentacao.FASE_3,
        ),
    ],
)
def test_rejeita_ligacao_multifase_com_neutro_sem_tensao_unica(
    fases: tuple[FaseAlimentacao, ...],
) -> None:
    ligacao = LigacaoCircuito(
        fases_utilizadas=fases,
        neutro_utilizado=True,
    )

    with pytest.raises(
        EngineeringCalculationError,
        match="tensao nominal unica",
    ):
        resolver_tensao_ligacao_circuito(
            ligacao=ligacao,
            sistema=_trifasico_com_neutro(),
        )


def test_rejeita_fase_indisponivel_no_sistema() -> None:
    sistema = SistemaAlimentacao(
        fases_disponiveis=(
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_2,
        ),
        neutro_disponivel=True,
        tensao_fase_neutro_v=TensaoV(Decimal("127")),
        tensao_fase_fase_v=TensaoV(Decimal("220")),
        origem_dados=OrigemDadosAlimentacao.DECLARADA_USUARIO,
    )
    ligacao = LigacaoCircuito(
        fases_utilizadas=(FaseAlimentacao.FASE_3,),
        neutro_utilizado=True,
    )

    with pytest.raises(
        EngineeringCalculationError,
        match="incompativel",
    ):
        resolver_tensao_ligacao_circuito(
            ligacao=ligacao,
            sistema=sistema,
        )


def test_rejeita_neutro_indisponivel_no_sistema() -> None:
    sistema = SistemaAlimentacao(
        fases_disponiveis=(
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_2,
        ),
        neutro_disponivel=False,
        tensao_fase_neutro_v=None,
        tensao_fase_fase_v=TensaoV(Decimal("220")),
        origem_dados=OrigemDadosAlimentacao.DECLARADA_USUARIO,
    )
    ligacao = LigacaoCircuito(
        fases_utilizadas=(FaseAlimentacao.FASE_1,),
        neutro_utilizado=True,
    )

    with pytest.raises(
        EngineeringCalculationError,
        match="incompativel",
    ):
        resolver_tensao_ligacao_circuito(
            ligacao=ligacao,
            sistema=sistema,
        )


def test_rejeita_tipos_invalidos() -> None:
    ligacao = LigacaoCircuito(
        fases_utilizadas=(FaseAlimentacao.FASE_1,),
        neutro_utilizado=True,
    )
    sistema = _trifasico_com_neutro()

    with pytest.raises(
        EngineeringCalculationError,
        match="LigacaoCircuito",
    ):
        resolver_tensao_ligacao_circuito(
            ligacao=cast(LigacaoCircuito, object()),
            sistema=sistema,
        )

    with pytest.raises(
        EngineeringCalculationError,
        match="SistemaAlimentacao",
    ):
        resolver_tensao_ligacao_circuito(
            ligacao=ligacao,
            sistema=cast(SistemaAlimentacao, object()),
        )
