"""Tests for conductor installation criteria."""

from decimal import Decimal
from typing import cast

import pytest

from eletrocopilot.domain.entities import CriteriosInstalacaoCondutor
from eletrocopilot.domain.enums import (
    MaterialCondutor,
    MetodoInstalacao,
    NumeroCondutoresCarregados,
    TipoInstalacao,
    TipoIsolacao,
)
from eletrocopilot.domain.exceptions import DomainValidationError
from eletrocopilot.domain.value_objects import ComprimentoM


def test_cria_criterios_instalacao_validos() -> None:
    criterios = CriteriosInstalacaoCondutor(
        material=MaterialCondutor.COBRE,
        tipo_isolacao=TipoIsolacao.PVC,
        metodo_instalacao=MetodoInstalacao.ELETRODUTO_EMBUTIDO,
        numero_condutores_carregados=NumeroCondutoresCarregados.DOIS,
        tipo_instalacao=TipoInstalacao.INTERNA,
        temperatura_ambiente_c=Decimal("30"),
        agrupamento_circuitos=2,
        comprimento_m=ComprimentoM(Decimal("18")),
        criterios_normativos_aplicaveis=("capacidade de conducao",),
        observacoes="Circuito residencial interno",
    )

    assert criterios.material == MaterialCondutor.COBRE
    assert criterios.tipo_isolacao == TipoIsolacao.PVC
    assert criterios.temperatura_ambiente_c == Decimal("30")
    assert criterios.agrupamento_circuitos == 2
    assert criterios.comprimento_m == ComprimentoM(Decimal("18"))
    assert criterios.criterios_normativos_aplicaveis == ("capacidade de conducao",)


def test_rejeita_material_invalido() -> None:
    with pytest.raises(DomainValidationError, match="material"):
        CriteriosInstalacaoCondutor(
            material=cast(MaterialCondutor, "aco"),
            tipo_isolacao=TipoIsolacao.PVC,
            metodo_instalacao=MetodoInstalacao.ELETRODUTO_EMBUTIDO,
            numero_condutores_carregados=NumeroCondutoresCarregados.DOIS,
            tipo_instalacao=TipoInstalacao.INTERNA,
            temperatura_ambiente_c=Decimal("30"),
        )


def test_rejeita_temperatura_invalida() -> None:
    with pytest.raises(DomainValidationError, match="temperatura"):
        CriteriosInstalacaoCondutor(
            material=MaterialCondutor.COBRE,
            tipo_isolacao=TipoIsolacao.PVC,
            metodo_instalacao=MetodoInstalacao.ELETRODUTO_EMBUTIDO,
            numero_condutores_carregados=NumeroCondutoresCarregados.DOIS,
            tipo_instalacao=TipoInstalacao.INTERNA,
            temperatura_ambiente_c=Decimal("150"),
        )


def test_rejeita_agrupamento_nao_positivo() -> None:
    with pytest.raises(DomainValidationError, match="agrupamento"):
        CriteriosInstalacaoCondutor(
            material=MaterialCondutor.COBRE,
            tipo_isolacao=TipoIsolacao.PVC,
            metodo_instalacao=MetodoInstalacao.ELETRODUTO_EMBUTIDO,
            numero_condutores_carregados=NumeroCondutoresCarregados.DOIS,
            tipo_instalacao=TipoInstalacao.INTERNA,
            temperatura_ambiente_c=Decimal("30"),
            agrupamento_circuitos=0,
        )


def test_rejeita_comprimento_cru() -> None:
    with pytest.raises(DomainValidationError, match="comprimento"):
        CriteriosInstalacaoCondutor(
            material=MaterialCondutor.COBRE,
            tipo_isolacao=TipoIsolacao.PVC,
            metodo_instalacao=MetodoInstalacao.ELETRODUTO_EMBUTIDO,
            numero_condutores_carregados=NumeroCondutoresCarregados.DOIS,
            tipo_instalacao=TipoInstalacao.INTERNA,
            temperatura_ambiente_c=Decimal("30"),
            comprimento_m=Decimal("10"),  # type: ignore[arg-type]
        )


def test_rejeita_criterio_normativo_vazio() -> None:
    with pytest.raises(DomainValidationError, match="criterios normativos"):
        CriteriosInstalacaoCondutor(
            material=MaterialCondutor.COBRE,
            tipo_isolacao=TipoIsolacao.PVC,
            metodo_instalacao=MetodoInstalacao.ELETRODUTO_EMBUTIDO,
            numero_condutores_carregados=NumeroCondutoresCarregados.DOIS,
            tipo_instalacao=TipoInstalacao.INTERNA,
            temperatura_ambiente_c=Decimal("30"),
            criterios_normativos_aplicaveis=(" ",),
        )


@pytest.mark.parametrize("temperature", [Decimal("-50"), Decimal("100")])
def test_aceita_limites_inclusivos_de_temperatura(temperature: Decimal) -> None:
    criterios = CriteriosInstalacaoCondutor(
        material=MaterialCondutor.COBRE,
        tipo_isolacao=TipoIsolacao.PVC,
        metodo_instalacao=MetodoInstalacao.ELETRODUTO_EMBUTIDO,
        numero_condutores_carregados=NumeroCondutoresCarregados.DOIS,
        tipo_instalacao=TipoInstalacao.INTERNA,
        temperatura_ambiente_c=temperature,
    )

    assert criterios.temperatura_ambiente_c == temperature


@pytest.mark.parametrize("temperature", [Decimal("-50.1"), Decimal("100.1")])
def test_rejeita_temperatura_fora_dos_limites_inclusivos(
    temperature: Decimal,
) -> None:
    with pytest.raises(DomainValidationError, match="entre -50 e 100"):
        CriteriosInstalacaoCondutor(
            material=MaterialCondutor.COBRE,
            tipo_isolacao=TipoIsolacao.PVC,
            metodo_instalacao=MetodoInstalacao.ELETRODUTO_EMBUTIDO,
            numero_condutores_carregados=NumeroCondutoresCarregados.DOIS,
            tipo_instalacao=TipoInstalacao.INTERNA,
            temperatura_ambiente_c=temperature,
        )
