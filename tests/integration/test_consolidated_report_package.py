"""Integration tests for consolidated report packages."""

from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal

import pytest

from eletrocopilot.application.dto import AmbienteDTO, CargaDTO, ProjetoDTO
from eletrocopilot.application.use_cases import CriarProjetoResidencial
from eletrocopilot.domain.entities import CriteriosInstalacaoCondutor
from eletrocopilot.domain.enums import (
    MaterialCondutor,
    MetodoInstalacao,
    NumeroCondutoresCarregados,
    TipoAmbiente,
    TipoCarga,
    TipoInstalacao,
    TipoIsolacao,
)
from eletrocopilot.engineering.circuits import dividir_circuitos_residenciais
from eletrocopilot.engineering.conductors import (
    dimensionar_condutor_preliminar,
    preparar_dimensionamento_condutor,
)
from eletrocopilot.engineering.currents import calcular_correntes_divisao_circuitos
from eletrocopilot.engineering.exceptions import EngineeringCalculationError
from eletrocopilot.engineering.load_forecast import calcular_previsao_carga_projeto
from eletrocopilot.engineering.materials import gerar_lista_materiais_inicial
from eletrocopilot.engineering.memorial.initial import (
    gerar_memorial_calculo_inicial,
    registrar_bloqueio_dimensionamento_condutor,
)
from eletrocopilot.engineering.reports import (
    InitialReportPackage,
    gerar_pacote_relatorios_inicial,
)
from eletrocopilot.infrastructure.reports import renderizar_pacote_relatorios_markdown
from eletrocopilot.standards.nbr5410.version import POLICY_VERSION

FIXED_GENERATED_AT = datetime(2026, 7, 10, 12, 0, tzinfo=UTC)


@dataclass(frozen=True, slots=True)
class ReportPackageScenario:
    pacote: InitialReportPackage
    markdown: str


@pytest.fixture
def report_package_scenario() -> ReportPackageScenario:
    dto = ProjetoDTO(
        nome="Casa Relatorios",
        tensao_padrao_v=Decimal("127"),
        ambientes=[
            AmbienteDTO(
                nome="Sala",
                tipo=TipoAmbiente.SALA,
                area_m2=Decimal("12"),
                perimetro_m=Decimal("14"),
            ),
            AmbienteDTO(
                nome="Cozinha",
                tipo=TipoAmbiente.COZINHA,
                area_m2=Decimal("9"),
                perimetro_m=Decimal("12"),
                cargas=[
                    CargaDTO(
                        nome="Forno eletrico",
                        tipo=TipoCarga.TUE,
                        potencia_va=Decimal("2200"),
                        quantidade=1,
                        tensao_v=Decimal("220"),
                    )
                ],
            ),
        ],
    )
    projeto = CriarProjetoResidencial().executar(dto)
    previsao = calcular_previsao_carga_projeto(projeto)
    divisao = dividir_circuitos_residenciais(projeto)
    correntes = calcular_correntes_divisao_circuitos(divisao)
    criterios = CriteriosInstalacaoCondutor(
        material=MaterialCondutor.COBRE,
        tipo_isolacao=TipoIsolacao.PVC,
        metodo_instalacao=MetodoInstalacao.ELETRODUTO_EMBUTIDO,
        numero_condutores_carregados=NumeroCondutoresCarregados.DOIS,
        tipo_instalacao=TipoInstalacao.INTERNA,
        temperatura_ambiente_c=Decimal("30"),
    )
    preparacoes = tuple(
        preparar_dimensionamento_condutor(corrente, criterios)
        for corrente in correntes.circuitos
    )
    statuses = []
    for preparacao in preparacoes:
        with pytest.raises(EngineeringCalculationError) as exc_info:
            dimensionar_condutor_preliminar(preparacao)
        statuses.append(
            registrar_bloqueio_dimensionamento_condutor(
                preparacao,
                exc_info.value,
            )
        )
    memorial = gerar_memorial_calculo_inicial(
        projeto=projeto,
        previsao_carga=previsao,
        divisao_circuitos=divisao,
        correntes_circuitos=correntes,
        preparacoes_condutores=preparacoes,
        status_dimensionamento_condutores=tuple(statuses),
    )
    lista_materiais = gerar_lista_materiais_inicial(
        projeto=projeto,
        previsao_carga=previsao,
        divisao_circuitos=divisao,
        correntes_circuitos=correntes,
        status_dimensionamento_condutores=tuple(statuses),
    )
    pacote = gerar_pacote_relatorios_inicial(
        memorial_calculo=memorial,
        lista_materiais=lista_materiais,
        gerado_em=FIXED_GENERATED_AT,
    )
    return ReportPackageScenario(
        pacote=pacote,
        markdown=renderizar_pacote_relatorios_markdown(pacote),
    )


