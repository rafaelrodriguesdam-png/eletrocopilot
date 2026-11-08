"""Safe unexpected error presentation tests for the Streamlit MVP."""

from __future__ import annotations

import logging
from io import StringIO
from typing import Any, cast

import pytest
from streamlit.testing.v1 import AppTest
from streamlit_app_test_helpers import (
    PROJECT_ROOT,
    RESULT_STATE_KEY,
    add_environment,
    download_button_labels,
    environment_names,
    export_current_project_json,
    generate_results,
    generated_signature,
    import_uploaded_json,
    result,
    start_app,
    text_contains,
    upload_json,
    visible_texts,
)

import eletrocopilot.presentation.streamlit.app as streamlit_app_module
from eletrocopilot.presentation.error_handling import (
    PresentationOperation,
    log_unexpected_presentation_error,
    safe_unexpected_error_message,
)
from eletrocopilot.presentation.streamlit.json_local import MAX_JSON_UPLOAD_BYTES

SENSITIVE_RUNTIME = (
    "SECRET_TOKEN=abc123 C:\\Users\\Rafael\\projeto.json "
    "/home/app/private/project.json conteudo_confidencial"
)
SENSITIVE_VALUE = "/home/app/private/project.json conteudo_confidencial"
SENSITIVE_KEY = "nome_interno_da_chave"
FORBIDDEN_VISIBLE_FRAGMENTS = (
    "SECRET_TOKEN",
    "abc123",
    "C:\\Users",
    "/home/app",
    "RuntimeError",
    "ValueError",
    "KeyError",
    "traceback",
    "Traceback",
    "conteudo_confidencial",
    "conteúdo_confidencial",
    SENSITIVE_RUNTIME,
    SENSITIVE_VALUE,
    SENSITIVE_KEY,
)
CSV_BUTTONS = {
    "baixar quadro de cargas csv",
    "baixar circuitos csv",
    "baixar correntes de referencia csv",
    "baixar materiais csv",
}


def test_safe_error_policy_logs_suppressed_details_without_exception_data() -> None:
    log_stream = StringIO()
    handler = logging.StreamHandler(log_stream)
    handler.setFormatter(logging.Formatter("%(levelname)s:%(name)s:%(message)s"))
    logger = logging.getLogger("eletrocopilot.tests.safe_errors")
    old_handlers = logger.handlers
    old_level = logger.level
    old_propagate = logger.propagate
    logger.handlers = [handler]
    logger.setLevel(logging.ERROR)
    logger.propagate = False

    try:
        try:
            raise RuntimeError(SENSITIVE_RUNTIME)
        except RuntimeError as exc:
            log_unexpected_presentation_error(
                PresentationOperation.GENERATE_RESULTS,
                exc,
                logger=logger,
            )
    finally:
        logger.handlers = old_handlers
        logger.setLevel(old_level)
        logger.propagate = old_propagate

    handler.flush()
    formatted_log = log_stream.getvalue()

    assert "operation=generate_results" in formatted_log
    assert "details_suppressed=true" in formatted_log
    for fragment in FORBIDDEN_VISIBLE_FRAGMENTS:
        assert fragment not in formatted_log


