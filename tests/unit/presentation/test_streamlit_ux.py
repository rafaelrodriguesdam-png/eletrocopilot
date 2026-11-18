"""Tests for Streamlit UX and presentation-mode copy."""

from __future__ import annotations

from pathlib import Path

from streamlit.testing.v1 import AppTest

PROJECT_ROOT = Path(__file__).resolve().parents[3]
STREAMLIT_APP_SOURCE = (
    PROJECT_ROOT / "src" / "eletrocopilot" / "presentation" / "streamlit" / "app.py"
)
ENVIRONMENTS_STATE_KEY = "eletrocopilot_streamlit_environments"
RESULT_STATE_KEY = "eletrocopilot_streamlit_result"
DEMO_CONFIRMATION_STATE_KEY = "eletrocopilot_streamlit_demo_load_confirmation_pending"


def test_streamlit_source_contains_presentation_mode_guidance() -> None:
    source = STREAMLIT_APP_SOURCE.read_text(encoding="utf-8")

    expected_fragments = (
        "O que este MVP faz",
        "Modo apresentação",
        "Exemplos e demonstração",
        "Confirmar carregamento",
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

    assert "Exemplos e demonstração" in _expander_labels(app)
    assert "O que este MVP faz" in _expander_labels(app)
    assert "**Modo apresentação**" in markdown
    assert "**Fluxo disponível**" in markdown
    assert "**Limites importantes**" in markdown
    assert "Gerar resultados do projeto" in {button.label for button in app.button}
    assert app.session_state[ENVIRONMENTS_STATE_KEY] == []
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


def test_streamlit_demo_loads_directly_without_existing_data_and_uses_toast() -> None:
    app = AppTest.from_file(str(PROJECT_ROOT / "streamlit_app.py"))
    app.run(timeout=10)

    app = _click_button(app, "Carregar exemplo residencial")

    assert len(app.session_state[ENVIRONMENTS_STATE_KEY]) >= 5
    assert RESULT_STATE_KEY not in app.session_state
    assert app.session_state[DEMO_CONFIRMATION_STATE_KEY] is False
    assert len(app.toast) == 1
    assert app.toast[0].value.startswith("Exemplo residencial carregado.")
    assert app.success == []
    assert app.exception == []

    app.run(timeout=10)

    assert app.toast == []
    assert app.success == []


def test_streamlit_demo_requires_confirmation_before_replacing_existing_data() -> None:
    app = AppTest.from_file(str(PROJECT_ROOT / "streamlit_app.py"))
    app.run(timeout=10)
    app = _click_button(app, "Adicionar ambiente")

    original_names = _environment_names(app)

    app = _click_button(app, "Carregar exemplo residencial")

    assert _environment_names(app) == original_names
    assert app.session_state[DEMO_CONFIRMATION_STATE_KEY] is True
    assert "Confirmar carregamento" in {button.label for button in app.button}
    assert "Cancelar" in {button.label for button in app.button}
    assert any("substituir os dados atuais" in warning.value for warning in app.warning)
    assert app.exception == []


def test_streamlit_demo_cancel_preserves_existing_data_and_clears_pending_state() -> (
    None
):
    app = AppTest.from_file(str(PROJECT_ROOT / "streamlit_app.py"))
    app.run(timeout=10)
    app = _click_button(app, "Adicionar ambiente")
    app = _click_button(app, "Carregar exemplo residencial")

    original_names = _environment_names(app)
    app = _click_button(app, "Cancelar")

    assert _environment_names(app) == original_names
    assert app.session_state[DEMO_CONFIRMATION_STATE_KEY] is False
    assert "Confirmar carregamento" not in {button.label for button in app.button}
    assert app.exception == []


def test_streamlit_demo_confirmation_replaces_data_without_generating_results() -> None:
    app = AppTest.from_file(str(PROJECT_ROOT / "streamlit_app.py"))
    app.run(timeout=10)
    app = _click_button(app, "Adicionar ambiente")
    app = _click_button(app, "Carregar exemplo residencial")
    app = _click_button(app, "Confirmar carregamento")

    assert len(app.session_state[ENVIRONMENTS_STATE_KEY]) >= 5
    assert _environment_names(app) != ("Sala",)
    assert RESULT_STATE_KEY not in app.session_state
    assert app.session_state[DEMO_CONFIRMATION_STATE_KEY] is False
    assert len(app.toast) == 1
    assert app.success == []
    assert app.exception == []


def test_streamlit_success_messages_use_toast_while_errors_remain_fixed() -> None:
    source = STREAMLIT_APP_SOURCE.read_text(encoding="utf-8")
    app = AppTest.from_file(str(PROJECT_ROOT / "streamlit_app.py"))
    app.run(timeout=10)

    app = _click_button(app, "Gerar resultados do projeto")

    assert "st.toast" in source
    assert "st.success" not in source
    assert any("Resultados preliminares" in warning.value for warning in app.warning)
    assert any(
        error.value == "Revise os dados informados antes de continuar."
        for error in app.error
    )
    assert app.toast == []
    assert app.success == []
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
        # JSON input names are allowed; electrical calculation calls stay forbidden.
        "calcular_queda",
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


def _environment_names(app: AppTest) -> tuple[str, ...]:
    return tuple(
        environment.nome for environment in app.session_state[ENVIRONMENTS_STATE_KEY]
    )
