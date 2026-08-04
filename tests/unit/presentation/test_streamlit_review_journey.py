"""Streamlit journey tests for the residential project review screen."""

from __future__ import annotations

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
