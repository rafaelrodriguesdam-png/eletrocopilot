"""Tests for application DTOs."""

from decimal import Decimal

import pytest
from pydantic import ValidationError

from eletrocopilot.application.dto.ambiente_dto import AmbienteDTO
from eletrocopilot.application.dto.carga_dto import CargaDTO
from eletrocopilot.application.dto.projeto_dto import ProjetoDTO
from eletrocopilot.domain.enums import TipoAmbiente, TipoCarga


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
