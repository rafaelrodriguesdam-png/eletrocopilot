"""Tests for application DTOs."""

from decimal import Decimal

import pytest
from pydantic import ValidationError

from eletrocopilot.application.dto.ambiente_dto import AmbienteDTO
from eletrocopilot.application.dto.carga_dto import CargaDTO
from eletrocopilot.application.dto.projeto_dto import ProjetoDTO
from eletrocopilot.application.dto.sistema_alimentacao_dto import (
    SistemaAlimentacaoDTO,
)
from eletrocopilot.domain.enums import (
    FaseAlimentacao,
    OrigemDadosAlimentacao,
    TipoAmbiente,
    TipoCarga,
)
from eletrocopilot.domain.numeric_safety import MAX_LOAD_QUANTITY


def test_cria_dtos_validos() -> None:
    carga = CargaDTO(
        nome="Tomada bancada",
        tipo=TipoCarga.TUG,
        potencia_va=Decimal("600"),
        quantidade=2,
    )
    ambiente = AmbienteDTO(
        nome="Cozinha",
        tipo=TipoAmbiente.COZINHA,
        area_m2=Decimal("8.5"),
        cargas=[carga],
    )
    projeto = ProjetoDTO(
        nome="Casa",
        ambientes=[ambiente],
        tensao_padrao_v=Decimal("127"),
    )

    assert projeto.nome == "Casa"
    assert projeto.tensao_padrao_v == Decimal("127")
    assert projeto.ambientes[0].cargas[0].potencia_va == Decimal("600")


def test_dto_rejeita_potencia_nao_positiva() -> None:
    with pytest.raises(ValidationError):
        CargaDTO(nome="Carga", tipo=TipoCarga.TUG, potencia_va=Decimal("0"))


def test_dto_rejeita_area_nao_positiva() -> None:
    with pytest.raises(ValidationError):
        AmbienteDTO(nome="Sala", area_m2=Decimal("0"))


def test_dto_rejeita_nome_em_branco() -> None:
    with pytest.raises(ValidationError):
        ProjetoDTO(nome="   ")


def test_dto_rejeita_campo_extra() -> None:
    with pytest.raises(ValidationError):
        ProjetoDTO.model_validate({"nome": "Casa", "campo_extra": "valor"})


@pytest.mark.parametrize("value", [True, False])
def test_carga_dto_rejeita_booleano_como_quantidade(value: bool) -> None:
    with pytest.raises(ValidationError, match="nao booleano"):
        CargaDTO(
            nome="Carga",
            tipo=TipoCarga.TUE,
            potencia_va=Decimal("100"),
            quantidade=value,
        )


@pytest.mark.parametrize(("value", "expected"), [(1, 1), (1.0, 1), ("1", 1)])
def test_carga_dto_preserva_coercao_deliberada_de_quantidade(
    value: object,
    expected: int,
) -> None:
    carga = CargaDTO.model_validate(
        {
            "nome": "Carga",
            "tipo": TipoCarga.TUE,
            "potencia_va": "100",
            "quantidade": value,
        }
    )

    assert carga.quantidade == expected


@pytest.mark.parametrize("value", [0, -1])
def test_carga_dto_mantem_rejeicao_de_quantidade_nao_positiva(value: int) -> None:
    with pytest.raises(ValidationError):
        CargaDTO(
            nome="Carga",
            tipo=TipoCarga.TUE,
            potencia_va=Decimal("100"),
            quantidade=value,
        )


def test_dto_rejeita_decimal_fora_da_faixa_computacional() -> None:
    with pytest.raises(ValidationError, match="faixa computacional segura"):
        CargaDTO(
            nome="Carga",
            tipo=TipoCarga.TUE,
            potencia_va=Decimal("1e308"),
        )


@pytest.mark.parametrize(
    "quantity",
    [MAX_LOAD_QUANTITY - 1, MAX_LOAD_QUANTITY],
)
def test_carga_dto_aceita_limite_operacional_de_quantidade(quantity: int) -> None:
    carga = CargaDTO(
        nome="Carga",
        tipo=TipoCarga.TUE,
        potencia_va=Decimal("100"),
        quantidade=quantity,
    )

    assert carga.quantidade == quantity


@pytest.mark.parametrize(
    "quantity",
    [MAX_LOAD_QUANTITY + 1, 10**12, 10**28, int("9" * 1000)],
)
def test_carga_dto_rejeita_quantidade_acima_do_limite_operacional(
    quantity: int,
) -> None:
    with pytest.raises(ValidationError, match="limite operacional"):
        CargaDTO(
            nome="Carga",
            tipo=TipoCarga.TUE,
            potencia_va=Decimal("100"),
            quantidade=quantity,
        )


def test_sistema_alimentacao_dto_normaliza_fases() -> None:
    dto = SistemaAlimentacaoDTO(
        fases_disponiveis=(FaseAlimentacao.FASE_2, FaseAlimentacao.FASE_1),
        neutro_disponivel=True,
        tensao_fase_neutro_v=Decimal("127"),
        tensao_fase_fase_v=Decimal("220"),
        origem_dados=OrigemDadosAlimentacao.DECLARADA_USUARIO,
    )

    assert dto.fases_disponiveis == (
        FaseAlimentacao.FASE_1,
        FaseAlimentacao.FASE_2,
    )


def test_sistema_alimentacao_dto_rejeita_incoerencia() -> None:
    with pytest.raises(ValidationError, match="fase-fase"):
        SistemaAlimentacaoDTO(
            fases_disponiveis=(FaseAlimentacao.FASE_1, FaseAlimentacao.FASE_2),
            neutro_disponivel=True,
            tensao_fase_neutro_v=Decimal("127"),
            tensao_fase_fase_v=None,
            origem_dados=OrigemDadosAlimentacao.DECLARADA_USUARIO,
        )


def test_projeto_dto_rejeita_tensao_fora_do_sistema_alimentacao() -> None:
    with pytest.raises(ValidationError, match="tensoes disponiveis"):
        ProjetoDTO(
            nome="Casa",
            tensao_padrao_v=Decimal("380"),
            sistema_alimentacao=SistemaAlimentacaoDTO(
                fases_disponiveis=(
                    FaseAlimentacao.FASE_1,
                    FaseAlimentacao.FASE_2,
                ),
                neutro_disponivel=True,
                tensao_fase_neutro_v=Decimal("127"),
                tensao_fase_fase_v=Decimal("220"),
                origem_dados=(OrigemDadosAlimentacao.DECLARADA_USUARIO),
            ),
        )
