"""Regression tests for the Streamlit reports page."""

from __future__ import annotations

import re

from pytest import MonkeyPatch
from streamlit.testing.v1 import AppTest
from streamlit_app_test_helpers import (
    add_environment,
    download_button_labels,
    generate_results,
    start_app,
    text_contains,
)

_PAGE_ROOT = "src/eletrocopilot/presentation/streamlit/pages"
_PDF_PANEL_KEY = "eletrocopilot_memorial_pdf_panel"
_PDF_BUTTON = "baixar memorial pdf"

CSV_BUTTONS = {
    "baixar quadro de cargas csv",
    "baixar circuitos csv",
    "baixar correntes de referencia csv",
    "baixar materiais csv",
}


def _open_reports_page(app: AppTest) -> AppTest:
    return app.switch_page(f"{_PAGE_ROOT}/reports.py").run(timeout=20)


def _open_environments_page(app: AppTest) -> AppTest:
    return app.switch_page(f"{_PAGE_ROOT}/environments.py").run(timeout=20)


def test_reports_page_keeps_json_available_before_results() -> None:
    app = start_app()
    app = add_environment(app, "Sala")

    app = _open_reports_page(app)

    downloads = download_button_labels(app)

    assert "exportar projeto json" in downloads
    assert downloads.isdisjoint(CSV_BUTTONS)
    assert _PDF_BUTTON not in downloads
    assert text_contains(
        app,
        "csv, memorial, materiais e relatorio ficam disponiveis",
    )
    assert app.exception == []


def test_reports_page_exposes_derived_outputs_for_fresh_results() -> None:
    app = start_app()
    app = add_environment(app, "Sala")
    app = generate_results(app)

    app = _open_reports_page(app)

    downloads = download_button_labels(app)

    assert "exportar projeto json" in downloads
    assert downloads >= CSV_BUTTONS

    assert text_contains(
        app,
        "memorial descritivo e de calculo preliminar",
    )
    assert text_contains(
        app,
        "relatorio preliminar do projeto eletrico",
    )
    assert app.exception == []


def test_reports_page_hides_derived_outputs_when_results_are_stale() -> None:
    app = start_app()
    app = add_environment(app, "Sala")
    app = generate_results(app)

    app = _open_environments_page(app)
    app = add_environment(app, "Quarto")

    app = _open_reports_page(app)

    downloads = download_button_labels(app)

    assert "exportar projeto json" in downloads
    assert downloads.isdisjoint(CSV_BUTTONS)
    assert _PDF_BUTTON not in downloads

    assert text_contains(
        app,
        "os dados do projeto foram alterados após a última geração",
    )
    assert any(
        link.proto.label == "Ir para Resultados" for link in app.get("page_link")
    )

    assert not text_contains(
        app,
        "memorial descritivo e de calculo preliminar",
    )

    assert not text_contains(
        app,
        "relatorio preliminar do projeto eletrico",
    )

    assert app.exception == []


def test_reports_page_preserves_environment_name_in_ledger() -> None:
    app = start_app()
    app = add_environment(app, "Sala de estar... | teste")
    app = generate_results(app)
    app = _open_reports_page(app)

    markdown = "\n".join(element.value for element in app.markdown)
    assert r"Previsao de carga - Sala de estar... \| teste" in markdown
    assert "Sala de estár" not in markdown
    assert app.exception == []


def test_reports_page_identifies_generation_time_as_utc() -> None:
    app = start_app()
    app = add_environment(app, "Sala fictícia EC-05")
    app = generate_results(app)
    app = _open_reports_page(app)

    markdown = "\n".join(element.value for element in app.markdown)
    assert re.search(r"Gerado em: \d{2}/\d{2}/\d{4} às \d{2}:\d{2} UTC\.", markdown)
    assert app.exception == []


def test_memorial_pdf_is_prepared_for_fresh_results_when_panel_opens() -> None:
    app = generate_results(add_environment(start_app(), "Sala fictícia"))
    app = _open_reports_page(app)

    assert _PDF_BUTTON not in download_button_labels(app)
    app.session_state[_PDF_PANEL_KEY] = True
    app = app.run(timeout=20)
    assert _PDF_BUTTON in download_button_labels(app)
    assert app.exception == []

    app = add_environment(_open_environments_page(app), "Quarto fictício")
    app = _open_reports_page(app)
    assert _PDF_BUTTON not in download_button_labels(app)
    assert app.exception == []


def test_memorial_pdf_failure_keeps_reports_and_csv_available(
    monkeypatch: MonkeyPatch,
) -> None:
    def fail_pdf(_: str) -> bytes:
        raise RuntimeError("Detalhe privado da falha")

    monkeypatch.setattr(
        "eletrocopilot.presentation.streamlit.app.build_memorial_pdf", fail_pdf
    )
    app = generate_results(add_environment(start_app(), "Sala fictícia"))
    app = _open_reports_page(app)
    app.session_state[_PDF_PANEL_KEY] = True
    app = app.run(timeout=20)

    assert any("O memorial na tela continua disponível" in e.value for e in app.error)
    assert not any("Detalhe privado da falha" in e.value for e in app.error)
    assert text_contains(app, "memorial descritivo e de calculo preliminar")
    assert download_button_labels(app) >= CSV_BUTTONS
    assert _PDF_BUTTON not in download_button_labels(app)
    assert app.exception == []
