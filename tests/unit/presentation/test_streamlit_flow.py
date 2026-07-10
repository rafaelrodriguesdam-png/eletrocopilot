"""Tests for Streamlit MVP orchestration helpers."""

from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path

from eletrocopilot.domain.enums import TipoAmbiente, TipoCarga
from eletrocopilot.presentation.streamlit import (
    StreamlitEnvironmentInput,
    StreamlitLoadInput,
    StreamlitProjectInput,
    build_project_dto,
    execute_streamlit_mvp_flow,
)

PROJECT_ROOT = Path(__file__).resolve().parents[3]
STREAMLIT_SOURCE_FILES = (
    PROJECT_ROOT / "streamlit_app.py",
    PROJECT_ROOT / "src" / "eletrocopilot" / "presentation" / "streamlit" / "app.py",
    PROJECT_ROOT / "src" / "eletrocopilot" / "presentation" / "streamlit" / "flow.py",
)


def _sample_input() -> StreamlitProjectInput:
    return StreamlitProjectInput(
        nome="Casa Streamlit",
        tensao_padrao_v=Decimal("127"),
        ambientes=(
            StreamlitEnvironmentInput(
                nome="Sala",
                tipo=TipoAmbiente.SALA,
                area_m2=Decimal("12"),
                perimetro_m=Decimal("14"),
            ),
            StreamlitEnvironmentInput(
                nome="Cozinha",
                tipo=TipoAmbiente.COZINHA,
                area_m2=Decimal("9"),
                perimetro_m=Decimal("12"),
                cargas=(
                    StreamlitLoadInput(
                        nome="Forno eletrico",
                        tipo=TipoCarga.TUE,
                        potencia_va=Decimal("2200"),
                        quantidade=1,
                        tensao_v=Decimal("220"),
                    ),
                ),
            ),
        ),
    )


def test_build_project_dto_from_streamlit_input() -> None:
    dto = build_project_dto(_sample_input())

    assert dto.nome == "Casa Streamlit"
    assert dto.tensao_padrao_v == Decimal("127")
    assert len(dto.ambientes) == 2
    assert dto.ambientes[1].cargas[0].nome == "Forno eletrico"
    assert dto.ambientes[1].cargas[0].tipo == TipoCarga.TUE


def test_execute_streamlit_mvp_flow_uses_existing_pipeline() -> None:
    result = execute_streamlit_mvp_flow(
        _sample_input(),
        gerado_em=datetime(2026, 7, 10, 12, 0, tzinfo=UTC),
    )

    assert result.projeto.nome == "Casa Streamlit"
    assert result.previsao_carga.potencia_total.valor > 0
    assert {circuito.identificacao for circuito in result.divisao_circuitos.circuitos}
    assert all(
        corrente.corrente.valor > 0 for corrente in result.correntes_circuitos.circuitos
    )
    assert all(
        status.status.value == "bloqueado"
        for status in result.status_dimensionamento_condutores
    )
    assert "# Memorial de Calculo Inicial" in result.memorial_markdown
    assert "# Lista de Materiais Inicial" in result.lista_materiais_markdown
    assert "# Pacote Consolidado de Relatorios" in result.relatorio_consolidado_markdown


def test_streamlit_layer_does_not_duplicate_normative_formulas() -> None:
    source = _read_streamlit_sources()
    forbidden_formula_fragments = (
        "P_tug =",
        "Q_tug =",
        "P_iluminacao =",
        "P_circuito =",
        "I = S / U",
        "selecionar menor secao",
    )

    assert all(fragment not in source for fragment in forbidden_formula_fragments)


def test_streamlit_layer_has_no_ai_database_or_pdf_dependency() -> None:
    source = _read_streamlit_sources().lower()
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
        "dimensionar_disjuntor",
        "calcular_queda",
        "queda_tensao",
    )

    assert all(fragment not in source for fragment in forbidden_fragments)


def _read_streamlit_sources() -> str:
    return "\n".join(
        path.read_text(encoding="utf-8") for path in STREAMLIT_SOURCE_FILES
    )
