"""Regression tests focused on Streamlit session_state and rerun behavior."""

from __future__ import annotations

from streamlit_app_test_helpers import (
    add_environment,
    add_specific_load,
    assert_no_residual_edit_state,
    button_disabled,
    click_button,
    demo_confirmation_pending,
    edit_target,
    environment_names,
    export_current_project_json,
    import_uploaded_json,
    selectbox_value,
    set_selectbox,
    set_text_input,
    specific_load_count,
    specific_load_names,
    start_app,
    upload_json,
)


def test_edit_modes_are_mutually_exclusive_and_cleared_after_save_or_cancel() -> None:
    app = start_app()
    app = add_environment(app, "Sala")
    app = add_specific_load(app, "Chuveiro", 5500.0)

    app = click_button(app, "editar ambiente selecionado")

    assert edit_target(app) == ("environment", 0, None)
    assert button_disabled(app, "editar ambiente selecionado")
    assert button_disabled(app, "remover ambiente selecionado")
    assert button_disabled(app, "adicionar carga especifica")
    assert button_disabled(app, "editar carga selecionada")

    app = click_button(app, "cancelar edicao")

    assert_no_residual_edit_state(app)

    app = click_button(app, "editar carga selecionada")

    assert edit_target(app) == ("load", 0, 0)
    assert button_disabled(app, "editar ambiente selecionado")
    assert button_disabled(app, "remover ambiente selecionado")
    assert button_disabled(app, "adicionar carga especifica")
    assert button_disabled(app, "editar carga selecionada")

    app = click_button(app, "cancelar edicao")

    assert_no_residual_edit_state(app)
    assert app.exception == []


def test_confirmed_demo_load_clears_edit_state_and_pending_confirmation() -> None:
    app = start_app()
    app = add_environment(app, "Sala")
    app = add_specific_load(app, "Forno", 2200.0)
    app = click_button(app, "editar carga selecionada")

    assert edit_target(app) == ("load", 0, 0)

    app = click_button(app, "carregar exemplo residencial")
    app = click_button(app, "confirmar carregamento")

    assert not demo_confirmation_pending(app)
    assert_no_residual_edit_state(app)
    assert len(environment_names(app)) >= 5
    assert specific_load_count(app) >= 1
    assert app.exception == []


def test_json_import_clears_pending_demo_confirmation_and_preserves_imported_data() -> (
    None
):
    app = start_app()
    app = add_environment(app, "Sala")
    app = add_specific_load(app, "Forno", 2200.0)
    payload = export_current_project_json(app)

    app = click_button(app, "carregar exemplo residencial")

    assert demo_confirmation_pending(app)

    app = upload_json(app, payload, name="manual.json")
    app = import_uploaded_json(app)

    assert demo_confirmation_pending(app)
    app = click_button(app, "confirmar substituicao")

    assert not demo_confirmation_pending(app)
    assert environment_names(app) == ("Sala",)
    assert specific_load_names(app) == ("Forno",)
    assert app.exception == []


def test_load_form_remains_reusable_after_remove_and_rerun() -> None:
    app = start_app()
    app = add_environment(app, "Sala")
    app = add_environment(app, "Quarto")

    assert selectbox_value(app, "ambiente da carga") == 1

    app = add_specific_load(app, "Carga 1", 1000.0)
    app = add_specific_load(app, "Carga 2", 1100.0)
    app = add_specific_load(app, "Carga 3", 1200.0)

    assert specific_load_count(app) == 3

    app = set_selectbox(app, "selecionar carga especifica/tue", 1)
    app = click_button(app, "remover carga selecionada")
    app = add_specific_load(app, "Carga 4", 1300.0)

    assert specific_load_names(app) == ("Carga 1", "Carga 3", "Carga 4")
    assert specific_load_count(app) == 3
    assert app.exception == []


def test_cancelled_load_edit_does_not_leave_stale_form_values_or_orphan_state() -> None:
    app = start_app()
    app = add_environment(app, "Sala")
    app = add_specific_load(app, "Forno", 2200.0)

    app = click_button(app, "editar carga selecionada")
    app = set_text_input(app, "nome da carga", "Forno nao salvo")
    app = click_button(app, "cancelar edicao")

    assert specific_load_names(app) == ("Forno",)
    assert_no_residual_edit_state(app)

    app = add_specific_load(app, "Micro-ondas", 1400.0)

    assert specific_load_names(app) == ("Forno", "Micro-ondas")
    assert app.exception == []
