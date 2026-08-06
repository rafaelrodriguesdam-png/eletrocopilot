"""Tests for the structural residential supply-system model."""

from dataclasses import FrozenInstanceError
from decimal import Decimal
from typing import cast

import pytest

from eletrocopilot.domain.entities import SistemaAlimentacao
from eletrocopilot.domain.enums import (
    FaseAlimentacao,
    OrigemDadosAlimentacao,
    TipoSistemaAlimentacao,
)
from eletrocopilot.domain.exceptions import DomainValidationError
from eletrocopilot.domain.value_objects import TensaoV


def test_cria_alimentacao_monofasica_estrutural() -> None:
    supply = SistemaAlimentacao(
        fases_disponiveis=(FaseAlimentacao.FASE_1,),
        neutro_disponivel=True,
        tensao_fase_neutro_v=TensaoV(Decimal("127")),
        tensao_fase_fase_v=None,
        origem_dados=OrigemDadosAlimentacao.DECLARADA_USUARIO,
    )

    assert supply.tipo_alimentacao == TipoSistemaAlimentacao.MONOFASICO
    assert supply.tensoes_disponiveis == (TensaoV(Decimal("127")),)


def test_cria_alimentacao_bifasica_com_duas_tensoes() -> None:
    supply = SistemaAlimentacao(
        fases_disponiveis=(
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_2,
        ),
        neutro_disponivel=True,
        tensao_fase_neutro_v=TensaoV(Decimal("127")),
        tensao_fase_fase_v=TensaoV(Decimal("220")),
        origem_dados=OrigemDadosAlimentacao.EXEMPLO_ACADEMICO,
    )

    assert supply.tipo_alimentacao == TipoSistemaAlimentacao.BIFASICO
    assert supply.tensoes_disponiveis == (
        TensaoV(Decimal("127")),
        TensaoV(Decimal("220")),
    )


def test_normaliza_ordem_das_fases_disponiveis() -> None:
    supply = SistemaAlimentacao(
        fases_disponiveis=(
            FaseAlimentacao.FASE_3,
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_2,
        ),
        neutro_disponivel=False,
        tensao_fase_neutro_v=None,
        tensao_fase_fase_v=TensaoV(Decimal("380")),
        origem_dados=OrigemDadosAlimentacao.DECLARADA_USUARIO,
    )
    canonical_supply = SistemaAlimentacao(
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

    assert supply.fases_disponiveis == (
        FaseAlimentacao.FASE_1,
        FaseAlimentacao.FASE_2,
        FaseAlimentacao.FASE_3,
    )
    assert supply == canonical_supply


def test_cria_alimentacao_trifasica_sem_neutro() -> None:
    supply = SistemaAlimentacao(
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

    assert supply.tipo_alimentacao == TipoSistemaAlimentacao.TRIFASICO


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
        SistemaAlimentacao(
            fases_disponiveis=phases,
            neutro_disponivel=True,
            tensao_fase_neutro_v=TensaoV(Decimal("127")),
            tensao_fase_fase_v=None,
            origem_dados=OrigemDadosAlimentacao.DECLARADA_USUARIO,
        )


def test_rejeita_tensao_fase_neutro_sem_neutro() -> None:
    with pytest.raises(DomainValidationError, match="sem neutro"):
        SistemaAlimentacao(
            fases_disponiveis=(
                FaseAlimentacao.FASE_1,
                FaseAlimentacao.FASE_2,
            ),
            neutro_disponivel=False,
            tensao_fase_neutro_v=TensaoV(Decimal("127")),
            tensao_fase_fase_v=TensaoV(Decimal("220")),
            origem_dados=OrigemDadosAlimentacao.DECLARADA_USUARIO,
        )


def test_rejeita_tensao_fase_fase_com_uma_fase() -> None:
    with pytest.raises(DomainValidationError, match="ao menos duas fases"):
        SistemaAlimentacao(
            fases_disponiveis=(FaseAlimentacao.FASE_1,),
            neutro_disponivel=True,
            tensao_fase_neutro_v=TensaoV(Decimal("127")),
            tensao_fase_fase_v=TensaoV(Decimal("220")),
            origem_dados=OrigemDadosAlimentacao.DECLARADA_USUARIO,
        )


def test_rejeita_duas_fases_sem_tensao_fase_fase() -> None:
    with pytest.raises(DomainValidationError, match="deve ser informada"):
        SistemaAlimentacao(
            fases_disponiveis=(
                FaseAlimentacao.FASE_1,
                FaseAlimentacao.FASE_2,
            ),
            neutro_disponivel=True,
            tensao_fase_neutro_v=TensaoV(Decimal("127")),
            tensao_fase_fase_v=None,
            origem_dados=OrigemDadosAlimentacao.DECLARADA_USUARIO,
        )


def test_rejeita_valores_com_tipos_incorretos() -> None:
    with pytest.raises(DomainValidationError):
        SistemaAlimentacao(
            fases_disponiveis=cast(
                tuple[FaseAlimentacao, ...],
                ("fase_1",),
            ),
            neutro_disponivel=True,
            tensao_fase_neutro_v=TensaoV(Decimal("127")),
            tensao_fase_fase_v=None,
            origem_dados=OrigemDadosAlimentacao.DECLARADA_USUARIO,
        )


def test_sistema_alimentacao_e_imutavel() -> None:
    supply = SistemaAlimentacao(
        fases_disponiveis=(FaseAlimentacao.FASE_1,),
        neutro_disponivel=True,
        tensao_fase_neutro_v=TensaoV(Decimal("127")),
        tensao_fase_fase_v=None,
        origem_dados=OrigemDadosAlimentacao.DECLARADA_USUARIO,
    )

    with pytest.raises(FrozenInstanceError):
        supply.neutro_disponivel = False  # type: ignore[misc]
