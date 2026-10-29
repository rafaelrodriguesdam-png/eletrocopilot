"""Integration tests for consolidated report packages."""

from dataclasses import dataclass, replace
from datetime import UTC, datetime, timedelta, timezone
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
        "# Relatório preliminar do projeto elétrico",
        "## 1. Identificação do projeto",
        "## 2. Resumo executivo",
        "## 3. Premissas, escopo e limitações",
        "## 6. Circuitos preliminares",
        "## 8. Situação do dimensionamento de condutores",
        "## 9. Levantamento preliminar de pontos, cargas e circuitos",
        "## 11. Apêndice de rastreabilidade",
        "ABNT NBR 5410",
        "EletroCopilot NBR5410 residencial MVP v0.13",
        (
            "Condutores seguem bloqueados sem dados oficiais/licenciados "
            "completos e validados."
        ),
        "ECOP-CIRCUIT-APPARENT-CURRENT",
        "Ausência de dados oficiais/licenciados parametrizados",
        (
            "PDF, IA, banco de dados, login e deploy não foram implementados "
            "por este relatório."
        ),
        "Seção do condutor: não dimensionada.",
        "Gerado em: 10/07/2026 às 12:00 UTC.",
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


def test_markdown_consolidado_tem_titulo_principal_unico(
    report_package_scenario: ReportPackageScenario,
) -> None:
    headings = [
        line
        for line in report_package_scenario.markdown.splitlines()
        if line.startswith("# ")
    ]

    assert headings == ["# Relatório preliminar do projeto elétrico"]


def test_markdown_consolidado_mantem_ordem_principal_das_secoes(
    report_package_scenario: ReportPackageScenario,
) -> None:
    markdown = report_package_scenario.markdown
    expected_order = (
        "## 1. Identificação do projeto",
        "## 2. Resumo executivo",
        "## 3. Premissas, escopo e limitações",
        "## 4. Ambientes e previsão de cargas",
        "## 5. Cargas específicas cadastradas",
        "## 6. Circuitos preliminares",
        "## 7. Correntes calculadas",
        "## 8. Situação do dimensionamento de condutores",
        "## 9. Levantamento preliminar de pontos, cargas e circuitos",
        "## 10. Observações técnicas",
        "## 11. Apêndice de rastreabilidade",
    )

    positions = [_section_index(markdown, section) for section in expected_order]

    assert positions == sorted(positions)


def test_markdown_consolidado_centraliza_avisos_gerais(
    report_package_scenario: ReportPackageScenario,
) -> None:
    markdown = report_package_scenario.markdown

    assert markdown.count("não substitui validação profissional") == 1
    assert markdown.count("A NBR 5410 completa não está implementada.") == 1
    assert (
        "O relatório é preliminar e não representa projeto executivo pronto."
        in markdown
    )
    assert "## 8. Situação do dimensionamento de condutores" in markdown
    assert "Seção do condutor: não dimensionada." in markdown
    assert (
        "Seleção bloqueada até que os critérios e dados normativos necessários "
        "estejam disponíveis e validados."
    ) in markdown


def test_resumo_executivo_nao_e_poluido_por_ecop_ou_ledger(
    report_package_scenario: ReportPackageScenario,
) -> None:
    summary = _section_between(
        report_package_scenario.markdown,
        "## 2. Resumo executivo",
        "## 3. Premissas, escopo e limitações",
    )

    assert "ECOP-" not in summary
    assert "Calculation Ledger" not in summary


def test_ecop_e_ledger_ficam_no_apendice_de_rastreabilidade(
    report_package_scenario: ReportPackageScenario,
) -> None:
    markdown = report_package_scenario.markdown
    appendix_title = "## 11. Apêndice de rastreabilidade"
    body = markdown[: _section_index(markdown, appendix_title)]
    appendix = markdown[_section_index(markdown, appendix_title) :]

    assert "ECOP-" not in body
    assert "ECOP-CIRCUIT-APPARENT-CURRENT" in appendix
    assert appendix.count("### Calculation Ledger") == 1
    assert markdown.count("### Calculation Ledger") == 1


def test_markdown_consolidado_nao_duplica_tabela_de_correntes(
    report_package_scenario: ReportPackageScenario,
) -> None:
    markdown = report_package_scenario.markdown

    assert "| Circuito | Potência | Tensão | Corrente |" not in markdown
    assert (
        markdown.count(
            "| Circuito | Descrição | Tipo | Ambientes ou cargas | Potência | "
            "Tensão | Corrente calculada | Situação do condutor |"
        )
        == 1
    )


