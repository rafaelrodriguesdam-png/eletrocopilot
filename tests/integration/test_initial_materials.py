"""Integration tests for the initial preliminary material list."""

from dataclasses import dataclass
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
from eletrocopilot.engineering.materials import (
    InitialMaterialList,
    MaterialListItemType,
    PreliminaryMaterialItem,
    gerar_lista_materiais_inicial,
)
from eletrocopilot.engineering.memorial.initial import (
    registrar_bloqueio_dimensionamento_condutor,
)
from eletrocopilot.infrastructure.reports import renderizar_lista_materiais_markdown


@dataclass(frozen=True, slots=True)
class MaterialListScenario:
    lista: InitialMaterialList
    markdown: str


@pytest.fixture
def material_list_scenario() -> MaterialListScenario:
    dto = ProjetoDTO(
        nome="Casa Materiais",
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

    lista = gerar_lista_materiais_inicial(
        projeto=projeto,
        previsao_carga=previsao,
        divisao_circuitos=divisao,
        correntes_circuitos=correntes,
        status_dimensionamento_condutores=tuple(statuses),
    )
    return MaterialListScenario(
        lista=lista,
        markdown=renderizar_lista_materiais_markdown(lista),
    )


def test_lista_materiais_e_gerada_para_projeto_simples(
    material_list_scenario: MaterialListScenario,
) -> None:
    lista = material_list_scenario.lista

    assert lista.projeto.nome == "Casa Materiais"
    assert lista.itens_preliminares
    assert "preliminar" in lista.aviso_preliminar
    assert all(not item.material_final for item in lista.itens_preliminares)


def test_lista_contabiliza_pontos_logicos_de_iluminacao(
    material_list_scenario: MaterialListScenario,
) -> None:
    lighting_items = _items_by_type(
        material_list_scenario.lista,
        MaterialListItemType.PONTO_ILUMINACAO,
    )

    assert len(lighting_items) == 2
    assert sum(item.quantidade for item in lighting_items) == 2
    assert all(item.unidade == "ponto logico" for item in lighting_items)


def test_lista_contabiliza_pontos_de_tug(
    material_list_scenario: MaterialListScenario,
) -> None:
    tug_items = _items_by_type(
        material_list_scenario.lista,
        MaterialListItemType.PONTO_TUG,
    )

    assert len(tug_items) == 2
    assert sum(item.quantidade for item in tug_items) == 7
    assert all(item.unidade == "ponto" for item in tug_items)


def test_lista_inclui_tue_e_cargas_especificas(
    material_list_scenario: MaterialListScenario,
) -> None:
    specific_items = _items_by_type(
        material_list_scenario.lista,
        MaterialListItemType.CARGA_ESPECIFICA,
    )

    assert len(specific_items) == 1
    assert specific_items[0].descricao == "Carga especifica/TUE - Forno eletrico"
    assert specific_items[0].quantidade == 1
    assert specific_items[0].ambiente == "Cozinha"


def test_lista_inclui_circuitos_sugeridos(
    material_list_scenario: MaterialListScenario,
) -> None:
    circuit_items = _items_by_type(
        material_list_scenario.lista,
        MaterialListItemType.CIRCUITO_SUGERIDO,
    )
    circuit_ids = {item.circuito for item in circuit_items}

    assert circuit_ids == {
        "CIR-ILU-01",
        "CIR-TUG-GER-01",
        "CIR-TUG-CS-01",
        "CIR-ESP-01",
    }
    assert all("corrente aparente" in (item.observacao or "") for item in circuit_items)


def test_lista_registra_bloqueio_de_condutores(
    material_list_scenario: MaterialListScenario,
) -> None:
    observacoes = material_list_scenario.lista.observacoes_condutores

    assert len(observacoes) == 4
    assert all(
        observacao.motivo == "ausencia_dados_oficiais_licenciados"
        for observacao in observacoes
    )
    assert all("não possui tabela" in observacao.mensagem for observacao in observacoes)


def test_lista_contem_limitacoes_e_itens_pendentes(
    material_list_scenario: MaterialListScenario,
) -> None:
    lista = material_list_scenario.lista
    pending_descriptions = {item.descricao for item in lista.itens_pendentes}

    assert "A NBR 5410 completa não está implementada." in lista.limitacoes
    assert "Cabos com bitola final" in pending_descriptions
    assert "Disjuntores definitivos" in pending_descriptions
    assert "DR e DPS" in pending_descriptions
    assert "Eletrodutos" in pending_descriptions


def test_lista_nao_inclui_itens_dependentes_como_materiais_finais(
    material_list_scenario: MaterialListScenario,
) -> None:
    forbidden_final_descriptions = (
        "disjuntor",
        "cabo",
        "bitola",
        "dr",
        "dps",
        "eletroduto",
        "quadro",
        "protecao",
    )

    for item in material_list_scenario.lista.itens_preliminares:
        assert not item.material_final
        description = item.descricao.lower()
        assert all(term not in description for term in forbidden_final_descriptions)


def test_markdown_da_lista_de_materiais(
    material_list_scenario: MaterialListScenario,
) -> None:
    markdown = material_list_scenario.markdown

    assert markdown.startswith(
        "# Levantamento preliminar de pontos, cargas e circuitos"
    )
    assert "## Pontos previstos" in markdown
    assert "| Ponto de iluminação | Sala | 1 ponto lógico |" in markdown
    assert "| Ponto de tomada de uso geral | Cozinha | 4 pontos |" in markdown
    assert "## Cargas específicas cadastradas" in markdown
    assert "Forno eletrico" in markdown
    assert "## Circuitos preliminares" in markdown
    assert "Circuito preliminar CIR-ILU-01" in markdown
    assert "2,05 A" in markdown
    assert "## Situação dos condutores" in markdown
    assert "Seção do condutor: não dimensionada." in markdown
    assert "Ausência de dados oficiais/licenciados parametrizados" in markdown
    assert "## Materiais físicos ainda não quantificados" in markdown
    assert (
        "Esta saída Markdown não gera PDF, não usa IA e não acessa banco." in markdown
    )
    assert "tipo=ponto_iluminacao" not in markdown
    assert "Lista de Materiais Inicial" not in markdown


def test_levantamento_nao_inventa_materiais_fisicos_quantificados(
    material_list_scenario: MaterialListScenario,
) -> None:
    markdown = material_list_scenario.markdown
    preliminary_circuits_section = _section_between(
        markdown,
        "## Circuitos preliminares",
        "## Situação dos condutores",
    )
    physical_materials_section = _section_between(
        markdown,
        "## Materiais físicos ainda não quantificados",
        "## Limitações",
    )

    assert "## Materiais físicos ainda não quantificados" in markdown
    assert (
        "A quantificação de cabos, eletrodutos, caixas, proteções, quadros, "
        "conectores e acessórios não faz parte desta fase preliminar."
    ) in physical_materials_section
    assert "| Item | Motivo |" in physical_materials_section
    assert "| Item | Motivo | Quantidade |" not in physical_materials_section
    assert "Cabos com bitola final" in physical_materials_section
    assert "Eletrodutos" in physical_materials_section
    assert "Disjuntores definitivos" in physical_materials_section
    assert "1 cabo" not in markdown.casefold()
    assert "1 eletroduto" not in markdown.casefold()
    assert "1 disjuntor" not in markdown.casefold()
    assert "circuitos preliminares representam organização elétrica lógica" in (
        preliminary_circuits_section.casefold()
    )
    assert "não são materiais físicos de compra" in preliminary_circuits_section
    assert "Circuito preliminar" in preliminary_circuits_section
    assert "Circuito preliminar" not in physical_materials_section
    assert "| Ponto de tomada de uso geral | Cozinha | 4 pontos |" in markdown
    assert "| Forno eletrico | Cozinha | 1 unidade |" in markdown


def test_levantamento_exibe_mensagem_quando_nao_ha_cargas_especificas() -> None:
    projeto = CriarProjetoResidencial().executar(
        ProjetoDTO(
            nome="Casa sem TUE",
            tensao_padrao_v=Decimal("127"),
            ambientes=[
                AmbienteDTO(
                    nome="Sala",
                    tipo=TipoAmbiente.SALA,
                    area_m2=Decimal("12"),
                    perimetro_m=Decimal("14"),
                )
            ],
        )
    )
    lista = InitialMaterialList(
        projeto=projeto,
        aviso_preliminar="Levantamento preliminar para teste.",
        itens_preliminares=(),
        observacoes_condutores=(),
        itens_pendentes=(),
        limitacoes=(),
    )

    markdown = renderizar_lista_materiais_markdown(lista)

    assert "Nenhuma carga específica/TUE foi cadastrada neste projeto." in markdown


def test_lista_nao_implementa_pdf_ia_banco_interface_ou_novos_calculos(
    material_list_scenario: MaterialListScenario,
) -> None:
    lista = material_list_scenario.lista

    assert not hasattr(lista, "pdf")
    assert not hasattr(lista, "ia")
    assert not hasattr(lista, "banco")
    assert not hasattr(lista, "interface")
    assert not hasattr(lista, "disjuntor")
    assert not hasattr(lista, "queda_tensao")
    assert not hasattr(lista, "cabos_finais")


def _items_by_type(
    lista: InitialMaterialList,
    item_type: MaterialListItemType,
) -> tuple[PreliminaryMaterialItem, ...]:
    return tuple(item for item in lista.itens_preliminares if item.tipo == item_type)


def _section_between(markdown: str, start: str, end: str) -> str:
    start_index = markdown.find(start)
    end_index = markdown.find(end)

    assert start_index >= 0, f"Seção não encontrada: {start}"
    assert end_index >= 0, f"Seção não encontrada: {end}"
    assert start_index < end_index
    return markdown[start_index:end_index]
