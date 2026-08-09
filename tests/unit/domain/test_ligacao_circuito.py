"""Tests for structural circuit-to-supply connections."""

from dataclasses import FrozenInstanceError
from decimal import Decimal
from typing import cast

import pytest

from eletrocopilot.domain.entities import (
    LigacaoCircuito,
    SistemaAlimentacao,
)
from eletrocopilot.domain.enums import (
    FaseAlimentacao,
    OrigemDadosAlimentacao,
)
from eletrocopilot.domain.exceptions import DomainValidationError
from eletrocopilot.domain.value_objects import TensaoV


def _bifasico_com_neutro() -> SistemaAlimentacao:
    return SistemaAlimentacao(
        fases_disponiveis=(
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_2,
        ),
        neutro_disponivel=True,
        tensao_fase_neutro_v=TensaoV(Decimal("127")),
        tensao_fase_fase_v=TensaoV(Decimal("220")),
        origem_dados=OrigemDadosAlimentacao.DECLARADA_USUARIO,
    )


def _trifasico_sem_neutro() -> SistemaAlimentacao:
    return SistemaAlimentacao(
        fases_disponiveis=(
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_2,
            FaseAlimentacao.FASE_3,
        ),
        neutro_disponivel=False,
        tensao_fase_neutro_v=None,
        tensao_fase_fase_v=TensaoV(Decimal("380")),
        origem_dados=OrigemDadosAlimentacao.DECLARADA_USUARIO,
    )


def test_cria_ligacao_fase_neutro() -> None:
    connection = LigacaoCircuito(
        fases_utilizadas=(FaseAlimentacao.FASE_1,),
        neutro_utilizado=True,
    )

    assert connection.fases_utilizadas == (FaseAlimentacao.FASE_1,)
    assert connection.neutro_utilizado is True


def test_cria_ligacao_entre_duas_fases_sem_neutro() -> None:
    connection = LigacaoCircuito(
        fases_utilizadas=(
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_2,
        ),
        neutro_utilizado=False,
    )

    assert connection.fases_utilizadas == (
        FaseAlimentacao.FASE_1,
        FaseAlimentacao.FASE_2,
    )


def test_normaliza_ordem_das_fases_utilizadas() -> None:
    connection = LigacaoCircuito(
        fases_utilizadas=(
            FaseAlimentacao.FASE_3,
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_2,
        ),
        neutro_utilizado=False,
    )

    assert connection.fases_utilizadas == (
        FaseAlimentacao.FASE_1,
        FaseAlimentacao.FASE_2,
        FaseAlimentacao.FASE_3,
    )


@pytest.mark.parametrize(
    "phases",
    [
        (),
        (
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_1,
        ),
    ],
)
def test_rejeita_quantidade_ou_duplicidade_de_fases(
    phases: tuple[FaseAlimentacao, ...],
) -> None:
    with pytest.raises(DomainValidationError):
        LigacaoCircuito(
            fases_utilizadas=phases,
            neutro_utilizado=True,
        )


def test_rejeita_colecao_de_fases_que_nao_seja_tupla() -> None:
    with pytest.raises(
        DomainValidationError,
        match="tupla",
    ):
        LigacaoCircuito(
            fases_utilizadas=cast(
                tuple[FaseAlimentacao, ...],
                [FaseAlimentacao.FASE_1],
            ),
            neutro_utilizado=True,
        )


def test_rejeita_fase_com_tipo_incorreto() -> None:
    with pytest.raises(DomainValidationError):
        LigacaoCircuito(
            fases_utilizadas=cast(
                tuple[FaseAlimentacao, ...],
                ("fase_1",),
            ),
            neutro_utilizado=True,
        )


def test_rejeita_neutro_com_tipo_incorreto() -> None:
    with pytest.raises(
        DomainValidationError,
        match="booleano",
    ):
        LigacaoCircuito(
            fases_utilizadas=(FaseAlimentacao.FASE_1,),
            neutro_utilizado=cast(bool, 1),
        )


def test_rejeita_uma_fase_sem_neutro() -> None:
    with pytest.raises(
        DomainValidationError,
        match="precisa utilizar neutro",
    ):
        LigacaoCircuito(
            fases_utilizadas=(FaseAlimentacao.FASE_1,),
            neutro_utilizado=False,
        )


def test_valida_ligacao_compativel_com_sistema() -> None:
    connection = LigacaoCircuito(
        fases_utilizadas=(FaseAlimentacao.FASE_1,),
        neutro_utilizado=True,
    )

    connection.validar_no_sistema(_bifasico_com_neutro())


def test_rejeita_fase_indisponivel_no_sistema() -> None:
    connection = LigacaoCircuito(
        fases_utilizadas=(FaseAlimentacao.FASE_3,),
        neutro_utilizado=True,
    )

    with pytest.raises(
        DomainValidationError,
        match="fases indisponiveis",
    ):
        connection.validar_no_sistema(_bifasico_com_neutro())


def test_rejeita_neutro_indisponivel_no_sistema() -> None:
    connection = LigacaoCircuito(
        fases_utilizadas=(
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_2,
        ),
        neutro_utilizado=True,
    )

    with pytest.raises(
        DomainValidationError,
        match="nao disponibiliza neutro",
    ):
        connection.validar_no_sistema(_trifasico_sem_neutro())


def test_aceita_ligacao_multifasica_sem_neutro_disponivel() -> None:
    connection = LigacaoCircuito(
        fases_utilizadas=(
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_3,
        ),
        neutro_utilizado=False,
    )

    connection.validar_no_sistema(_trifasico_sem_neutro())


def test_rejeita_sistema_com_tipo_incorreto() -> None:
    connection = LigacaoCircuito(
        fases_utilizadas=(FaseAlimentacao.FASE_1,),
        neutro_utilizado=True,
    )

    with pytest.raises(
        DomainValidationError,
        match="SistemaAlimentacao",
    ):
        connection.validar_no_sistema(cast(SistemaAlimentacao, object()))


def test_ligacao_circuito_e_imutavel() -> None:
    connection = LigacaoCircuito(
        fases_utilizadas=(FaseAlimentacao.FASE_1,),
        neutro_utilizado=True,
    )

    with pytest.raises(FrozenInstanceError):
        connection.neutro_utilizado = False  # type: ignore[misc]
