"""Regression tests for the Streamlit advanced audit page."""

from __future__ import annotations

from streamlit.testing.v1 import AppTest
from streamlit_app_test_helpers import (
    add_environment,
    generate_results,
    start_app,
    text_contains,
)

_PAGE_ROOT = "src/eletrocopilot/presentation/streamlit/pages"


def _open_audit_page(app: AppTest) -> AppTest:
    return app.switch_page(f"{_PAGE_ROOT}/audit.py").run(timeout=20)


def _open_environments_page(app: AppTest) -> AppTest:
    return app.switch_page(f"{_PAGE_ROOT}/environments.py").run(timeout=20)


def test_audit_page_requires_generated_results() -> None:
    app = start_app()
    app = add_environment(app, "Sala")

    app = _open_audit_page(app)

    assert text_contains(
        app,
        "a auditoria tecnica derivada ainda nao esta disponivel",
    )
    assert not text_contains(
        app,
        "estado tecnico atual pos-24c",
    )
    assert app.exception == []


def test_audit_page_rebuilds_state_without_visiting_circuits() -> None:
    app = start_app()
    app = add_environment(app, "Sala")
    app = generate_results(app)

    app = _open_audit_page(app)

    assert text_contains(
        app,
        "estado tecnico atual pos-24c",
    )
    assert text_contains(
        app,
        "fingerprints e digests",
    )
    assert text_contains(
        app,
        "hash do ruleset",
    )
    assert text_contains(
        app,
        "fingerprint do projeto",
    )
    assert text_contains(
        app,
        "marco historico da fundacao",
    )
    assert app.exception == []


def test_audit_page_blocks_derived_state_when_results_are_stale() -> None:
    app = start_app()
    app = add_environment(app, "Sala")
    app = generate_results(app)

    app = _open_environments_page(app)
    app = add_environment(app, "Quarto")

    app = _open_audit_page(app)

    assert text_contains(
        app,
        "os dados do projeto foram alterados após a última geração",
    )
    assert any(
        link.proto.label == "Ir para Resultados" for link in app.get("page_link")
    )
    assert not text_contains(
        app,
        "estado tecnico atual pos-24c",
    )
    assert not text_contains(
        app,
        "hash do ruleset",
    )
    assert app.exception == []