def test_generate_unexpected_error_shows_safe_message_without_details(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def raise_unexpected(*_args: object, **_kwargs: object) -> object:
        raise RuntimeError(SENSITIVE_RUNTIME)

    monkeypatch.setattr(
        streamlit_app_module,
        "execute_streamlit_mvp_flow",
        raise_unexpected,
    )

    app = start_app()
    app = add_environment(app, "Sala")
    app = generate_results(app)

    assert RESULT_STATE_KEY not in app.session_state
    assert text_contains(app, "erro inesperado")
    assert text_contains(app, "dados cadastrados foram preservados")
    _assert_safe_ui(app)


def test_generate_unexpected_error_preserves_previous_result_and_signature(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    app = _generated_app()
    previous_result = result(app)
    previous_signature = generated_signature(app)
    assert previous_signature is not None

    def raise_unexpected(*_args: object, **_kwargs: object) -> object:
        raise RuntimeError(SENSITIVE_RUNTIME)

    monkeypatch.setattr(
        streamlit_app_module,
        "execute_streamlit_mvp_flow",
        raise_unexpected,
    )

    app = generate_results(app)

    assert app.session_state[RESULT_STATE_KEY] == previous_result
    assert generated_signature(app) == previous_signature
    assert text_contains(app, "erro inesperado")
    _assert_safe_ui(app)


def test_json_import_unexpected_error_preserves_current_state(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    app = start_app()
    app = add_environment(app, "Sala preservada")
    payload = export_current_project_json(app)
    previous_names = environment_names(app)

    def raise_unexpected(_payload: bytes) -> object:
        raise ValueError(SENSITIVE_VALUE)

    monkeypatch.setattr(
        streamlit_app_module,
        "import_streamlit_project_bundle_from_json",
        raise_unexpected,
    )

    app = upload_json(app, payload, name="valido.json")
    app = import_uploaded_json(app)

    assert environment_names(app) == previous_names
    assert not text_contains(app, "importado com sucesso")
    assert text_contains(app, "erro inesperado")
    assert text_contains(app, "projeto atual foi preservado")
    _assert_safe_ui(app)


def test_json_export_unexpected_error_does_not_create_download_button(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    app = start_app()
    app = add_environment(app, "Sala")

    def raise_unexpected(_project_input: object) -> str:
        raise RuntimeError(SENSITIVE_RUNTIME)

    monkeypatch.setattr(
        streamlit_app_module,
        "export_streamlit_project_to_json",
        raise_unexpected,
    )
    app = app.run(timeout=20)

    assert "exportar projeto json" not in download_button_labels(app)
    assert text_contains(app, "erro inesperado")
    assert text_contains(app, "nenhum arquivo foi gerado")
    _assert_safe_ui(app)


def test_csv_unexpected_error_does_not_create_partial_download_buttons(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    app = _generated_app()

    def raise_unexpected(_result: object) -> bytes:
        raise KeyError(SENSITIVE_KEY)

    monkeypatch.setattr(
        streamlit_app_module,
        "export_load_forecast_csv",
        raise_unexpected,
    )
    app = app.run(timeout=20)

    assert not (download_button_labels(app) & CSV_BUTTONS)
    assert text_contains(app, "erro inesperado")
    assert text_contains(app, "nenhum arquivo csv foi gerado")
    _assert_safe_ui(app)


@pytest.mark.parametrize(
    ("result_field", "operation", "safe_fragment"),
    (
        (
            "memorial_markdown",
            PresentationOperation.RENDER_MEMORIAL,
            "exibir o memorial",
        ),
        (
            "lista_materiais_markdown",
            PresentationOperation.RENDER_MATERIALS,
            "exibir a lista de materiais",
        ),
        (
            "relatorio_consolidado_markdown",
            PresentationOperation.RENDER_CONSOLIDATED_REPORT,
            "exibir o relatorio consolidado",
        ),
    ),
)
def test_report_markdown_unexpected_error_shows_safe_message(
    monkeypatch: pytest.MonkeyPatch,
    result_field: str,
    operation: PresentationOperation,
    safe_fragment: str,
) -> None:
    app = _generated_app()
    target_markdown = streamlit_app_module._compact_markdown_headings(
        getattr(result(app), result_field)
    )
    streamlit_module = cast(Any, streamlit_app_module).st
    original_markdown = streamlit_module.markdown

    def raise_on_target(value: object, *args: Any, **kwargs: Any) -> Any:
        if value == target_markdown:
            raise RuntimeError(SENSITIVE_RUNTIME)
        return original_markdown(value, *args, **kwargs)

    monkeypatch.setattr(streamlit_module, "markdown", raise_on_target)

    app = app.run(timeout=20)

    assert safe_unexpected_error_message(operation) in _visible_text(app)
    assert text_contains(app, safe_fragment)
    _assert_safe_ui(app)


def test_expected_json_validation_error_remains_specific() -> None:
    app = start_app()
    app = upload_json(
        app,
        b"x" * (MAX_JSON_UPLOAD_BYTES + 1),
        name="grande.json",
    )
    app = import_uploaded_json(app)

    assert text_contains(app, "1 mib")
    assert text_contains(app, "revise os dados informados antes de continuar")
    assert not text_contains(app, "erro inesperado")
    _assert_safe_ui(app)


def test_production_presentation_does_not_use_streamlit_exception() -> None:
    presentation_root = PROJECT_ROOT / "src" / "eletrocopilot" / "presentation"

    for source_path in presentation_root.rglob("*.py"):
        source = source_path.read_text(encoding="utf-8")
        assert "st.exception" not in source, source_path
        assert "logger.exception" not in source, source_path
        assert "exc_info=True" not in source, source_path


def _generated_app() -> AppTest:
    app = start_app()
    app = add_environment(app, "Sala")
    return generate_results(app)


def _assert_safe_ui(app: AppTest) -> None:
    text = _visible_text(app)
    for fragment in FORBIDDEN_VISIBLE_FRAGMENTS:
        assert fragment not in text
    assert app.exception == []


def _visible_text(app: AppTest) -> str:
    return "\n".join(visible_texts(app))
