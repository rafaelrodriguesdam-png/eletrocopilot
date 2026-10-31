"""Expanded validation and error journey tests for the Streamlit MVP."""

from __future__ import annotations

import json

from streamlit_app_test_helpers import (
    add_environment,
    add_specific_load,
    click_button,
    environment_names,
    export_current_project_json,
    generate_results,
    import_uploaded_json,
    specific_load_count,
    start_app,
    text_contains,
    upload_json,
)


def test_invalid_environment_is_rejected_without_changing_state() -> None:
    app = start_app()

    app = add_environment(app, "   ", area_m2=0.0, perimeter_m=0.0)

    assert environment_names(app) == ()
    assert text_contains(app, "revise os dados informados antes de continuar")
    assert text_contains(app, "nome")
    assert text_contains(app, "area")
    assert text_contains(app, "perimetro")
    assert app.success == []
    assert app.exception == []


def test_invalid_specific_load_is_rejected_without_changing_state() -> None:
    app = start_app()
    app = add_environment(app, "Sala")

    app = add_specific_load(app, "   ", 0.0, quantity=0, voltage_v=0.0)

    assert environment_names(app) == ("Sala",)
    assert specific_load_count(app) == 0
    assert text_contains(app, "revise os dados informados antes de continuar")
    assert text_contains(app, "nome")
    assert text_contains(app, "potencia")
    assert text_contains(app, "quantidade")
    assert text_contains(app, "tensao")
    assert app.success == []
    assert app.exception == []


def test_generate_results_without_environments_shows_visible_error() -> None:
    app = start_app()

    app = generate_results(app)

    assert environment_names(app) == ()
    assert "eletrocopilot_streamlit_result" not in app.session_state
    assert text_contains(app, "revise os dados informados antes de continuar")
    assert text_contains(app, "ambientes")
    assert app.exception == []


def test_invalid_json_import_keeps_previous_project_and_visible_error() -> None:
    app = start_app()
    app = add_environment(app, "Sala preservada")
    before_payload = export_current_project_json(app)
    before_names = environment_names(app)

    invalid_payload = json.loads(before_payload)
    del invalid_payload["schema_version"]

    app = upload_json(app, json.dumps(invalid_payload), name="sem-versao.json")
    app = import_uploaded_json(app)

    assert environment_names(app) == before_names
    assert text_contains(app, "revise os dados informados antes de continuar")
    assert text_contains(app, "versao do json")
    assert not text_contains(app, "importado com sucesso")
    assert app.exception == []


def test_malformed_json_import_keeps_previous_project_and_can_recover() -> None:
    app = start_app()
    app = add_environment(app, "Sala preservada")
    valid_payload = export_current_project_json(app)

    app = upload_json(app, "{", name="malformado.json")
    app = import_uploaded_json(app)

    assert environment_names(app) == ("Sala preservada",)
    assert text_contains(app, "arquivo json malformado")
    assert "eletrocopilot_streamlit_result" not in app.session_state

    app = upload_json(app, valid_payload, name="valido.json")
    app = import_uploaded_json(app)

    assert not text_contains(app, "projeto json importado com sucesso")
    app = click_button(app, "confirmar substituicao")

    assert environment_names(app) == ("Sala preservada",)
    assert text_contains(app, "projeto json importado com sucesso")
    assert app.exception == []
