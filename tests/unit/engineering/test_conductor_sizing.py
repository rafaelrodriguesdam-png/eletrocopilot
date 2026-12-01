"""Tests for preliminary conductor sizing."""

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import cast

import pytest

from eletrocopilot.domain.entities import Ambiente, CriteriosInstalacaoCondutor, Projeto
from eletrocopilot.domain.enums import (
    MaterialCondutor,
    MetodoInstalacao,
    NumeroCondutoresCarregados,
    TipoAmbiente,
    TipoCircuito,
    TipoInstalacao,
    TipoIsolacao,
)
from eletrocopilot.domain.value_objects import (
    AreaM2,
    BitolaCondutorMM2,
    CorrenteA,
    PerimetroM,
    TensaoV,
)
from eletrocopilot.engineering.circuits import dividir_circuitos_residenciais
from eletrocopilot.engineering.conductors import (
    ConductorSizingPreparationResult,
    dimensionar_condutor_preliminar,
    preparar_dimensionamento_condutor,
)
from eletrocopilot.engineering.currents import calcular_correntes_divisao_circuitos
from eletrocopilot.engineering.exceptions import EngineeringCalculationError
from eletrocopilot.standards.nbr5410.conductors import (
    ConductorAmpacityRow,
    ConductorParameterDataKind,
    ConductorParameterSetMetadata,
    ConductorSizingParameterSet,
    GroupingCorrectionFactor,
    InstallationMethodMapping,
    MinimumConductorSectionRule,
    SupportedConductorCriterion,
    TemperatureCorrectionFactor,
    carregar_parametros_condutores,
)
from eletrocopilot.standards.nbr5410.references import CONDUCTOR_PRELIMINARY_SIZING
from eletrocopilot.standards.nbr5410.residential import (
    ResidentialConductorPreliminarySizingPolicy,
)

DEMO_SOURCE = "POLITICA_DE_TESTE_NAO_PROFISSIONAL"


def _criterios() -> CriteriosInstalacaoCondutor:
    return CriteriosInstalacaoCondutor(
        material=MaterialCondutor.COBRE,
        tipo_isolacao=TipoIsolacao.PVC,
        metodo_instalacao=MetodoInstalacao.ELETRODUTO_EMBUTIDO,
        numero_condutores_carregados=NumeroCondutoresCarregados.DOIS,
        tipo_instalacao=TipoInstalacao.INTERNA,
        temperatura_ambiente_c=Decimal("30"),
    )


def _preparacao() -> ConductorSizingPreparationResult:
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
    corrente = calcular_correntes_divisao_circuitos(divisao).circuitos[0]
    return preparar_dimensionamento_condutor(corrente, _criterios())


def _demo_rows() -> tuple[ConductorAmpacityRow, ...]:
    return (
        ConductorAmpacityRow(
            material=MaterialCondutor.COBRE,
            tipo_isolacao=TipoIsolacao.PVC,
            metodo_instalacao=MetodoInstalacao.ELETRODUTO_EMBUTIDO,
            numero_condutores_carregados=NumeroCondutoresCarregados.DOIS,
            tipo_instalacao=TipoInstalacao.INTERNA,
            secao=BitolaCondutorMM2(Decimal("1.5")),
            capacidade_corrente=CorrenteA(Decimal("10")),
            fonte_dados=DEMO_SOURCE,
            dados_profissionais=False,
        ),
        ConductorAmpacityRow(
            material=MaterialCondutor.COBRE,
            tipo_isolacao=TipoIsolacao.PVC,
            metodo_instalacao=MetodoInstalacao.ELETRODUTO_EMBUTIDO,
            numero_condutores_carregados=NumeroCondutoresCarregados.DOIS,
            tipo_instalacao=TipoInstalacao.INTERNA,
            secao=BitolaCondutorMM2(Decimal("2.5")),
            capacidade_corrente=CorrenteA(Decimal("20")),
            fonte_dados=DEMO_SOURCE,
            dados_profissionais=False,
        ),
    )


def _demo_metadata() -> ConductorParameterSetMetadata:
    return ConductorParameterSetMetadata(
        tipo=ConductorParameterDataKind.DEMONSTRATIVO,
        fonte=DEMO_SOURCE,
        edicao_normativa="EDICAO_DE_TESTE_SEM_VALIDADE",
        data_parametrizacao=date(2026, 7, 9),
        responsavel_parametrizacao="Teste automatizado",
    )