def test_condutor_bloqueado_nao_recebe_unidade_mm2(
    report_package_scenario: ReportPackageScenario,
) -> None:
    markdown = report_package_scenario.markdown

    assert "Não calculada nesta fase mm2" not in markdown
    assert "Não calculada nesta fase mm²" not in markdown
    assert "Seção do condutor: não dimensionada" in markdown


def test_levantamento_nao_trata_circuitos_como_materiais_fisicos(
    report_package_scenario: ReportPackageScenario,
) -> None:
    markdown = report_package_scenario.markdown
    circuit_section = _section_between(
        markdown,
        "## 6. Circuitos preliminares",
        "## 7. Correntes calculadas",
    )
    physical_materials_section = _section_between(
        markdown,
        "### 9.4 Materiais ainda não quantificados",
        "## 10. Observações técnicas",
    )

    assert "não são materiais físicos de compra" in circuit_section
    assert "Circuito preliminar" in circuit_section
    assert "Circuito preliminar" not in physical_materials_section
    assert "Cabos com bitola final" in physical_materials_section
    assert "Disjuntores definitivos" in physical_materials_section


def test_markdown_consolidado_preserva_valores_calculados(
    report_package_scenario: ReportPackageScenario,
) -> None:
    markdown = report_package_scenario.markdown

    assert "4.660 VA" in markdown
    assert "2,05 A" in markdown
    assert "2,36 A" in markdown
    assert "14,96 A" in markdown
    assert "17,32 A" not in markdown
    assert "10,00 A" in markdown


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

    assert len(bloqueios) == 4
    assert all(status.tipo == "condutor" for status in bloqueios)
    assert all(status.status == "bloqueado" for status in bloqueios)
    assert all(
        status.motivo == "ausencia_dados_oficiais_licenciados" for status in bloqueios
    )


def test_markdown_consolidado_contem_memorial_e_lista(
    report_package_scenario: ReportPackageScenario,
) -> None:
    markdown = report_package_scenario.markdown

    assert markdown.startswith("# Relatório preliminar do projeto elétrico")
    assert "## 2. Resumo executivo" in markdown
    assert "## 3. Premissas, escopo e limitações" in markdown
    assert "## 9. Levantamento preliminar de pontos, cargas e circuitos" in markdown
    assert "### Calculation Ledger" in markdown
    assert "### 9.1 Pontos previstos" in markdown
    assert "Forno eletrico" in markdown
    assert "10/07/2026 às 12:00 UTC" in markdown
    assert FIXED_GENERATED_AT.isoformat() not in markdown
    assert "Lista de Materiais Inicial" not in markdown


def test_pacote_nao_gera_pdf_ou_acessa_camadas_proibidas(
    report_package_scenario: ReportPackageScenario,
) -> None:
    pacote = report_package_scenario.pacote
    markdown = report_package_scenario.markdown

    assert isinstance(markdown, str)
    assert "PDF, IA, banco de dados, login e deploy não foram implementados" in markdown
    assert "Disjuntores, queda de tensão, DR, DPS e eletrodutos" in markdown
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


def _section_index(markdown: str, title: str) -> int:
    index = markdown.find(title)
    assert index >= 0, f"Seção não encontrada: {title}"
    return index


def _section_between(markdown: str, start: str, end: str) -> str:
    start_index = _section_index(markdown, start)
    end_index = _section_index(markdown, end)
    assert start_index < end_index
    return markdown[start_index:end_index]


@pytest.mark.parametrize(
    ("timestamp", "expected"),
    (
        (datetime(2026, 10, 28, 1, 48, tzinfo=UTC), "28/10/2026 às 01:48 UTC"),
        (
            datetime(2026, 10, 27, 22, 48, tzinfo=timezone(timedelta(hours=-3))),
            "28/10/2026 às 01:48 UTC",
        ),
        (datetime(2026, 10, 28, 1, 48), "28/10/2026 às 01:48 (fuso não informado)"),
        (None, "Não informado"),
    ),
)
def test_report_renders_timezone_without_mutating_source_timestamp(
    report_package_scenario: ReportPackageScenario,
    timestamp: datetime | None,
    expected: str,
) -> None:
    original = report_package_scenario.pacote
    package = replace(original, gerado_em=timestamp)
    rendered = renderizar_pacote_relatorios_markdown(package)
    assert f"- Gerado em: {expected}." in rendered
    assert package.gerado_em is timestamp
    assert original.gerado_em is FIXED_GENERATED_AT
    assert package.projeto is original.projeto
    assert package.memorial_calculo is original.memorial_calculo
    assert package.lista_materiais is original.lista_materiais
