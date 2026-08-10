# Tests for the professor demonstration visual refinement.

from __future__ import annotations

from streamlit_app_test_helpers import (
    add_environment,
    generate_results,
    start_app,
    text_contains,
)

from eletrocopilot.presentation.streamlit.app import (
    _compact_markdown_headings,
)


def test_compact_markdown_headings_preserves_fenced_code() -> None:
    source = (
        "# Documento\n\n"
        "## Seção\n\n"
        "### Subseção\n\n"
        "```text\n"
        "# conteúdo técnico preservado\n"
        "```\n"
    )

    assert _compact_markdown_headings(source) == (
        "## Documento\n\n"
        "### Seção\n\n"
        "#### Subseção\n\n"
        "```text\n"
        "# conteúdo técnico preservado\n"
        "```\n"
    )


def test_generated_results_show_visible_progress_for_professor() -> None:
    app = start_app()
    app = add_environment(app, "Sala")
    app = generate_results(app)

    assert text_contains(
        app,
        "Progresso visível para acompanhamento",
    )
    assert text_contains(
        app,
        "ligação de cada circuito",
    )
    assert text_contains(
        app,
        "balanceamento automático",
    )
    metric_labels = {metric.label for metric in app.metric if metric.label is not None}
    assert "Ambientes processados" in metric_labels

    expander_labels = {
        expander.label for expander in app.expander if expander.label is not None
    }
    assert "Detalhes dos bloqueios" in expander_labels
    assert app.exception == []
