"""Streamlit journey tests for the residential project review screen."""

from __future__ import annotations

import unicodedata

from streamlit_app_test_helpers import (
    add_environment,
    generate_results,
    metric_value,
    result,
    start_app,
    text_contains,
)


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


def test_review_screen_exposes_traceability_without_certification_claim() -> None:
    app = start_app()
    app = add_environment(app, "Sala")
    app = generate_results(app)
    review = result(app).revisao

    assert text_contains(app, review.ruleset_version)
    assert text_contains(app, review.ruleset_status_rotulo)
    assert text_contains(app, "Fingerprint")
    assert text_contains(app, "rastreabilidade")
    assert text_contains(
        app,
        "n\u00e3o representa certifica\u00e7\u00e3o",
    )
    assert app.exception == []


def test_review_screen_presents_the_pre_24a_gate_as_historical_marker() -> None:
    app = start_app()
    app = add_environment(app, "Sala")
    app = generate_results(app)
    gate = result(app).governance_gate
    assert text_contains(app, "Marco histórico da fundação")
    assert text_contains(
        app,
        "não define a próxima fase do desenvolvimento",
    )
    assert text_contains(app, gate.status_rotulo)
    # manter referência à revisão humana / professor no checkpoint histórico
    assert text_contains(app, "acompanhamento do professor")
    # garantir que não apareça a frase que indica pendência operacional futura
    assert not text_contains(app, "A Fase 24A deve aguardar")
    metrics = {
        unicodedata.normalize("NFC", metric.label).casefold(): metric.value
        for metric in app.metric
        if metric.label
    }
    assert metrics["verifica\u00e7\u00f5es do marco aprovadas"] == str(gate.aprovadas)
    assert metrics["verifica\u00e7\u00f5es do marco pendentes"] == str(gate.pendentes)
    assert metrics["verifica\u00e7\u00f5es do marco bloqueadas"] == str(gate.bloqueadas)
    assert app.exception == []
