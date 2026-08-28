"""Tests for the first Streamlit multipage navigation shell."""

from __future__ import annotations

import pytest
from streamlit_app_test_helpers import (
    PROJECT_NAME_STATE_KEY,
    add_environment,
    environment_names,
    generate_results,
    start_app,
)

_PAGE_ROOT = "src/eletrocopilot/presentation/streamlit/pages"


def test_default_page_preserves_legacy_application() -> None:
    app = start_app()

    labels = tuple(element.label for element in app.text_input)

    assert "Nome do projeto" in labels
    assert "Nome do ambiente" in labels
    assert app.exception == []


def test_project_page_reuses_existing_project_controls() -> None:
    app = start_app()

    app = app.switch_page(f"{_PAGE_ROOT}/project.py").run(timeout=20)

    text_labels = tuple(element.label for element in app.text_input)
    number_labels = tuple(element.label for element in app.number_input)
    button_labels = tuple(element.label for element in app.button)
    info_values = tuple(str(element.value) for element in app.info)

    assert "Nome do projeto" in text_labels
    assert "Nome do ambiente" not in text_labels
    assert "Tens\u00e3o padr\u00e3o (V)" in number_labels
    assert "Carregar exemplo residencial" in button_labels
    assert not any(
        "registrada na navegacao multipagina" in value for value in info_values
    )
    assert app.exception == []


def test_global_project_state_survives_page_switch() -> None:
    app = start_app()

    app = app.switch_page(f"{_PAGE_ROOT}/project.py").run(timeout=20)

    project_name = next(
        element for element in app.text_input if element.label == "Nome do projeto"
    )

    app = project_name.set_value("Projeto multipagina 24UX").run(timeout=20)

    assert app.session_state[PROJECT_NAME_STATE_KEY] == "Projeto multipagina 24UX"

    app = app.switch_page(f"{_PAGE_ROOT}/overview.py").run(timeout=20)

    assert app.session_state[PROJECT_NAME_STATE_KEY] == "Projeto multipagina 24UX"

    project_controls = tuple(
        element for element in app.text_input if element.label == "Nome do projeto"
    )

    assert len(project_controls) == 1
    assert project_controls[0].value == "Projeto multipagina 24UX"
    assert app.exception == []


def test_environments_page_reuses_existing_environment_controls() -> None:
    app = start_app()

    app = app.switch_page(f"{_PAGE_ROOT}/environments.py").run(timeout=20)

    text_labels = tuple(element.label for element in app.text_input)
    info_values = tuple(str(element.value) for element in app.info)

    assert "Nome do projeto" in text_labels
    assert "Nome do ambiente" in text_labels
    assert not any(
        "registrada na navegacao multipagina" in value for value in info_values
    )
    assert app.exception == []


def test_environment_state_survives_page_switch() -> None:
    app = start_app()

    app = app.switch_page(f"{_PAGE_ROOT}/environments.py").run(timeout=20)

    app = add_environment(
        app,
        "Sala multipagina",
    )

    assert environment_names(app) == ("Sala multipagina",)

    app = app.switch_page(f"{_PAGE_ROOT}/overview.py").run(timeout=20)

    assert environment_names(app) == ("Sala multipagina",)
    assert app.exception == []


@pytest.mark.parametrize(
    ("page_file", "expected_title"),
    (
        ("project.py", "Projeto"),
        ("environments.py", "Ambientes e cargas"),
        ("circuits.py", "Circuitos e fases"),
        ("results.py", "Resultados"),
        ("review.py", "Revisao tecnica"),
        ("reports.py", "Relatorios e exportacao"),
        ("audit.py", "Avancado / Auditoria"),
    ),
)
def test_file_backed_pages_are_switchable(
    page_file: str,
    expected_title: str,
) -> None:
    app = start_app()

    app = app.switch_page(f"{_PAGE_ROOT}/{page_file}").run(timeout=20)

    titles = tuple(element.value for element in app.title)

    assert expected_title in titles
    assert app.exception == []


def test_results_page_exposes_generation_flow() -> None:
    app = start_app()

    app = app.switch_page(f"{_PAGE_ROOT}/results.py").run(timeout=20)

    button_labels = {element.label for element in app.button}

    assert "Gerar resultados do projeto" in button_labels
    assert any(
        "Os resultados ainda n\u00e3o foram gerados" in element.value
        for element in app.info
    )
    assert app.exception == []


def test_results_page_is_not_placeholder() -> None:
    app = start_app()

    app = app.switch_page(f"{_PAGE_ROOT}/results.py").run(timeout=20)

    visible_info = " ".join(element.value for element in app.info).casefold()

    assert "registrada na navegacao multipagina" not in visible_info
    assert "registrada na navega\u00e7\u00e3o multipagina" not in visible_info
    assert app.exception == []


def test_circuits_page_requires_current_results() -> None:
    app = start_app()

    app = app.switch_page(f"{_PAGE_ROOT}/circuits.py").run(timeout=20)

    visible_info = " ".join(element.value for element in app.info)

    assert "circuitos ainda nao estao disponiveis" in (visible_info.casefold())
    assert app.exception == []


def test_circuits_page_renders_generated_circuits() -> None:
    app = start_app()

    app = add_environment(
        app,
        "Sala multipagina",
    )

    app = generate_results(app)

    app = app.switch_page(f"{_PAGE_ROOT}/circuits.py").run(timeout=20)

    metric_labels = {element.label for element in app.metric}

    assert (
        "Plano de ligacoes"
        in {
            label.replace("\u00e7", "c").replace("\u00f5", "o").replace("\u00f5", "o")
            for label in metric_labels
        }
        or "Plano de liga\u00e7\u00f5es" in metric_labels
    )

    assert len(app.dataframe) >= 1
    assert app.exception == []


def test_circuits_page_is_not_placeholder() -> None:
    app = start_app()

    app = app.switch_page(f"{_PAGE_ROOT}/circuits.py").run(timeout=20)

    visible_info = " ".join(element.value for element in app.info).casefold()

    assert "registrada na navegacao multipagina" not in visible_info
    assert "registrada na navega\u00e7\u00e3o multipagina" not in visible_info
    assert app.exception == []


def test_review_page_requires_current_results() -> None:
    app = start_app()

    app = app.switch_page(f"{_PAGE_ROOT}/review.py").run(timeout=20)

    visible_info = " ".join(element.value for element in app.info).casefold()

    assert "revisao tecnica ainda nao esta disponivel" in visible_info
    assert app.exception == []


def test_review_page_can_open_without_visiting_circuits() -> None:
    app = start_app()

    app = add_environment(
        app,
        "Sala revisao multipagina",
    )

    app = generate_results(app)

    # A pagina Circuitos nao e visitada antes desta troca.
    app = app.switch_page(f"{_PAGE_ROOT}/review.py").run(timeout=20)

    metric_labels = {element.label for element in app.metric}

    assert "Total de achados" in metric_labels
    assert "Corrente conforme ligação" not in metric_labels
    assert app.exception == []


def test_review_page_is_not_placeholder() -> None:
    app = start_app()

    app = app.switch_page(f"{_PAGE_ROOT}/review.py").run(timeout=20)

    visible_info = " ".join(element.value for element in app.info).casefold()

    assert "registrada na navegacao multipagina" not in visible_info
    assert "registrada na navega\u00e7\u00e3o multipagina" not in visible_info
    assert app.exception == []
