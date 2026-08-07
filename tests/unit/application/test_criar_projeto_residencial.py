"""Tests for CriarProjetoResidencial use case."""

from decimal import Decimal
from typing import cast

import pytest

from eletrocopilot.application.dto.ambiente_dto import AmbienteDTO
from eletrocopilot.application.dto.carga_dto import CargaDTO
from eletrocopilot.application.dto.projeto_dto import ProjetoDTO
from eletrocopilot.application.dto.sistema_alimentacao_dto import (
    SistemaAlimentacaoDTO,
)
from eletrocopilot.application.use_cases.criar_projeto_residencial import (
    CriarProjetoResidencial,
)
from eletrocopilot.domain.entities.projeto import Projeto
from eletrocopilot.domain.enums import (
    FaseAlimentacao,
    OrigemDadosAlimentacao,
    TipoAmbiente,
    TipoCarga,
    TipoProjeto,
    TipoSistemaAlimentacao,
)
from eletrocopilot.domain.value_objects import AreaM2, PotenciaVA, TensaoV


def test_cria_projeto_residencial_a_partir_de_dto() -> None:
    dto = ProjetoDTO(
        nome="Casa Silva",
        descricao="Projeto base",
        tensao_padrao_v=Decimal("127"),
        ambientes=[
            AmbienteDTO(
                nome="Sala",
                tipo=TipoAmbiente.SALA,
                area_m2=Decimal("12"),
                cargas=[
                    CargaDTO(
                        nome="Iluminacao sala",
                        tipo=TipoCarga.ILUMINACAO,
                        potencia_va=Decimal("100"),
                    )
                ],
            )
        ],
    )

    projeto = CriarProjetoResidencial().executar(dto)

    assert isinstance(projeto, Projeto)
    assert projeto.nome == "Casa Silva"
    assert projeto.tipo == TipoProjeto.RESIDENCIAL
    assert projeto.descricao == "Projeto base"
    assert projeto.tensao_padrao_v == TensaoV(Decimal("127"))
    assert len(projeto.ambientes) == 1
    assert projeto.ambientes[0].nome == "Sala"
    assert projeto.ambientes[0].area_m2 == AreaM2(Decimal("12"))
    assert projeto.ambientes[0].cargas[0].nome == "Iluminacao sala"
    assert projeto.ambientes[0].cargas[0].potencia_va == PotenciaVA(Decimal("100"))


def test_use_case_rejeita_objeto_que_nao_e_projeto_dto() -> None:
    use_case = CriarProjetoResidencial()

    with pytest.raises(TypeError):
        use_case.executar(cast(ProjetoDTO, object()))


def test_cria_projeto_com_sistema_alimentacao_a_partir_do_dto() -> None:
    dto = ProjetoDTO(
        nome="Casa alimentada",
        tensao_padrao_v=Decimal("127"),
        sistema_alimentacao=SistemaAlimentacaoDTO(
            fases_disponiveis=(FaseAlimentacao.FASE_2, FaseAlimentacao.FASE_1),
            neutro_disponivel=True,
            tensao_fase_neutro_v=Decimal("127"),
            tensao_fase_fase_v=Decimal("220"),
            origem_dados=OrigemDadosAlimentacao.DECLARADA_USUARIO,
        ),
    )

    projeto = CriarProjetoResidencial().executar(dto)

    assert projeto.sistema_alimentacao is not None
    assert projeto.sistema_alimentacao.tipo_alimentacao == (
        TipoSistemaAlimentacao.BIFASICO
    )
    assert projeto.sistema_alimentacao.fases_disponiveis == (
        FaseAlimentacao.FASE_1,
        FaseAlimentacao.FASE_2,
    )
