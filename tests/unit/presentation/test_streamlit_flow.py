"""Tests for Streamlit MVP orchestration helpers."""

from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path

from eletrocopilot.domain.enums import (
    MaterialCondutor,
    MetodoInstalacao,
    TipoAmbiente,
    TipoCarga,
    TipoInstalacao,
    TipoIsolacao,
)
from eletrocopilot.engineering.memorial.initial import (
    ConductorSizingMemorialStatusType,
)
from eletrocopilot.presentation.streamlit import (
    StreamlitEnvironmentInput,
    StreamlitInputValidationError,
    StreamlitLoadInput,
    StreamlitProjectInput,
    StreamlitValidationIssue,
    build_project_dto,
    execute_streamlit_mvp_flow,
    format_streamlit_current_a,
    format_streamlit_issue,
    format_streamlit_label,
    format_streamlit_power_va,
    format_streamlit_reason,
    summarize_streamlit_loads,
    validate_streamlit_environment_input,
    validate_streamlit_load_input,
    validate_streamlit_project_input,
)

PROJECT_ROOT = Path(__file__).resolve().parents[3]
STREAMLIT_SOURCE_FILES = (
    PROJECT_ROOT / "streamlit_app.py",
    PROJECT_ROOT / "src" / "eletrocopilot" / "presentation" / "streamlit" / "app.py",
    PROJECT_ROOT / "src" / "eletrocopilot" / "presentation" / "streamlit" / "demo.py",
    PROJECT_ROOT / "src" / "eletrocopilot" / "presentation" / "streamlit" / "flow.py",
)
STREAMLIT_CONFIG = PROJECT_ROOT / ".streamlit" / "config.toml"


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


def test_build_project_dto_preserves_multiple_specific_loads() -> None:
    flow_input = StreamlitProjectInput(
        nome="Casa com cargas",
        tensao_padrao_v=Decimal("127"),
        ambientes=(
            StreamlitEnvironmentInput(
                nome="Cozinha",
                tipo=TipoAmbiente.COZINHA,
                area_m2=Decimal("9"),
                perimetro_m=Decimal("12"),
                cargas=(
                    StreamlitLoadInput(
                        nome="Forno elétrico",
                        tipo=TipoCarga.TUE,
                        potencia_va=Decimal("2200"),
                        quantidade=1,
                        tensao_v=Decimal("220"),
                    ),
                    StreamlitLoadInput(
                        nome="Cooktop",
                        tipo=TipoCarga.EQUIPAMENTO_ESPECIFICO,
                        potencia_va=Decimal("4400"),
                        quantidade=1,
                        tensao_v=Decimal("220"),
                    ),
                ),
            ),
        ),
    )

    dto = build_project_dto(flow_input)

    assert len(dto.ambientes[0].cargas) == 2
    assert dto.ambientes[0].cargas[1].nome == "Cooktop"


def test_validate_streamlit_project_input_rejects_invalid_project() -> None:
    invalid_input = StreamlitProjectInput(
        nome=" ",
        tensao_padrao_v=Decimal("0"),
        ambientes=(),
    )

    issues = validate_streamlit_project_input(invalid_input)

    assert {issue.campo for issue in issues} == {
        "projeto.nome",
        "projeto.tensao_padrao_v",
        "projeto.ambientes",
    }
    assert any("nome do projeto" in issue.mensagem for issue in issues)


def test_validate_streamlit_environment_input_rejects_invalid_environment() -> None:
    invalid_environment = StreamlitEnvironmentInput(
        nome="",
        tipo=TipoAmbiente.SALA,
        area_m2=Decimal("0"),
        perimetro_m=Decimal("-1"),
    )

    issues = validate_streamlit_environment_input(invalid_environment)

    assert {issue.campo for issue in issues} == {
        "ambiente.nome",
        "ambiente.area_m2",
        "ambiente.perimetro_m",
    }
    assert any("área maior que zero" in issue.mensagem for issue in issues)


def test_validate_streamlit_load_input_rejects_invalid_load() -> None:
    invalid_load = StreamlitLoadInput(
        nome=" ",
        tipo=TipoCarga.TUE,
        potencia_va=Decimal("0"),
        quantidade=0,
        tensao_v=Decimal("-220"),
    )

    issues = validate_streamlit_load_input(invalid_load)

    assert {issue.campo for issue in issues} == {
        "carga.nome",
        "carga.potencia_va",
        "carga.quantidade",
        "carga.tensao_v",
    }
    assert any("tensão da carga" in issue.mensagem for issue in issues)