def test_pacote_e_criado_com_memorial_e_lista(
    report_package_scenario: ReportPackageScenario,
) -> None:
    pacote = report_package_scenario.pacote

    assert pacote.projeto.nome == "Casa Relatorios"
    assert pacote.memorial_calculo.projeto.id == pacote.projeto.id
    assert pacote.lista_materiais.projeto.id == pacote.projeto.id
    assert pacote.gerado_em == FIXED_GENERATED_AT


def test_pacote_contem_norma_base(
    report_package_scenario: ReportPackageScenario,
) -> None:
    norma = report_package_scenario.pacote.norma_base

    assert norma.norma == "ABNT NBR 5410"
    assert norma.edicao == 2004
    assert norma.versao_corrigida == 2008
    assert "nao representa implementacao completa" in norma.limitacao


def test_pacote_contem_versao_da_politica_interna(
    report_package_scenario: ReportPackageScenario,
) -> None:
    assert report_package_scenario.pacote.versao_politica_interna == POLICY_VERSION


def test_pacote_contem_avisos_e_limitacoes(
    report_package_scenario: ReportPackageScenario,
) -> None:
    pacote = report_package_scenario.pacote

    assert any("copiloto tecnico" in aviso for aviso in pacote.avisos_responsabilidade)
    assert any("Lista preliminar" in aviso for aviso in pacote.avisos_responsabilidade)
    assert any("PDF nao foi implementado" in item for item in pacote.limitacoes_mvp)
    assert any(
        "queda de tensao nao foram implementados" in item
        for item in pacote.limitacoes_mvp
    )


def test_pacote_contem_referencias_internas(
    report_package_scenario: ReportPackageScenario,
) -> None:
    referencias = report_package_scenario.pacote.referencias_internas

    assert referencias
    assert any(
        reference.codigo == "ECOP-CIRCUIT-APPARENT-CURRENT" for reference in referencias
    )


def test_pacote_contem_status_de_bloqueios(
    report_package_scenario: ReportPackageScenario,
) -> None:
    bloqueios = report_package_scenario.pacote.status_bloqueios

    assert len(bloqueios) == 3
    assert all(status.tipo == "condutor" for status in bloqueios)
    assert all(status.status == "bloqueado" for status in bloqueios)
    assert all(
        status.motivo == "ausencia_dados_oficiais_licenciados" for status in bloqueios
    )


def test_markdown_consolidado_contem_memorial_e_lista(
    report_package_scenario: ReportPackageScenario,
) -> None:
    markdown = report_package_scenario.markdown

    assert markdown.startswith("# Pacote Consolidado de Relatorios")
    assert "## Norma e Politica Interna" in markdown
    assert "## Status de Bloqueios" in markdown
    assert "## Memorial de Calculo Inicial" in markdown
    assert "## Lista de Materiais Inicial" in markdown
    assert "### Calculation Ledger" in markdown
    assert "### Itens Preliminares" in markdown
    assert "Forno eletrico" in markdown
    assert FIXED_GENERATED_AT.isoformat() in markdown


def test_pacote_nao_gera_pdf_ou_acessa_camadas_proibidas(
    report_package_scenario: ReportPackageScenario,
) -> None:
    pacote = report_package_scenario.pacote
    markdown = report_package_scenario.markdown

    assert isinstance(markdown, str)
    assert "PDF nao foi implementado" in markdown
    assert "IA nao executa calculos" in markdown
    assert "Banco de dados e interface nao sao acessados" in markdown
    assert not hasattr(pacote, "pdf")
    assert not hasattr(pacote, "ia")
    assert not hasattr(pacote, "banco")
    assert not hasattr(pacote, "interface")
    assert not hasattr(pacote, "disjuntor")
    assert not hasattr(pacote, "queda_tensao")
    assert not hasattr(pacote, "cabos_finais")
