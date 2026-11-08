"""Beta-readiness smoke tests for the Streamlit MVP."""

from __future__ import annotations

import runpy
from pathlib import Path

from streamlit_app_test_helpers import (
    click_button,
    download_button_labels,
    export_current_project_json,
    label_key,
    metric_value,
    set_text_input,
    start_app,
    text_contains,
    visible_texts,
)

PROJECT_ROOT = Path(__file__).resolve().parents[3]
STREAMLIT_APP_SOURCE = (
    PROJECT_ROOT / "src" / "eletrocopilot" / "presentation" / "streamlit" / "app.py"
)
PRODUCTION_PATHS = (
    PROJECT_ROOT / "streamlit_app.py",
    PROJECT_ROOT / "src" / "eletrocopilot",
)
CSV_BUTTONS = {
    "baixar quadro de cargas csv",
    "baixar circuitos csv",
    "baixar correntes de referencia csv",
    "baixar materiais csv",
}


def test_streamlit_entrypoint_is_importable_without_running_server() -> None:
    namespace = runpy.run_path(
        str(PROJECT_ROOT / "streamlit_app.py"),
        run_name="streamlit_app_import_test",
    )

    assert callable(namespace["main"])


def test_beta_dependency_contract_uses_uv_lock_without_requirements_txt() -> None:
    ci_source = (PROJECT_ROOT / ".github" / "workflows" / "ci.yml").read_text(
        encoding="utf-8"
    )

    assert (PROJECT_ROOT / "pyproject.toml").is_file()
    assert (PROJECT_ROOT / "uv.lock").is_file()
    assert not (PROJECT_ROOT / "requirements.txt").exists()
    assert (PROJECT_ROOT / "streamlit_app.py").is_file()
    assert "uv sync --frozen --group dev" in ci_source
    assert 'uv run --frozen python -c "import streamlit_app"' in ci_source


def test_beta_identification_and_fictitious_data_notice_are_visible_once() -> None:
    app = start_app()
    rendered_text = "\n".join(visible_texts(app))

    assert text_contains(app, "Versão beta para testes")
    assert text_contains(app, "Use somente dados fictícios")
    assert rendered_text.count("Versão beta para testes") == 1
    assert rendered_text.count("Use somente dados fictícios") == 1
    assert app.exception == []


def test_beta_title_and_result_states_keep_correct_utf8_text() -> None:
    app = start_app()
    title_values = {str(title.value) for title in app.title}
    mojibake_nao_gerados = "N" + chr(0x00C3) + chr(0x00A3) + "o gerados"
    double_mojibake_nao_gerados = (
        "N" + chr(0x00C3) + chr(0x0192) + chr(0x00C2) + chr(0x00A3) + "o gerados"
    )

    assert "EletroCopilot - MVP acadêmico" in title_values
    assert "EletroCopilot - MVP acadêmico local" not in title_values
    assert metric_value(app, "resultados") == "Não gerados"
    assert metric_value(app, "resultados") != mojibake_nao_gerados
    assert metric_value(app, "resultados") != double_mojibake_nao_gerados

    app = click_button(app, "carregar exemplo residencial")
    app = click_button(app, "gerar resultados do projeto")

    assert metric_value(app, "resultados") == "Atualizados"

    app = set_text_input(app, "nome do projeto", "Projeto beta alterado")

    assert metric_value(app, "resultados") == "Desatualizados"
    assert app.exception == []


def test_beta_smoke_flow_keeps_example_json_csv_reports_and_stale_blocking() -> None:
    app = start_app()

    app = click_button(app, "carregar exemplo residencial")
    app = click_button(app, "gerar resultados do projeto")

    assert label_key(metric_value(app, "resultados")) == "atualizados"
    assert text_contains(app, "visualizações preliminares")
    assert text_contains(app, "memorial descritivo e de cálculo preliminar")
    assert text_contains(app, "levantamento preliminar de pontos, cargas e circuitos")
    assert text_contains(app, "relatório preliminar do projeto elétrico")
    assert download_button_labels(app) >= CSV_BUTTONS
    assert "exportar projeto json" in download_button_labels(app)

    app = set_text_input(app, "nome do projeto", "Projeto beta alterado")

    assert label_key(metric_value(app, "resultados")) == "desatualizados"
    assert text_contains(app, "ficam ocultos até uma nova geração")
    assert not (download_button_labels(app) & CSV_BUTTONS)
    assert "exportar projeto json" in download_button_labels(app)
    assert app.exception == []


def test_beta_state_is_not_exported_to_json() -> None:
    app = start_app()
    app = click_button(app, "carregar exemplo residencial")

    payload = export_current_project_json(app).lower()

    assert "beta" not in payload
    assert "session_state" not in payload
    assert "resultado" not in payload


def test_assets_and_streamlit_configuration_required_for_beta_exist() -> None:
    assert (PROJECT_ROOT / "assets" / "README.md").is_file()
    assert (PROJECT_ROOT / ".streamlit" / "config.toml").is_file()
    assert not (PROJECT_ROOT / ".streamlit" / "secrets.toml").exists()


def test_production_code_has_no_windows_absolute_paths_or_local_workspace_names() -> (
    None
):
    forbidden_fragments = (
        "C:\\",
        "C:/",
        "Users\\",
        "Desktop",
        "Projeto integrador",
    )

    for path in _production_python_files():
        source = path.read_text(encoding="utf-8")
        assert all(fragment not in source for fragment in forbidden_fragments), path


def test_streamlit_smoke_does_not_require_secrets_or_external_services() -> None:
    forbidden_fragments = (
        "st.secrets",
        "openai",
        "fastapi",
        "sqlalchemy.create_engine",
        "requests.",
        "httpx.",
    )

    for path in _production_python_files():
        source = path.read_text(encoding="utf-8").lower()
        assert all(fragment not in source for fragment in forbidden_fragments), path


def test_streamlit_source_keeps_mobile_smoke_with_app_test_boundaries() -> None:
    source = STREAMLIT_APP_SOURCE.read_text(encoding="utf-8")
    app = start_app()

    assert "use_container_width" not in source
    assert "unsafe_allow_html=True" not in source
    assert text_contains(app, "Versão beta para testes")
    assert app.exception == []


def test_streamlit_production_interface_sources_have_no_known_mojibake() -> None:
    forbidden_fragments = (
        "N" + chr(0x00C3),
        chr(0x00C3) + chr(0x0192),
        chr(0x00C3) + chr(0x201A),
        chr(0xFFFD),
        "N" + chr(0x00C3) + chr(0x00A3) + "o gerados",
        "N" + chr(0x00C3) + chr(0x0192) + chr(0x00C2) + chr(0x00A3) + "o gerados",
    )
    interface_path = (
        PROJECT_ROOT / "src" / "eletrocopilot" / "presentation" / "streamlit"
    )

    for path in sorted(interface_path.rglob("*.py")):
        source = path.read_text(encoding="utf-8")
        assert all(fragment not in source for fragment in forbidden_fragments), path


def _production_python_files() -> tuple[Path, ...]:
    files: list[Path] = []
    for path in PRODUCTION_PATHS:
        if path.is_file():
            files.append(path)
        else:
            files.extend(sorted(path.rglob("*.py")))
    return tuple(files)
