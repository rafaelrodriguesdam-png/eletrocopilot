"""Integration tests for the initial calculation memorial."""

from dataclasses import dataclass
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
from eletrocopilot.engineering.memorial.initial import (
    ConductorSizingMemorialStatusType,
    InitialCalculationMemorial,
    gerar_memorial_calculo_inicial,
    registrar_bloqueio_dimensionamento_condutor,
)
from eletrocopilot.infrastructure.reports import renderizar_memorial_markdown

SNAPSHOT_PATH = (
    Path(__file__).resolve().parents[1] / "snapshots" / "initial_memorial_simple.md"
)


@dataclass(frozen=True, slots=True)
class MemorialScenario:
    memorial: InitialCalculationMemorial
    markdown: str


@pytest.fixture
def initial_memorial_snapshot() -> str:
    return SNAPSHOT_PATH.read_text(encoding="utf-8")


@pytest.fixture
def memorial_scenario() -> MemorialScenario:
    dto = ProjetoDTO(
        nome="Casa Memorial",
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
    return MemorialScenario(
        memorial=memorial,
        markdown=renderizar_memorial_markdown(memorial),
    )


def test_memorial_e_gerado_para_projeto_simples(
    memorial_scenario: MemorialScenario,
) -> None:
    memorial = memorial_scenario.memorial

    assert memorial.projeto.nome == "Casa Memorial"
    assert memorial.norma_base.norma == "ABNT NBR 5410"
    assert memorial.norma_base.edicao == 2004
    assert memorial.norma_base.versao_corrigida == 2008
    assert "copiloto tecnico" in memorial.aviso_copiloto


def test_markdown_corresponde_ao_snapshot_esperado(
    memorial_scenario: MemorialScenario,
    initial_memorial_snapshot: str,
) -> None:
    assert memorial_scenario.markdown == initial_memorial_snapshot


@pytest.mark.parametrize(
    "expected",
    (
        "# Memorial descritivo e de cálculo preliminar",
        "## 1. Identificação do projeto",
        "## 2. Escopo, premissas e responsabilidade",
        "## 3. Ambientes e cargas cadastradas",
        "## 5. Circuitos preliminares",
        "## 6. Correntes calculadas",
        "## Apêndice A - Referências internas",
        "## Apêndice B - Calculation Ledger",
        "| Sala | Sala | 12,00 m² | 14,00 m |",
        "| Forno eletrico | Cozinha | TUE | 2.200 VA | 1 | 2.200 VA | 220 V |",
        "| CIR-ILU-01 | Iluminação | Sala, Cozinha | 260 VA |",
        "| CIR-ILU-01 | 260 VA | 127 V | 2,05 A |",
        "Ausência de dados oficiais/licenciados parametrizados",
        "Seção do condutor: não dimensionada.",
        "ECOP-CIRCUIT-APPARENT-CURRENT",
        "- Passo: Potencia total prevista do projeto.",
    ),
)
def test_snapshot_contem_contrato_textual_essencial(
    initial_memorial_snapshot: str,
    expected: str,
) -> None:
    assert expected in initial_memorial_snapshot


def test_snapshot_nao_contem_afirmacao_de_conformidade_completa(
    initial_memorial_snapshot: str,
) -> None:
    snapshot = initial_memorial_snapshot.lower()

    forbidden_claims = (
        "esta em conformidade completa",
        "garante conformidade completa",
        "conformidade integral garantida",
        "implementa integralmente a nbr 5410",
    )
    assert all(claim not in snapshot for claim in forbidden_claims)


def test_snapshot_nao_declara_pdf_como_funcionalidade_implementada(
    initial_memorial_snapshot: str,
) -> None:
    snapshot = initial_memorial_snapshot.lower()

    assert "pdf, ia, banco de dados e interface não são executados" in snapshot
    forbidden_claims = (
        "pdf implementado",
        "gera pdf",
        "geracao de pdf",
        "arquivo pdf gerado",
    )
    assert all(claim not in snapshot for claim in forbidden_claims)


def test_markdown_contem_titulo_e_identificacao_do_projeto(
    memorial_scenario: MemorialScenario,
) -> None:
    markdown = memorial_scenario.markdown

    assert markdown.startswith("# Memorial descritivo e de cálculo preliminar\n")
    assert "## 1. Identificação do projeto" in markdown
    assert "- Nome: Casa Memorial." in markdown
    assert "- Tipo: Residencial." in markdown


def test_markdown_contem_norma_base_na_identificacao(
    memorial_scenario: MemorialScenario,
) -> None:
    markdown = memorial_scenario.markdown

    assert "- Norma de referência: ABNT NBR 5410." in markdown
    assert "- Edição: 2004." in markdown
    assert "- Versão corrigida: 2008." in markdown


def test_markdown_contem_avisos_e_limitacoes_essenciais(
    memorial_scenario: MemorialScenario,
) -> None:
    markdown = memorial_scenario.markdown.lower()

    assert "## 2. escopo, premissas e responsabilidade" in markdown
    assert "copiloto técnico" in markdown
    assert "validação profissional é obrigatória" in markdown
    assert "não afirma conformidade completa com a nbr 5410" in markdown
    assert "pdf, ia, banco de dados e interface não são executados" in markdown
    assert "condutores permanecem bloqueados" in markdown


def test_memorial_contem_ambientes(memorial_scenario: MemorialScenario) -> None:
    environment_names = {
        item.ambiente.nome for item in memorial_scenario.memorial.ambientes
    }

    assert environment_names == {"Sala", "Cozinha"}
    assert "## 3. Ambientes e cargas cadastradas" in memorial_scenario.markdown


def test_memorial_contem_iluminacao_e_tug(
    memorial_scenario: MemorialScenario,
) -> None:
    forecast = memorial_scenario.memorial.previsao_carga

    assert all(result.potencia_iluminacao.valor > 0 for result in forecast.ambientes)
    assert all(result.quantidade_tug > 0 for result in forecast.ambientes)
    assert all(result.potencia_tug.valor > 0 for result in forecast.ambientes)
    assert "Iluminação" in memorial_scenario.markdown
    assert "Potência TUG" in memorial_scenario.markdown


def test_memorial_contem_tue(memorial_scenario: MemorialScenario) -> None:
    cargas = memorial_scenario.memorial.cargas

    assert any(item.carga.tipo == TipoCarga.TUE for item in cargas)
    assert "### Cargas específicas/TUE" in memorial_scenario.markdown
    assert "Forno eletrico" in memorial_scenario.markdown
    assert "| Forno eletrico | Cozinha | TUE |" in memorial_scenario.markdown


def test_memorial_contem_circuitos(memorial_scenario: MemorialScenario) -> None:
    memorial = memorial_scenario.memorial

    assert memorial.divisao_circuitos.circuitos
    assert "## 5. Circuitos preliminares" in memorial_scenario.markdown
    assert "CIR-ILU-01" in memorial_scenario.markdown
    assert "CIR-TUG-GER-01" in memorial_scenario.markdown
    assert "CIR-TUG-CS-01" in memorial_scenario.markdown
    assert "CIR-TUG-01" not in memorial_scenario.markdown
    assert "CIR-ESP-01" in memorial_scenario.markdown


def test_memorial_contem_corrente_por_circuito(
    memorial_scenario: MemorialScenario,
) -> None:
    correntes = memorial_scenario.memorial.correntes_circuitos.circuitos

    assert all(corrente.corrente.valor > 0 for corrente in correntes)
    assert "## 6. Correntes calculadas" in memorial_scenario.markdown
    assert "2,05 A" in memorial_scenario.markdown


def test_memorial_indica_bloqueio_de_condutores_sem_dados_oficiais(
    memorial_scenario: MemorialScenario,
) -> None:
    statuses = memorial_scenario.memorial.status_dimensionamento_condutores

    assert statuses
    assert all(
        status.status == ConductorSizingMemorialStatusType.BLOQUEADO
        for status in statuses
    )
    assert all("nao possui tabela" in status.mensagem for status in statuses)
    assert "Pendente" in memorial_scenario.markdown
    assert "Ausência de dados oficiais/licenciados parametrizados" in (
        memorial_scenario.markdown
    )


def test_memorial_contem_limitacoes_do_mvp(
    memorial_scenario: MemorialScenario,
) -> None:
    limitations = memorial_scenario.memorial.limitacoes_mvp

    assert any(
        "NBR 5410 completa nao esta implementada" in item for item in limitations
    )
    assert any("disjuntores" in item for item in limitations)
    assert "Limitações do MVP" in memorial_scenario.markdown


def test_memorial_contem_referencias_internas(
    memorial_scenario: MemorialScenario,
) -> None:
    referencias = memorial_scenario.memorial.referencias_internas
    markdown = memorial_scenario.markdown

    assert referencias
    assert "## Apêndice A - Referências internas" in markdown
    assert all(referencia.codigo in markdown for referencia in referencias)


def test_memorial_usa_ledgers_como_rastreabilidade(
    memorial_scenario: MemorialScenario,
) -> None:
    ledgers = memorial_scenario.memorial.ledgers

    assert ledgers
    assert any(ledger.passos for ledger in ledgers)
    assert "## Apêndice B - Calculation Ledger" in memorial_scenario.markdown
    assert "Passo:" in memorial_scenario.markdown


def test_markdown_nao_contem_afirmacao_de_conformidade_completa(
    memorial_scenario: MemorialScenario,
) -> None:
    markdown = memorial_scenario.markdown.lower()

    forbidden_claims = (
        "esta em conformidade completa",
        "garante conformidade completa",
        "conformidade integral garantida",
        "implementa integralmente a nbr 5410",
    )
    assert all(claim not in markdown for claim in forbidden_claims)


def test_memorial_nao_implementa_pdf_ia_interface_banco_ou_novos_calculos(
    memorial_scenario: MemorialScenario,
) -> None:
    memorial = memorial_scenario.memorial
    markdown = memorial_scenario.markdown

    assert isinstance(markdown, str)
    assert "PDF, IA, banco de dados e interface não são executados" in markdown
    assert "Disjuntores, queda de tensão, DR, DPS e eletrodutos" in markdown
    assert not hasattr(memorial, "pdf")
    assert not hasattr(memorial, "ia")
    assert not hasattr(memorial, "interface")
    assert not hasattr(memorial, "banco")
    assert not hasattr(memorial, "disjuntor")
    assert not hasattr(memorial, "queda_tensao")


def test_markdown_nao_exibe_identificadores_crus_no_resumo(
    memorial_scenario: MemorialScenario,
) -> None:
    markdown = memorial_scenario.markdown

    forbidden_fragments = (
        "tipo=sala",
        "tipo=tue",
        "origem_tensao=projeto",
        "ausencia_dados_oficiais_licenciados",
        "eletroduto_embutido",
        "condutores_carregados=dois",
    )
    assert all(fragment not in markdown for fragment in forbidden_fragments)
