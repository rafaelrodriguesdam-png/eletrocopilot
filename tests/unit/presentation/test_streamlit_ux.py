"""Tests for Streamlit UX and presentation-mode copy."""

from __future__ import annotations

from pathlib import Path

from streamlit.testing.v1 import AppTest

PROJECT_ROOT = Path(__file__).resolve().parents[3]
STREAMLIT_APP_SOURCE = (
    PROJECT_ROOT / "src" / "eletrocopilot" / "presentation" / "streamlit" / "app.py"
)


def test_streamlit_source_contains_presentation_mode_guidance() -> None:
    source = STREAMLIT_APP_SOURCE.read_text(encoding="utf-8")

    expected_fragments = (
        "O que este MVP faz",
        "Modo apresentação",
        "Resultados preliminares",
        "Como ler estes resultados",
        "Carregar projeto JSON local",
        "Salvar projeto JSON local",
        "Exportar tabelas CSV",
        "Condutores permanecem bloqueados",
    )
    assert all(fragment in source for fragment in expected_fragments)


def test_streamlit_app_loads_with_ux_sections_before_results() -> None:
    app = AppTest.from_file(str(PROJECT_ROOT / "streamlit_app.py"))
    app.run(timeout=10)

    markdown = _markdown_values(app)

    assert "Modo apresentação" in _expander_labels(app)
    assert "O que este MVP faz" in _expander_labels(app)
    assert "**Fluxo disponível**" in markdown
    assert "**Limites importantes**" in markdown
    assert "Gerar resultados do projeto" in {button.label for button in app.button}
    assert app.exception == []


def test_streamlit_presentation_flow_keeps_results_charts_json_and_csv() -> None:
    app = AppTest.from_file(str(PROJECT_ROOT / "streamlit_app.py"))
    app.run(timeout=10)

    app = _click_button(app, "Carregar exemplo residencial")
    app = _click_button(app, "Gerar resultados do projeto")

    markdown = _markdown_values(app)
    download_labels = {button.label for button in app.download_button}

    assert "Como ler estes resultados" in _expander_labels(app)
    assert "**Potência por ambiente**" in markdown
    assert "**Corrente por circuito**" in markdown
    assert "Exportar projeto JSON" in download_labels
    assert "Baixar quadro de cargas CSV" in download_labels
    assert "Baixar circuitos CSV" in download_labels
    assert app.exception == []


def test_streamlit_ux_source_keeps_scope_boundaries() -> None:
    source = STREAMLIT_APP_SOURCE.read_text(encoding="utf-8").lower()
    forbidden_fragments = (
        "openai",
        "sqlalchemy",
        "sqlite",
        "reportlab",
        "gerar_pdf",
        "render_pdf",
        "dimensionar_disjuntor",
        "calcular_queda",
        "queda_tensao",
        "marketplace",
        "fornecedor",
        "orcamento",
        "planta_visual",
        "pontos_editaveis",
    )

    assert all(fragment not in source for fragment in forbidden_fragments)


def _markdown_values(app: AppTest) -> set[str]:
    return {markdown.value for markdown in app.markdown}


def _expander_labels(app: AppTest) -> set[str]:
    return {expander.label for expander in app.expander}


def _click_button(app: AppTest, label: str) -> AppTest:
    for button in app.button:
        if button.label == label:
            return button.click().run(timeout=20)
    labels = [button.label for button in app.button]
    msg = f"Botao nao encontrado: {label}. Disponiveis: {labels}"
    raise AssertionError(msg)
