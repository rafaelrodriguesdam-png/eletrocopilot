"""Tests for Projeto entity."""

from datetime import UTC, datetime
from decimal import Decimal

import pytest

from eletrocopilot.domain.entities.ambiente import Ambiente
from eletrocopilot.domain.entities.projeto import Projeto
from eletrocopilot.domain.entities.quadro_distribuicao import QuadroDistribuicao
from eletrocopilot.domain.entities.sistema_alimentacao import SistemaAlimentacao
from eletrocopilot.domain.enums import (
    FaseAlimentacao,
    OrigemDadosAlimentacao,
    TipoProjeto,
)
from eletrocopilot.domain.exceptions import DomainValidationError
from eletrocopilot.domain.value_objects import AreaM2, TensaoV


def _ambiente() -> Ambiente:
    return Ambiente(nome="Sala", area_m2=AreaM2(Decimal("10")))


def test_cria_projeto_residencial_valido() -> None:
    ambiente = _ambiente()
    projeto = Projeto(
        nome="  Casa Silva  ",
        ambientes=[ambiente],
        descricao="Projeto inicial",
        criado_em=datetime(2026, 7, 7, tzinfo=UTC),
    )

    assert projeto.nome == "Casa Silva"
    assert projeto.tipo == TipoProjeto.RESIDENCIAL
    assert projeto.ambientes == [ambiente]
    assert projeto.descricao == "Projeto inicial"


def test_cria_projeto_com_tensao_padrao() -> None:
    projeto = Projeto(
        nome="Casa",
        tensao_padrao_v=TensaoV(Decimal("127")),
    )

    assert projeto.tensao_padrao_v == TensaoV(Decimal("127"))


def test_cria_projeto_com_sistema_alimentacao_consistente() -> None:
    supply = SistemaAlimentacao(
        fases_disponiveis=(
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_2,
        ),
        neutro_disponivel=True,
        tensao_fase_neutro_v=TensaoV(Decimal("127")),
        tensao_fase_fase_v=TensaoV(Decimal("220")),
        origem_dados=OrigemDadosAlimentacao.DECLARADA_USUARIO,
    )

    projeto = Projeto(
        nome="Casa",
        tensao_padrao_v=TensaoV(Decimal("127")),
        sistema_alimentacao=supply,
    )

    assert projeto.sistema_alimentacao == supply


def test_rejeita_tensao_padrao_fora_do_sistema_alimentacao() -> None:
    supply = SistemaAlimentacao(
        fases_disponiveis=(
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_2,
        ),
        neutro_disponivel=True,
        tensao_fase_neutro_v=TensaoV(Decimal("127")),
        tensao_fase_fase_v=TensaoV(Decimal("220")),
        origem_dados=OrigemDadosAlimentacao.DECLARADA_USUARIO,
    )

    with pytest.raises(DomainValidationError, match="tensoes disponiveis"):
        Projeto(
            nome="Casa",
            tensao_padrao_v=TensaoV(Decimal("380")),
            sistema_alimentacao=supply,
        )


def test_adiciona_ambiente_ao_projeto() -> None:
    projeto = Projeto(nome="Casa")
    ambiente = _ambiente()

    projeto.adicionar_ambiente(ambiente)

    assert projeto.ambientes == [ambiente]


def test_rejeita_ambiente_duplicado() -> None:
    ambiente = _ambiente()

    with pytest.raises(DomainValidationError):
        Projeto(nome="Casa", ambientes=[ambiente, ambiente])


def test_rejeita_data_sem_timezone() -> None:
    with pytest.raises(DomainValidationError):
        Projeto(nome="Casa", criado_em=datetime(2026, 7, 7))


def test_define_quadro_distribuicao() -> None:
    projeto = Projeto(nome="Casa")
    quadro = QuadroDistribuicao(nome="QD principal")

    projeto.definir_quadro_distribuicao(quadro)

    assert projeto.quadro_distribuicao == quadro
