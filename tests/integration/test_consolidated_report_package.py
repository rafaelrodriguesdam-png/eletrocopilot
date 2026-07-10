"""Integration tests for consolidated report packages."""

from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path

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
SNAPSHOT_PATH = (
    Path(__file__).resolve().parents[1] / "snapshots" / "consolidated_report_simple.md"
)


@dataclass(frozen=True, slots=True)
class ReportPackageScenario:
    pacote: InitialReportPackage
    markdown: str


@pytest.fixture
def consolidated_report_snapshot() -> str:
    return SNAPSHOT_PATH.read_text(encoding="utf-8")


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


def test_markdown_consolidado_corresponde_ao_snapshot_esperado(
    report_package_scenario: ReportPackageScenario,
    consolidated_report_snapshot: str,
) -> None:
    assert report_package_scenario.markdown == consolidated_report_snapshot


@pytest.mark.parametrize(
    "expected",
    (
        "# Pacote Consolidado de Relatórios",
        "## Memorial de Cálculo Inicial",
        "## Lista de Materiais Inicial",
        "## Norma e Política Interna",
        "## Avisos de Responsabilidade",
        "## Limitações do MVP",
        "## Referências Internas",
        "## Status de Bloqueios",
        "ABNT NBR 5410",
        "EletroCopilot NBR5410 residencial MVP v0.9",
        "Condutores seguem bloqueados sem dados oficiais/licenciados.",
        "ECOP-CIRCUIT-APPARENT-CURRENT",
        "Ausência de dados oficiais/licenciados parametrizados",
        "PDF não foi implementado.",
        "IA não executa cálculos de engenharia.",
        "Banco de dados e interface não são acessados por este pacote.",
        "Disjuntores e queda de tensão não foram implementados.",
    ),
)
def test_snapshot_consolidado_contem_contrato_essencial(
    consolidated_report_snapshot: str,
    expected: str,
) -> None:
    assert expected in consolidated_report_snapshot


def test_snapshot_consolidado_nao_afirma_conformidade_completa(
    consolidated_report_snapshot: str,
) -> None:
    snapshot = consolidated_report_snapshot.lower()
    forbidden_claims = (
        "esta em conformidade completa",
        "garante conformidade completa",
        "conformidade integral garantida",
        "implementa integralmente a nbr 5410",
    )

    assert all(claim not in snapshot for claim in forbidden_claims)


def test_snapshot_consolidado_nao_declara_camadas_como_implementadas(
    consolidated_report_snapshot: str,
) -> None:
    snapshot = consolidated_report_snapshot.lower()
    forbidden_claims = (
        "pdf implementado",
        "pdf gerado",
        "geracao de pdf concluida",
        "ia implementada",
        "ia executa calculos de engenharia automaticamente",
        "banco de dados implementado",
        "interface implementada",
        "interface nao foi implementada",
        "interface não foi implementada",
        "interface nao foram implementados",
        "interface não foram implementados",
        "dimensionamento definitivo de disjuntores",
        "queda de tensao implementada",
        "calculo de queda de tensao implementado",
        "dr implementado",
        "dps implementado",
        "eletrodutos dimensionados",
        "selecao final de cabos implementada",
    )

    assert all(claim not in snapshot for claim in forbidden_claims)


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

    assert markdown.startswith("# Pacote Consolidado de Relatórios")
    assert "## Norma e Política Interna" in markdown
    assert "## Status de Bloqueios" in markdown
    assert "## Memorial de Cálculo Inicial" in markdown
    assert "## Lista de Materiais Inicial" in markdown
    assert "### Rastreabilidade dos Cálculos" in markdown
    assert "### Itens Preliminares" in markdown
    assert "Forno eletrico" in markdown
    assert FIXED_GENERATED_AT.isoformat() in markdown


def test_pacote_nao_gera_pdf_ou_acessa_camadas_proibidas(
    report_package_scenario: ReportPackageScenario,
) -> None:
    pacote = report_package_scenario.pacote
    markdown = report_package_scenario.markdown

    assert isinstance(markdown, str)
    assert "PDF não foi implementado" in markdown
    assert "IA não executa cálculos" in markdown
    assert "Banco de dados e interface não são acessados" in markdown
    assert not hasattr(pacote, "pdf")
    assert not hasattr(pacote, "ia")
    assert not hasattr(pacote, "banco")
    assert not hasattr(pacote, "interface")
    assert not hasattr(pacote, "disjuntor")
    assert not hasattr(pacote, "queda_tensao")
    assert not hasattr(pacote, "cabos_finais")


def test_markdown_consolidado_nao_exibe_identificadores_crus(
    report_package_scenario: ReportPackageScenario,
) -> None:
    markdown = report_package_scenario.markdown

    forbidden_fragments = (
        "motivo=ausencia_dados_oficiais_licenciados",
        "tipo=condutor",
        "origem_tensao=projeto",
        "metodo=eletroduto_embutido",
        "corrente=2.047244094488188976377952756 A",
    )
    assert all(fragment not in markdown for fragment in forbidden_fragments)
