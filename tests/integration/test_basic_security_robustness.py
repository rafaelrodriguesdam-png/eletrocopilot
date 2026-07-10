"""Integration tests for basic robustness and safety boundaries."""

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from eletrocopilot.application.dto import AmbienteDTO, CargaDTO, ProjetoDTO
from eletrocopilot.application.use_cases import CriarProjetoResidencial
from eletrocopilot.domain.enums import (
    MaterialCondutor,
    MetodoInstalacao,
    NumeroCondutoresCarregados,
    TipoAmbiente,
    TipoCarga,
    TipoCircuito,
    TipoInstalacao,
    TipoIsolacao,
)
from eletrocopilot.domain.exceptions import DomainValidationError
from eletrocopilot.domain.value_objects import BitolaCondutorMM2, CorrenteA
from eletrocopilot.engineering.circuits import dividir_circuitos_residenciais
from eletrocopilot.engineering.conductors import dimensionar_condutor_preliminar
from eletrocopilot.engineering.conductors.preparation import (
    ConductorSizingPreparationResult,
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


def test_area_invalida_e_rejeitada_no_dto() -> None:
    with pytest.raises(ValidationError):
        AmbienteDTO(
            nome="Sala",
            tipo=TipoAmbiente.SALA,
            area_m2=Decimal("0"),
        )


def test_potencia_invalida_e_rejeitada_no_dto() -> None:
    with pytest.raises(ValidationError):
        CargaDTO(
            nome="Carga invalida",
            tipo=TipoCarga.TUE,
            potencia_va=Decimal("0"),
        )


def test_tensao_ausente_bloqueia_calculo_de_corrente() -> None:
    dto = ProjetoDTO(
        nome="Sem tensao",
        ambientes=[
            AmbienteDTO(
                nome="Sala",
                tipo=TipoAmbiente.SALA,
                area_m2=Decimal("10"),
                perimetro_m=Decimal("12"),
            )
        ],
    )
    projeto = CriarProjetoResidencial().executar(dto)
    divisao = dividir_circuitos_residenciais(projeto)

    with pytest.raises(EngineeringCalculationError, match="tensao insuficiente"):
        calcular_correntes_divisao_circuitos(divisao)


def test_carga_sem_classificacao_segura_bloqueia_divisao_de_circuitos() -> None:
    dto = ProjetoDTO(
        nome="Carga insegura",
        tensao_padrao_v=Decimal("127"),
        ambientes=[
            AmbienteDTO(
                nome="Area tecnica",
                tipo=TipoAmbiente.OUTRO,
                area_m2=Decimal("8"),
                perimetro_m=Decimal("10"),
                cargas=[
                    CargaDTO(
                        nome="Carga sem politica",
                        tipo=TipoCarga.OUTRA,
                        potencia_va=Decimal("100"),
                    )
                ],
            )
        ],
    )
    projeto = CriarProjetoResidencial().executar(dto)

    with pytest.raises(EngineeringCalculationError, match="sem politica"):
        dividir_circuitos_residenciais(projeto)


def test_politica_de_condutor_sem_metadados_e_rejeitada() -> None:
    with pytest.raises(DomainValidationError, match="exige metadados"):
        ConductorSizingParameterSet(
            criterios_suportados=(_criterion(),),
            secoes_normalizadas=(BitolaCondutorMM2(Decimal("1.5")),),
        )


def test_politica_demonstrativa_nao_roda_como_profissional(
    conductor_preparation: ConductorSizingPreparationResult,
) -> None:
    policy = ResidentialConductorPreliminarySizingPolicy(
        reference=CONDUCTOR_PRELIMINARY_SIZING,
        dados_oficiais_parametrizados=False,
        limitacoes=("Dados demonstrativos sem validade profissional.",),
        parametros_condutor=_demonstrative_parameters(),
    )

    with pytest.raises(EngineeringCalculationError, match="dados demonstrativos"):
        dimensionar_condutor_preliminar(conductor_preparation, policy=policy)

    result = dimensionar_condutor_preliminar(
        conductor_preparation,
        policy=policy,
        permitir_dados_demonstrativos=True,
    )
    assert result.secao_preliminar == BitolaCondutorMM2(Decimal("1.5"))
    assert not hasattr(result, "disjuntor")
    assert not hasattr(result, "queda_tensao")


@pytest.fixture
def conductor_preparation() -> ConductorSizingPreparationResult:
    dto = ProjetoDTO(
        nome="Preparacao segura",
        tensao_padrao_v=Decimal("127"),
        ambientes=[
            AmbienteDTO(
                nome="Sala",
                tipo=TipoAmbiente.SALA,
                area_m2=Decimal("10"),
                perimetro_m=Decimal("12"),
            )
        ],
    )
    projeto = CriarProjetoResidencial().executar(dto)
    divisao = dividir_circuitos_residenciais(projeto)
    corrente = calcular_correntes_divisao_circuitos(divisao).circuitos[0]

    from eletrocopilot.domain.entities import CriteriosInstalacaoCondutor
    from eletrocopilot.engineering.conductors import preparar_dimensionamento_condutor

    criterios = CriteriosInstalacaoCondutor(
        material=MaterialCondutor.COBRE,
        tipo_isolacao=TipoIsolacao.PVC,
        metodo_instalacao=MetodoInstalacao.ELETRODUTO_EMBUTIDO,
        numero_condutores_carregados=NumeroCondutoresCarregados.DOIS,
        tipo_instalacao=TipoInstalacao.INTERNA,
        temperatura_ambiente_c=Decimal("30"),
    )
    return preparar_dimensionamento_condutor(corrente, criterios)


def _criterion() -> SupportedConductorCriterion:
    return SupportedConductorCriterion(
        tipo_circuito=TipoCircuito.ILUMINACAO,
        material=MaterialCondutor.COBRE,
        tipo_isolacao=TipoIsolacao.PVC,
        metodo_instalacao=MetodoInstalacao.ELETRODUTO_EMBUTIDO,
        numero_condutores_carregados=NumeroCondutoresCarregados.DOIS,
        tipo_instalacao=TipoInstalacao.INTERNA,
    )


def _demonstrative_parameters() -> ConductorSizingParameterSet:
    return carregar_parametros_condutores(
        metadata=ConductorParameterSetMetadata(
            tipo=ConductorParameterDataKind.DEMONSTRATIVO,
            fonte=DEMO_SOURCE,
            edicao_normativa="EDICAO_DE_TESTE_SEM_VALIDADE",
            data_parametrizacao=date(2026, 7, 9),
            responsavel_parametrizacao="Teste automatizado",
        ),
        criterios_suportados=(_criterion(),),
        secoes_normalizadas=(BitolaCondutorMM2(Decimal("1.5")),),
        tabela_capacidade=(
            ConductorAmpacityRow(
                material=MaterialCondutor.COBRE,
                tipo_isolacao=TipoIsolacao.PVC,
                metodo_instalacao=MetodoInstalacao.ELETRODUTO_EMBUTIDO,
                numero_condutores_carregados=NumeroCondutoresCarregados.DOIS,
                tipo_instalacao=TipoInstalacao.INTERNA,
                secao=BitolaCondutorMM2(Decimal("1.5")),
                capacidade_corrente=CorrenteA(Decimal("20")),
                fonte_dados=DEMO_SOURCE,
                dados_profissionais=False,
            ),
        ),
        secoes_minimas=(
            MinimumConductorSectionRule(
                tipo_circuito=TipoCircuito.ILUMINACAO,
                material=MaterialCondutor.COBRE,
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
