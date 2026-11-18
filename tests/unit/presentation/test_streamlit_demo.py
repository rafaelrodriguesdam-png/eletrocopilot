"""Tests for Streamlit residential demonstration data."""

from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path

from eletrocopilot.domain.enums import (
    FaseAlimentacao,
    OrigemDadosAlimentacao,
    TipoAmbiente,
    TipoCarga,
)
from eletrocopilot.engineering.memorial.initial import (
    ConductorSizingMemorialStatusType,
)
from eletrocopilot.presentation.streamlit import (
    StreamlitEnvironmentInput,
    StreamlitProjectInput,
    build_project_dto,
    build_residential_demo_input,
    build_residential_demo_scenario,
    execute_streamlit_mvp_flow,
    remove_streamlit_load,
    replace_streamlit_environment,
    validate_streamlit_project_input,
)

PROJECT_ROOT = Path(__file__).resolve().parents[3]
STREAMLIT_DEMO_SOURCES = (
    PROJECT_ROOT / "src" / "eletrocopilot" / "presentation" / "streamlit" / "app.py",
    PROJECT_ROOT / "src" / "eletrocopilot" / "presentation" / "streamlit" / "demo.py",
)


def test_residential_demo_input_is_valid() -> None:
    demo = build_residential_demo_input()

    assert demo.nome == "Demonstração residencial EletroCopilot"
    assert demo.tensao_padrao_v > 0
    assert demo.sistema_alimentacao is not None
    assert demo.sistema_alimentacao.fases_disponiveis == (
        FaseAlimentacao.FASE_1,
        FaseAlimentacao.FASE_2,
    )
    assert demo.sistema_alimentacao.neutro_disponivel is True
    assert demo.sistema_alimentacao.tensao_fase_neutro_v == Decimal("127")
    assert demo.sistema_alimentacao.tensao_fase_fase_v == Decimal("220")
    assert demo.sistema_alimentacao.origem_dados == (
        OrigemDadosAlimentacao.EXEMPLO_ACADEMICO
    )
    assert validate_streamlit_project_input(demo) == ()
    assert {ambiente.tipo for ambiente in demo.ambientes} >= {
        TipoAmbiente.SALA,
        TipoAmbiente.DORMITORIO,
        TipoAmbiente.COZINHA,
        TipoAmbiente.BANHEIRO,
        TipoAmbiente.LAVANDERIA,
    }
    assert any(
        carga.tipo == TipoCarga.TUE
        for ambiente in demo.ambientes
        for carga in ambiente.cargas
    )


def test_residential_demo_scenario_documents_academic_scope() -> None:
    scenario = build_residential_demo_scenario()

    assert scenario.titulo == "Exemplo residencial acadêmico"
    assert "não representam nova regra normativa" in scenario.descricao
    assert scenario.projeto == build_residential_demo_input()


def test_demo_uses_existing_dto_boundary_and_flow() -> None:
    demo = build_residential_demo_input()

    dto = build_project_dto(demo)
    result = execute_streamlit_mvp_flow(
        demo,
        gerado_em=datetime(2026, 7, 10, 12, 0, tzinfo=UTC),
    )

    assert len(dto.ambientes) == len(demo.ambientes)
    assert result.projeto.nome == demo.nome
    assert result.previsao_carga.potencia_total.valor > 0
    assert result.divisao_circuitos.circuitos
    assert result.correntes_circuitos.circuitos
    assert "Chuveiro elétrico" in result.memorial_markdown
    assert "# Relatório preliminar do projeto elétrico" in (
        result.relatorio_consolidado_markdown
    )


def test_demo_keeps_conductors_blocked_without_official_data() -> None:
    result = execute_streamlit_mvp_flow(
        build_residential_demo_input(),
        gerado_em=datetime(2026, 7, 10, 12, 0, tzinfo=UTC),
    )

    assert result.status_dimensionamento_condutores
    assert all(
        status.status == ConductorSizingMemorialStatusType.BLOQUEADO
        for status in result.status_dimensionamento_condutores
    )
    assert all(
        status.motivo == "ausencia_dados_oficiais_licenciados"
        for status in result.status_dimensionamento_condutores
    )


def test_demo_remains_valid_after_interface_editing_operations() -> None:
    demo = build_residential_demo_input()
    kitchen_index = 2
    bathroom_index = 3
    edited_kitchen = StreamlitEnvironmentInput(
        nome="Cozinha editada",
        tipo=demo.ambientes[kitchen_index].tipo,
        area_m2=demo.ambientes[kitchen_index].area_m2,
        perimetro_m=demo.ambientes[kitchen_index].perimetro_m,
        cargas=demo.ambientes[kitchen_index].cargas,
    )
    edited_environments = replace_streamlit_environment(
        demo.ambientes,
        kitchen_index,
        edited_kitchen,
    )
    edited_environments = remove_streamlit_load(
        edited_environments,
        bathroom_index,
        0,
    )
    edited_demo = StreamlitProjectInput(
        nome=demo.nome,
        tensao_padrao_v=demo.tensao_padrao_v,
        ambientes=edited_environments,
        sistema_alimentacao=demo.sistema_alimentacao,
        criterios_condutor=demo.criterios_condutor,
    )

    result = execute_streamlit_mvp_flow(
        edited_demo,
        gerado_em=datetime(2026, 7, 10, 12, 0, tzinfo=UTC),
    )

    assert validate_streamlit_project_input(edited_demo) == ()
    assert any(
        item.ambiente.nome == "Cozinha editada"
        for item in result.previsao_carga.ambientes
    )
    assert "Chuveiro elétrico" not in result.memorial_markdown


def test_demo_interface_exposes_button_without_forbidden_layers() -> None:
    source = "\n".join(
        path.read_text(encoding="utf-8") for path in STREAMLIT_DEMO_SOURCES
    ).lower()

    assert "carregar exemplo residencial" in source
    assert "build_residential_demo_scenario" in source

    forbidden_fragments = (
        "openai",
        "chatcompletion",
        "sqlalchemy",
        "sqlite",
        "reportlab",
        "gerar_pdf",
        "render_pdf",
        "login",
        "auth",
        "deploy",
        "dimensionar_disjuntor",
        # JSON input names are allowed; electrical calculation calls stay forbidden.
        "calcular_queda",
    )
    assert all(fragment not in source for fragment in forbidden_fragments)