def _demo_criterion() -> SupportedConductorCriterion:
    return SupportedConductorCriterion(
        tipo_circuito=TipoCircuito.ILUMINACAO,
        material=MaterialCondutor.COBRE,
        tipo_isolacao=TipoIsolacao.PVC,
        metodo_instalacao=MetodoInstalacao.ELETRODUTO_EMBUTIDO,
        numero_condutores_carregados=NumeroCondutoresCarregados.DOIS,
        tipo_instalacao=TipoInstalacao.INTERNA,
    )


def _aluminum_criterion() -> SupportedConductorCriterion:
    return SupportedConductorCriterion(
        tipo_circuito=TipoCircuito.ILUMINACAO,
        material=MaterialCondutor.ALUMINIO,
        tipo_isolacao=TipoIsolacao.PVC,
        metodo_instalacao=MetodoInstalacao.ELETRODUTO_EMBUTIDO,
        numero_condutores_carregados=NumeroCondutoresCarregados.DOIS,
        tipo_instalacao=TipoInstalacao.INTERNA,
    )


def _demo_parameters(
    rows: tuple[ConductorAmpacityRow, ...] | None = None,
    criterios_suportados: tuple[SupportedConductorCriterion, ...] | None = None,
    material_secao_minima: MaterialCondutor = MaterialCondutor.COBRE,
) -> ConductorSizingParameterSet:
    return carregar_parametros_condutores(
        metadata=_demo_metadata(),
        criterios_suportados=criterios_suportados or (_demo_criterion(),),
        secoes_normalizadas=(
            BitolaCondutorMM2(Decimal("1.5")),
            BitolaCondutorMM2(Decimal("2.5")),
        ),
        tabela_capacidade=rows or _demo_rows(),
        secoes_minimas=(
            MinimumConductorSectionRule(
                tipo_circuito=TipoCircuito.ILUMINACAO,
                material=material_secao_minima,
                secao_minima=BitolaCondutorMM2(Decimal("1.5")),
                fonte_dados=DEMO_SOURCE,
                dados_profissionais=False,
            ),
        ),
        fatores_temperatura=(
            TemperatureCorrectionFactor(
                tipo_isolacao=TipoIsolacao.PVC,
                temperatura_ambiente_c=Decimal("30"),
                fator=Decimal("1"),
                fonte_dados=DEMO_SOURCE,
                dados_profissionais=False,
            ),
        ),
        fatores_agrupamento=(
            GroupingCorrectionFactor(
                numero_circuitos_agrupados=1,
                fator=Decimal("1"),
                fonte_dados=DEMO_SOURCE,
                dados_profissionais=False,
            ),
        ),
        mapeamentos_metodo_instalacao=(
            InstallationMethodMapping(
                metodo_instalacao=MetodoInstalacao.ELETRODUTO_EMBUTIDO,
                tipo_instalacao=TipoInstalacao.INTERNA,
                codigo_metodo_referencia="METODO_DE_TESTE",
                fonte_dados=DEMO_SOURCE,
                dados_profissionais=False,
            ),
        ),
    )


def _demo_policy() -> ResidentialConductorPreliminarySizingPolicy:
    return ResidentialConductorPreliminarySizingPolicy(
        reference=CONDUCTOR_PRELIMINARY_SIZING,
        dados_oficiais_parametrizados=False,
        limitacoes=(
            "Dados demonstrativos sem validade profissional.",
            "Sem queda de tensao.",
            "Sem coordenacao com disjuntor.",
        ),
        parametros_condutor=_demo_parameters(),
    )


def _demo_policy_with_rows(
    rows: tuple[ConductorAmpacityRow, ...],
    criterios_suportados: tuple[SupportedConductorCriterion, ...] | None = None,
    material_secao_minima: MaterialCondutor = MaterialCondutor.COBRE,
) -> ResidentialConductorPreliminarySizingPolicy:
    return replace(
        _demo_policy(),
        parametros_condutor=_demo_parameters(
            rows,
            criterios_suportados,
            material_secao_minima,
        ),
    )


