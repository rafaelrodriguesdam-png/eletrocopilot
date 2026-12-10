"""Registration, composition review and JSON compatibility for circuit lengths."""

from __future__ import annotations

import json
from dataclasses import replace
from decimal import Decimal
from pathlib import Path, PurePosixPath
from unittest.mock import patch

import pytest
from jsonschema import Draft202012Validator
from streamlit.runtime.memory_media_file_storage import MemoryMediaFileStorage
from streamlit_app_test_helpers import (
    add_environment,
    click_button,
    generate_results,
    import_uploaded_json,
    start_app,
    text_contains,
    upload_json,
)

from eletrocopilot.domain.value_objects import ComprimentoM
from eletrocopilot.presentation.streamlit.app import _CIRCUIT_LENGTHS_STATE_KEY
from eletrocopilot.presentation.streamlit.demo import build_residential_demo_input
from eletrocopilot.presentation.streamlit.flow import (
    StreamlitCircuitLengthInput,
    StreamlitInputValidationError,
)
from eletrocopilot.presentation.streamlit.json_local import (
    build_streamlit_project_json_data,
    export_streamlit_project_to_json,
    import_streamlit_project_from_json,
)

_PAGE = "src/eletrocopilot/presentation/streamlit/pages/"
_LENGTH = StreamlitCircuitLengthInput(
    "CIR-ILU-01", "a" * 64, ComprimentoM(Decimal("18.25"))
)


def test_lengths_round_trip_and_are_optional_for_older_projects() -> None:
    demo = build_residential_demo_input()
    project = replace(demo, comprimentos_circuitos=(_LENGTH,))
    payload = export_streamlit_project_to_json(project)
    assert import_streamlit_project_from_json(payload) == project

    schema_path = (
        Path(__file__).resolve().parents[3]
        / "schemas/eletrocopilot-project-1.7.schema.json"
    )
    Draft202012Validator(json.loads(schema_path.read_text())).validate(
        json.loads(payload)
    )

    prior = build_streamlit_project_json_data(demo)
    prior["schema_version"] = "1.4"
    assert import_streamlit_project_from_json(json.dumps(prior)) == demo


@pytest.mark.parametrize("value", ["0", "-18.25", "NaN", True])
def test_invalid_length_is_rejected_at_import(value: object) -> None:
    data = build_streamlit_project_json_data(build_residential_demo_input())
    data["comprimentos_circuitos"] = [
        {
            "identificacao_circuito": _LENGTH.identificacao_circuito,
            "assinatura_composicao": _LENGTH.assinatura_composicao,
            "comprimento_m": value,
        }
    ]
    with pytest.raises(StreamlitInputValidationError, match="comprimentos_circuitos"):
        import_streamlit_project_from_json(json.dumps(data))


def test_duplicate_lengths_for_same_circuit_are_rejected() -> None:
    project = replace(build_residential_demo_input(), comprimentos_circuitos=(_LENGTH,))
    data = json.loads(export_streamlit_project_to_json(project))
    data["comprimentos_circuitos"] *= 2
    with pytest.raises(StreamlitInputValidationError, match="apenas um comprimento"):
        import_streamlit_project_from_json(json.dumps(data))


def test_editor_saves_decimal_and_requires_review_after_composition_changes() -> None:
    app = generate_results(add_environment(start_app(), "Sala"))
    app = app.switch_page(_PAGE + "circuits.py").run()
    field = next(item for item in app.text_input if item.label == "Comprimento (m)")
    field.set_value("18,25")
    app = click_button(app, "salvar comprimento")

    (declared,) = app.session_state[_CIRCUIT_LENGTHS_STATE_KEY]
    assert declared.comprimento_m == ComprimentoM(Decimal("18.25"))
    assert text_contains(app, "comprimento salvo")

    app = add_environment(
        app.switch_page(_PAGE + "environments.py").run(),
        "Quarto",
    )
    app = generate_results(app.switch_page(_PAGE + "overview.py").run())
    app = app.switch_page(_PAGE + "circuits.py").run()
    assert text_contains(app, "comprimento anterior: 18,25 m")
    field = next(item for item in app.text_input if item.label == "Comprimento (m)")
    assert field.value == ""
    field.set_value("21")
    app = click_button(app, "salvar comprimento")
    (reviewed,) = app.session_state[_CIRCUIT_LENGTHS_STATE_KEY]
    assert declared.assinatura_composicao != reviewed.assinatura_composicao
    assert reviewed.comprimento_m == ComprimentoM(Decimal("21"))
    app = click_button(app, "remover comprimento")
    assert app.session_state[_CIRCUIT_LENGTHS_STATE_KEY] == ()
    assert app.exception == []


def test_json_download_and_import_keep_the_saved_length() -> None:
    app = generate_results(add_environment(start_app(), "Sala"))
    app = app.switch_page(_PAGE + "circuits.py").run()
    next(item for item in app.text_input if item.label == "Comprimento (m)").set_value(
        "18.25"
    )
    app = click_button(app, "salvar comprimento")
    (saved,) = app.session_state[_CIRCUIT_LENGTHS_STATE_KEY]

    storage = MemoryMediaFileStorage("/mock/media")
    with patch(
        "streamlit.testing.v1.app_test.MemoryMediaFileStorage", return_value=storage
    ):
        app = app.switch_page(_PAGE + "reports.py").run()
    button = next(
        item.proto
        for item in app.get("download_button")
        if item.proto.label == "Exportar projeto JSON"
    )
    payload = storage.get_file(PurePosixPath(button.url).name).content
    assert import_streamlit_project_from_json(payload).comprimentos_circuitos == (
        saved,
    )

    imported = import_uploaded_json(upload_json(start_app(), payload))
    assert imported.session_state[_CIRCUIT_LENGTHS_STATE_KEY] == (saved,)
    imported = generate_results(imported).switch_page(_PAGE + "circuits.py").run()
    field = next(
        item for item in imported.text_input if item.label == "Comprimento (m)"
    )
    assert field.value == "18,25"
    assert imported.exception == []