def test_build_project_dto_raises_structured_error_for_invalid_input() -> None:
    invalid_input = StreamlitProjectInput(
        nome="Casa invalida",
        tensao_padrao_v=Decimal("127"),
        ambientes=(
            StreamlitEnvironmentInput(
                nome="",
                tipo=TipoAmbiente.SALA,
                area_m2=Decimal("12"),
                perimetro_m=Decimal("14"),
            ),
        ),
    )

    try:
        build_project_dto(invalid_input)
    except StreamlitInputValidationError as exc:
        assert exc.issues[0].campo == "ambientes[0].nome"
        assert "ambientes[0].nome" in str(exc)
    else:
        raise AssertionError("Entrada invalida deveria gerar erro estruturado.")


def test_validate_streamlit_project_input_accepts_valid_flow_input() -> None:
    assert validate_streamlit_project_input(_sample_input()) == ()


def test_format_streamlit_label_returns_readable_labels() -> None:
    assert format_streamlit_label(TipoAmbiente.SALA) == "Sala"
    assert format_streamlit_label(MaterialCondutor.COBRE) == "Cobre"
    assert format_streamlit_label(TipoIsolacao.PVC) == "PVC"
    assert (
        format_streamlit_label(MetodoInstalacao.ELETRODUTO_EMBUTIDO)
        == "Eletroduto embutido"
    )
    assert format_streamlit_label(TipoInstalacao.INTERNA) == "Interna"
    assert format_streamlit_label(TipoCarga.EQUIPAMENTO_ESPECIFICO) == (
        "Equipamento específico"
    )
    assert (
        format_streamlit_label(ConductorSizingMemorialStatusType.BLOQUEADO)
        == "Pendente"
    )


def test_format_streamlit_issue_hides_internal_field_names() -> None:
    issue = StreamlitValidationIssue(
        campo="ambientes[0].cargas[0].potencia_va",
        mensagem="Informe potência maior que zero.",
    )

    message = format_streamlit_issue(issue)

    assert message == "Potência da carga: Informe potência maior que zero."
    assert "ambientes[0]" not in message
    assert "potencia_va" not in message


def test_format_streamlit_reason_returns_readable_text() -> None:
    assert format_streamlit_reason("ausencia_dados_oficiais_licenciados") == (
        "Ausência de dados oficiais/licenciados parametrizados"
    )


def test_format_streamlit_numbers_for_visual_output() -> None:
    assert format_streamlit_current_a(Decimal("6.299212598425196850393700787")) == (
        "6,30 A"
    )
    assert format_streamlit_power_va(Decimal("2200")) == "2.200 VA"


def test_summarize_streamlit_loads_counts_multiple_loads() -> None:
    loads = (
        StreamlitLoadInput(
            nome="Forno",
            tipo=TipoCarga.TUE,
            potencia_va=Decimal("2200"),
        ),
        StreamlitLoadInput(
            nome="Cooktop",
            tipo=TipoCarga.EQUIPAMENTO_ESPECIFICO,
            potencia_va=Decimal("4400"),
        ),
    )

    assert summarize_streamlit_loads(loads) == "2 cargas específicas: Forno, Cooktop"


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
    assert "# Memorial de Cálculo Inicial" in result.memorial_markdown
    assert "# Lista de Materiais Inicial" in result.lista_materiais_markdown
    assert "# Pacote Consolidado de Relatórios" in result.relatorio_consolidado_markdown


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


def test_streamlit_interface_uses_friendly_action_text() -> None:
    source = _read_streamlit_sources()

    assert "Gerar resultados do projeto" in source
    assert "Carregar exemplo residencial" in source
    assert "Quantidade de cargas específicas neste ambiente" in source
    assert "Executar fluxo deterministico" not in source


def test_streamlit_interface_uses_current_dataframe_width_api() -> None:
    source = _read_streamlit_sources()

    assert 'width="stretch"' in source
    assert "use_container_width" not in source


def test_streamlit_toolbar_uses_minimal_mode() -> None:
    config = STREAMLIT_CONFIG.read_text(encoding="utf-8")

    assert 'toolbarMode = "minimal"' in config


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
