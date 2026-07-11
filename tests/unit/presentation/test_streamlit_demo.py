"""Tests for Streamlit residential demonstration data."""

from datetime import UTC, datetime
from pathlib import Path

from eletrocopilot.domain.enums import TipoAmbiente, TipoCarga
from eletrocopilot.engineering.memorial.initial import (
    ConductorSizingMemorialStatusType,
)
from eletrocopilot.presentation.streamlit import (
    build_project_dto,
    build_residential_demo_input,
    build_residential_demo_scenario,
    execute_streamlit_mvp_flow,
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
    assert "# Pacote Consolidado de Relatórios" in result.relatorio_consolidado_markdown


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
        "calcular_queda",
        "queda_tensao",
    )
    assert all(fragment not in source for fragment in forbidden_fragments)