def test_selecao_preliminar_simples_com_politica_demonstrativa() -> None:
    result = dimensionar_condutor_preliminar(
        _preparacao(),
        policy=_demo_policy(),
        permitir_dados_demonstrativos=True,
    )

    assert result.secao_preliminar == BitolaCondutorMM2(Decimal("1.5"))
    assert result.linha_capacidade.capacidade_corrente == CorrenteA(Decimal("10"))
    assert "Dados demonstrativos" in result.limitacoes_aplicaveis[0]


def test_politica_padrao_sem_tabela_oficial_bloqueia_selecao() -> None:
    with pytest.raises(EngineeringCalculationError, match="não possui tabela"):
        dimensionar_condutor_preliminar(_preparacao())


def test_politica_demonstrativa_exige_permissao_explicita() -> None:
    with pytest.raises(EngineeringCalculationError, match="dados demonstrativos"):
        dimensionar_condutor_preliminar(_preparacao(), policy=_demo_policy())


def test_parametrizacao_incompleta_bloqueia_selecao() -> None:
    incomplete_policy = replace(
        _demo_policy(),
        parametros_condutor=ConductorSizingParameterSet(
            metadata=_demo_metadata(),
            tabela_capacidade=_demo_rows(),
        ),
    )

    with pytest.raises(EngineeringCalculationError, match="incompleta"):
        dimensionar_condutor_preliminar(
            _preparacao(),
            policy=incomplete_policy,
            permitir_dados_demonstrativos=True,
        )


def test_corrente_incompativel_com_tabela_parametrizada() -> None:
    weak_policy = _demo_policy_with_rows(
        (replace(_demo_rows()[0], capacidade_corrente=CorrenteA(Decimal("0.5"))),),
    )

    with pytest.raises(EngineeringCalculationError, match="excede"):
        dimensionar_condutor_preliminar(
            _preparacao(),
            policy=weak_policy,
            permitir_dados_demonstrativos=True,
        )


def test_criterios_incompativeis_com_tabela_parametrizada() -> None:
    incompatible = _demo_policy_with_rows(
        (replace(_demo_rows()[0], material=MaterialCondutor.ALUMINIO),),
        (_aluminum_criterion(),),
        MaterialCondutor.ALUMINIO,
    )

    with pytest.raises(EngineeringCalculationError, match="compativeis"):
        dimensionar_condutor_preliminar(
            _preparacao(),
            policy=incompatible,
            permitir_dados_demonstrativos=True,
        )


def test_rejeita_preparacao_invalida() -> None:
    with pytest.raises(EngineeringCalculationError, match="ConductorSizing"):
        dimensionar_condutor_preliminar(
            cast(ConductorSizingPreparationResult, object()),
            policy=_demo_policy(),
            permitir_dados_demonstrativos=True,
        )


def test_rejeita_preparacao_com_criterios_invalidos() -> None:
    preparacao = replace(
        _preparacao(),
        criterios=cast(CriteriosInstalacaoCondutor, object()),
    )

    with pytest.raises(EngineeringCalculationError, match="CriteriosInstalacao"):
        dimensionar_condutor_preliminar(
            preparacao,
            policy=_demo_policy(),
            permitir_dados_demonstrativos=True,
        )


def test_ledger_registra_processo_de_selecao_preliminar() -> None:
    result = dimensionar_condutor_preliminar(
        _preparacao(),
        policy=_demo_policy(),
        permitir_dados_demonstrativos=True,
    )
    step = result.ledger.passos[0]

    assert step.formula is not None
    assert step.formula.expressao == "selecionar menor secao com Iz >= Ib"
    assert step.resultado is not None
    assert step.resultado.valor == Decimal("1.5")
    assert step.regras_aplicadas[0].codigo == "ECOP-CONDUCTOR-PRELIMINARY-SIZING"


def test_disjuntor_e_queda_de_tensao_nao_sao_calculados() -> None:
    result = dimensionar_condutor_preliminar(
        _preparacao(),
        policy=_demo_policy(),
        permitir_dados_demonstrativos=True,
    )

    assert not hasattr(result, "disjuntor")
    assert not hasattr(result, "queda_tensao")
    assert any("Sem queda de tensao" in item for item in result.limitacoes_aplicaveis)
    assert any("disjuntor" in item for item in result.limitacoes_aplicaveis)
