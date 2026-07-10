"""Tests for conductor parameter structures."""

from datetime import date
from decimal import Decimal

import pytest

from eletrocopilot.domain.enums import (
    MaterialCondutor,
    MetodoInstalacao,
    NumeroCondutoresCarregados,
    TipoCircuito,
    TipoInstalacao,
    TipoIsolacao,
)
from eletrocopilot.domain.exceptions import DomainValidationError
from eletrocopilot.domain.value_objects import BitolaCondutorMM2, CorrenteA
from eletrocopilot.standards.nbr5410.conductors import (
    EMPTY_CONDUCTOR_SIZING_PARAMETER_SET,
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
from eletrocopilot.standards.nbr5410.references import (
    CONDUCTOR_PARAMETERIZATION_GOVERNANCE,
    CONDUCTOR_PRELIMINARY_SIZING,
    INTERNAL_REFERENCES,
)
from eletrocopilot.standards.nbr5410.residential import (
    ResidentialConductorPreliminarySizingPolicy,
)

DEMO_SOURCE = "POLITICA_DE_TESTE_NAO_PROFISSIONAL"


def _row(section: str = "1.5") -> ConductorAmpacityRow:
    return ConductorAmpacityRow(
        material=MaterialCondutor.COBRE,
        tipo_isolacao=TipoIsolacao.PVC,
        metodo_instalacao=MetodoInstalacao.ELETRODUTO_EMBUTIDO,
        numero_condutores_carregados=NumeroCondutoresCarregados.DOIS,
        tipo_instalacao=TipoInstalacao.INTERNA,
        secao=BitolaCondutorMM2(Decimal(section)),
        capacidade_corrente=CorrenteA(Decimal("10")),
        fonte_dados=DEMO_SOURCE,
        dados_profissionais=False,
    )


def _demo_metadata() -> ConductorParameterSetMetadata:
    return ConductorParameterSetMetadata(
        tipo=ConductorParameterDataKind.DEMONSTRATIVO,
        fonte=DEMO_SOURCE,
        edicao_normativa="EDICAO_DE_TESTE_SEM_VALIDADE",
        data_parametrizacao=date(2026, 7, 9),
        responsavel_parametrizacao="Teste automatizado",
    )


def _official_metadata(
    source: str = "FONTE_OFICIAL_LICENCIADA_DE_TESTE",
) -> ConductorParameterSetMetadata:
    return ConductorParameterSetMetadata(
        tipo=ConductorParameterDataKind.OFICIAL_LICENCIADO,
        fonte=source,
        edicao_normativa="EDICAO_OFICIAL_DE_TESTE",
        data_parametrizacao=date(2026, 7, 9),
        responsavel_parametrizacao="Responsavel tecnico de teste",
    )


def _criterion() -> SupportedConductorCriterion:
    return SupportedConductorCriterion(
        tipo_circuito=TipoCircuito.ILUMINACAO,
        material=MaterialCondutor.COBRE,
        tipo_isolacao=TipoIsolacao.PVC,
        metodo_instalacao=MetodoInstalacao.ELETRODUTO_EMBUTIDO,
        numero_condutores_carregados=NumeroCondutoresCarregados.DOIS,
        tipo_instalacao=TipoInstalacao.INTERNA,
    )


def _minimum_rule() -> MinimumConductorSectionRule:
    return MinimumConductorSectionRule(
        tipo_circuito=TipoCircuito.ILUMINACAO,
        material=MaterialCondutor.COBRE,
        secao_minima=BitolaCondutorMM2(Decimal("1.5")),
        fonte_dados=DEMO_SOURCE,
        dados_profissionais=False,
    )


def _temperature_factor(factor: str = "1") -> TemperatureCorrectionFactor:
    return TemperatureCorrectionFactor(
        tipo_isolacao=TipoIsolacao.PVC,
        temperatura_ambiente_c=Decimal("30"),
        fator=Decimal(factor),
        fonte_dados=DEMO_SOURCE,
        dados_profissionais=False,
    )


def _grouping_factor(factor: str = "1") -> GroupingCorrectionFactor:
    return GroupingCorrectionFactor(
        numero_circuitos_agrupados=1,
        fator=Decimal(factor),
        fonte_dados=DEMO_SOURCE,
        dados_profissionais=False,
    )


def _method_mapping(code: str = "METODO_DE_TESTE") -> InstallationMethodMapping:
    return InstallationMethodMapping(
        metodo_instalacao=MetodoInstalacao.ELETRODUTO_EMBUTIDO,
        tipo_instalacao=TipoInstalacao.INTERNA,
        codigo_metodo_referencia=code,
        fonte_dados=DEMO_SOURCE,
        dados_profissionais=False,
    )


def _complete_demo_parameters() -> ConductorSizingParameterSet:
    return carregar_parametros_condutores(
        metadata=_demo_metadata(),
        criterios_suportados=(_criterion(),),
        secoes_normalizadas=(BitolaCondutorMM2(Decimal("1.5")),),
        tabela_capacidade=(_row(),),
        secoes_minimas=(_minimum_rule(),),
        fatores_temperatura=(_temperature_factor(),),
        fatores_agrupamento=(_grouping_factor(),),
        mapeamentos_metodo_instalacao=(_method_mapping(),),
    )


def test_parametrizacao_vazia_declara_grupos_ausentes() -> None:
    missing = EMPTY_CONDUCTOR_SIZING_PARAMETER_SET.missing_required_parameter_groups()

    assert "metadados" in missing
    assert "criterios suportados" in missing
    assert "tabela de capacidade de conducao" in missing
    assert EMPTY_CONDUCTOR_SIZING_PARAMETER_SET.has_complete_structure() is False
    assert EMPTY_CONDUCTOR_SIZING_PARAMETER_SET.has_only_professional_data() is False


def test_parametrizacao_demonstrativa_completa_nao_e_profissional() -> None:
    parameters = _complete_demo_parameters()

    assert parameters.has_complete_structure() is True
    assert parameters.has_only_professional_data() is False
    assert parameters.is_demonstrative() is True
    assert parameters.allows_professional_use() is False


def test_parametrizacao_com_dados_exige_metadados() -> None:
    with pytest.raises(DomainValidationError, match="exige metadados"):
        ConductorSizingParameterSet(
            criterios_suportados=(_criterion(),),
            secoes_normalizadas=(BitolaCondutorMM2(Decimal("1.5")),),
        )


def test_conjunto_oficial_sem_fonte_e_rejeitado() -> None:
    with pytest.raises(DomainValidationError, match="fonte nao pode ser vazio"):
        _official_metadata(source=" ")


def test_rejeita_secoes_normalizadas_duplicadas() -> None:
    with pytest.raises(DomainValidationError, match="duplicadas"):
        ConductorSizingParameterSet(
            secoes_normalizadas=(
                BitolaCondutorMM2(Decimal("1.5")),
                BitolaCondutorMM2(Decimal("1.5")),
            ),
        )


def test_rejeita_secao_de_tabela_fora_do_catalogo() -> None:
    with pytest.raises(DomainValidationError, match="catalogo"):
        ConductorSizingParameterSet(
            metadata=_demo_metadata(),
            secoes_normalizadas=(BitolaCondutorMM2(Decimal("1.5")),),
            tabela_capacidade=(_row(section="2.5"),),
        )


def test_rejeita_tabela_sem_linha_para_criterio_suportado() -> None:
    with pytest.raises(DomainValidationError, match="tabela_capacidade incompleta"):
        ConductorSizingParameterSet(
            metadata=_demo_metadata(),
            criterios_suportados=(_criterion(),),
            secoes_normalizadas=(BitolaCondutorMM2(Decimal("1.5")),),
            secoes_minimas=(_minimum_rule(),),
            fatores_temperatura=(_temperature_factor(),),
            fatores_agrupamento=(_grouping_factor(),),
            mapeamentos_metodo_instalacao=(_method_mapping(),),
        )


def test_rejeita_fator_de_temperatura_invalido() -> None:
    with pytest.raises(DomainValidationError, match="maior que zero"):
        _temperature_factor(factor="0")


def test_rejeita_fator_de_agrupamento_invalido() -> None:
    with pytest.raises(DomainValidationError, match="maior que zero"):
        _grouping_factor(factor="-1")


def test_rejeita_mapeamento_de_metodo_sem_codigo() -> None:
    with pytest.raises(DomainValidationError, match="nao pode ser vazio"):
        _method_mapping(code=" ")


def test_politica_oficial_incompleta_e_rejeitada() -> None:
    with pytest.raises(DomainValidationError, match="incompleta"):
        ResidentialConductorPreliminarySizingPolicy(
            reference=CONDUCTOR_PRELIMINARY_SIZING,
            dados_oficiais_parametrizados=True,
            limitacoes=("Teste estrutural.",),
            parametros_condutor=ConductorSizingParameterSet(
                metadata=_official_metadata(),
            ),
        )


def test_politica_oficial_com_dados_demonstrativos_e_rejeitada() -> None:
    with pytest.raises(DomainValidationError, match="validade profissional"):
        ResidentialConductorPreliminarySizingPolicy(
            reference=CONDUCTOR_PRELIMINARY_SIZING,
            dados_oficiais_parametrizados=True,
            limitacoes=("Teste estrutural.",),
            parametros_condutor=_complete_demo_parameters(),
        )


def test_politica_demonstrativa_completa_nao_parece_oficial() -> None:
    policy = ResidentialConductorPreliminarySizingPolicy(
        reference=CONDUCTOR_PRELIMINARY_SIZING,
        dados_oficiais_parametrizados=False,
        limitacoes=("Dados demonstrativos sem validade profissional.",),
        parametros_condutor=_complete_demo_parameters(),
    )

    assert policy.linhas_capacidade == (_row(),)
    assert policy.parametros_condutor.has_only_professional_data() is False
    assert policy.parametros_condutor.allows_professional_use() is False


def test_referencia_interna_de_governanca_foi_registrada() -> None:
    assert CONDUCTOR_PARAMETERIZATION_GOVERNANCE in INTERNAL_REFERENCES
    assert CONDUCTOR_PARAMETERIZATION_GOVERNANCE.fonte == "EletroCopilot"
