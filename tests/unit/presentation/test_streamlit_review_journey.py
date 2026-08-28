"""Streamlit journey tests for review and advanced audit."""

from __future__ import annotations

import unicodedata

from streamlit.testing.v1 import AppTest
from streamlit_app_test_helpers import (
    add_environment,
    generate_results,
    markdown_values,
    metric_value,
    result,
    start_app,
    text_contains,
)

_PAGE_ROOT = "src/eletrocopilot/presentation/streamlit/pages"


def _open_page(
    app: AppTest,
    filename: str,
) -> AppTest:
    return app.switch_page(f"{_PAGE_ROOT}/{filename}").run(timeout=20)


def test_review_screen_appears_only_after_current_results() -> None:
    app = start_app()

    assert not text_contains(
        app,
        "Revis\u00e3o t\u00e9cnica do projeto",
    )

    app = add_environment(app, "Sala")
    app = generate_results(app)
    review = result(app).revisao

    assert text_contains(
        app,
        "Revis\u00e3o t\u00e9cnica do projeto",
    )
    assert text_contains(
        app,
        "n\u00e3o representa certifica\u00e7\u00e3o",
    )
    assert metric_value(app, "total de achados") == str(review.resumo.total)
    assert metric_value(app, "achados atendidos") == str(review.resumo.atendidos)
    assert metric_value(app, "achados bloqueados") == str(review.resumo.bloqueados)
    assert app.exception == []


def test_multipage_review_focuses_on_findings_not_advanced_audit() -> None:
    app = start_app()
    app = add_environment(app, "Sala")
    app = generate_results(app)

    app = _open_page(app, "review.py")

    assert text_contains(
        app,
        "revisao normativa do escopo implementado",
    )
    assert not text_contains(
        app,
        "estado tecnico atual pos-24c",
    )
    assert "**Hash do ruleset**" not in markdown_values(app)
    assert not text_contains(
        app,
        "marco historico da fundacao",
    )
    assert app.exception == []


def test_audit_screen_exposes_traceability_without_certification_claim() -> None:
    app = start_app()
    app = add_environment(app, "Sala")
    app = generate_results(app)
    review = result(app).revisao

    app = _open_page(app, "audit.py")

    assert text_contains(app, review.ruleset_version)
    assert text_contains(app, review.ruleset_status_rotulo)
    assert text_contains(app, "Fingerprint")
    assert text_contains(app, "rastreabilidade")
    assert text_contains(
        app,
        "nao representam certificacao",
    )
    assert app.exception == []


def test_audit_screen_presents_pre_24a_gate_as_historical_marker() -> None:
    app = start_app()
    app = add_environment(app, "Sala")
    app = generate_results(app)
    gate = result(app).governance_gate

    app = _open_page(app, "audit.py")

    assert text_contains(
        app,
        "Marco historico da fundacao",
    )
    assert text_contains(
        app,
        "nao define a proxima fase do desenvolvimento",
    )
    assert text_contains(app, gate.status_rotulo)
    assert text_contains(
        app,
        "acompanhamento do professor",
    )
    assert not text_contains(
        app,
        "A Fase 24A deve aguardar",
    )

    metrics = {
        unicodedata.normalize(
            "NFC",
            metric.label,
        ).casefold(): metric.value
        for metric in app.metric
        if metric.label
    }

    assert metrics["verifica\u00e7\u00f5es do marco aprovadas"] == str(gate.aprovadas)

    assert metrics["verifica\u00e7\u00f5es do marco pendentes"] == str(gate.pendentes)

    assert metrics["verifica\u00e7\u00f5es do marco bloqueadas"] == str(gate.bloqueadas)

    assert app.exception == []
