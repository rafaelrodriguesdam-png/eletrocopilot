"""Regression tests for Streamlit edit-mode clarity and safety."""

from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path
from typing import Protocol, cast
from unicodedata import normalize

from streamlit.testing.v1 import AppTest

from eletrocopilot.presentation.streamlit import (
    StreamlitEnvironmentInput,
    StreamlitFlowResult,
)

PROJECT_ROOT = Path(__file__).resolve().parents[3]
ENVIRONMENTS_STATE_KEY = "eletrocopilot_streamlit_environments"
EDIT_TARGET_STATE_KEY = "eletrocopilot_streamlit_edit_target"
RESULT_STATE_KEY = "eletrocopilot_streamlit_result"
LEGACY_EDIT_STATE_KEYS = (
    "eletrocopilot_streamlit_environment_edit_index",
    "eletrocopilot_streamlit_load_edit_environment_index",
    "eletrocopilot_streamlit_load_edit_index",
)


class LabeledElement(Protocol):
    """Minimal protocol for AppTest elements selected by label."""

    label: str


def test_environment_edit_mode_saves_without_duplication() -> None:
    app = _app_with_default_environment()

    app = _click_button(app, "editar ambiente selecionado")

    assert _edit_target(app) == ("environment", 0, None)
    assert _text_contains(app, "modo edicao ativo - ambiente: sala")
    assert _text_input_value(app, "nome do ambiente") == "Sala"

    app = _set_text_input(app, "nome do ambiente", "Cozinha")
    app = _click_button(app, "salvar alteracoes")

    assert _environment_names(app) == ("Cozinha",)
    _assert_no_residual_edit_state(app)
    assert app.exception == []


def test_environment_edit_mode_cancel_preserves_original_data() -> None:
    app = _app_with_default_environment()

    app = _click_button(app, "editar ambiente selecionado")
    app = _set_text_input(app, "nome do ambiente", "Nome nao salvo")
    app = _click_button(app, "cancelar edicao")

    assert _environment_names(app) == ("Sala",)
    _assert_no_residual_edit_state(app)
    assert app.exception == []


def test_load_edit_mode_saves_without_duplication() -> None:
    app = _app_with_three_specific_loads()

    app = _set_selectbox(app, "selecionar carga especifica/tue", 1)
    app = _click_button(app, "editar carga selecionada")

    assert _edit_target(app) == ("load", 0, 1)
    assert _text_contains(
        app,
        "modo edicao ativo - carga especifica/tue: forno",
    )
    assert _text_contains(app, "ambiente: sala")
    assert _text_input_value(app, "nome da carga") == "Forno"

    app = _set_text_input(app, "nome da carga", "Forno revisado")
    app = _click_button(app, "salvar alteracoes")

    assert _specific_load_names(app) == ("Chuveiro", "Forno revisado", "Secadora")
    assert _specific_load_count(app) == 3
    _assert_no_residual_edit_state(app)
    assert app.exception == []


def test_load_edit_mode_cancel_preserves_original_data() -> None:
    app = _app_with_three_specific_loads()

    app = _set_selectbox(app, "selecionar carga especifica/tue", 2)
    app = _click_button(app, "editar carga selecionada")
    app = _set_text_input(app, "nome da carga", "Secadora nao salva")
    app = _click_button(app, "cancelar edicao")

    assert _specific_load_names(app) == ("Chuveiro", "Forno", "Secadora")
    assert _specific_load_count(app) == 3
    _assert_no_residual_edit_state(app)
    assert app.exception == []


def test_only_one_edit_mode_is_active_and_conflicting_actions_are_disabled() -> None:
    app = _app_with_three_specific_loads()

    app = _click_button(app, "editar ambiente selecionado")

    assert _edit_target(app) == ("environment", 0, None)
    assert _button_disabled(app, "editar ambiente selecionado") is True
    assert _button_disabled(app, "remover ambiente selecionado") is True
    assert _button_disabled(app, "adicionar carga especifica") is True
    assert _button_disabled(app, "editar carga selecionada") is True

    app = _click_button(app, "cancelar edicao")
    app = _click_button(app, "editar carga selecionada")

    assert _edit_target(app) == ("load", 0, 0)
    assert _button_disabled(app, "editar ambiente selecionado") is True
    assert _button_disabled(app, "remover ambiente selecionado") is True
    assert _button_disabled(app, "adicionar carga especifica") is True
    assert _button_disabled(app, "editar carga selecionada") is True
    assert app.exception == []


def test_edit_save_cancel_remove_add_and_generate_sequence_keeps_flow_working() -> None:
    app = _app_with_three_specific_loads()

    app = _set_selectbox(app, "selecionar carga especifica/tue", 1)
    app = _click_button(app, "editar carga selecionada")
    app = _set_text_input(app, "nome da carga", "Forno revisado")
    app = _click_button(app, "salvar alteracoes")
    app = _restart_with_environments(_environments(app))

    app = _set_selectbox(app, "selecionar carga especifica/tue", 2)
    app = _click_button(app, "editar carga selecionada")
    app = _set_text_input(app, "nome da carga", "Secadora nao salva")
    app = _click_button(app, "cancelar edicao")
    app = _restart_with_environments(_environments(app))

    app = _set_selectbox(app, "selecionar carga especifica/tue", 0)
    app = _click_button(app, "remover carga selecionada")
    app = _add_specific_load(app, "Micro-ondas", 1400.0, voltage=127.0)
    app = _click_button(app, "gerar resultados do projeto")

    assert _specific_load_names(app) == (
        "Forno revisado",
        "Secadora",
        "Micro-ondas",
    )
    assert _specific_load_count(app) == 3
    _assert_no_residual_edit_state(app)
    assert cast(StreamlitFlowResult, app.session_state[RESULT_STATE_KEY])
    assert app.exception == []


def _start_app() -> AppTest:
    app = AppTest.from_file(str(PROJECT_ROOT / "streamlit_app.py"))
    return app.run(timeout=20)


def _restart_with_environments(
    environments: list[StreamlitEnvironmentInput],
) -> AppTest:
    app = AppTest.from_file(str(PROJECT_ROOT / "streamlit_app.py"))
    app.session_state[ENVIRONMENTS_STATE_KEY] = list(environments)
    app.session_state[EDIT_TARGET_STATE_KEY] = None
    return app.run(timeout=20)


def _app_with_default_environment() -> AppTest:
    return _click_button(_start_app(), "adicionar ambiente")


def _app_with_three_specific_loads() -> AppTest:
    app = _app_with_default_environment()
    app = _add_specific_load(app, "Chuveiro", 5500.0)
    app = _add_specific_load(app, "Forno", 2200.0)
    return _add_specific_load(app, "Secadora", 1800.0, voltage=127.0)


def _add_specific_load(
    app: AppTest,
    name: str,
    power_va: float,
    *,
    voltage: float = 220.0,
) -> AppTest:
    app = _set_text_input(app, "nome da carga", name)
    app = _set_number_input(app, "potencia aparente unitaria (va)", power_va)
    app = _set_number_input(app, "quantidade", 1)
    app = _set_number_input(app, "tensao da carga (v)", voltage)
    return _click_button(app, "adicionar carga especifica")


def _environments(app: AppTest) -> list[StreamlitEnvironmentInput]:
    return cast(
        list[StreamlitEnvironmentInput],
        app.session_state[ENVIRONMENTS_STATE_KEY],
    )


def _environment_names(app: AppTest) -> tuple[str, ...]:
    return tuple(environment.nome for environment in _environments(app))


def _specific_load_count(app: AppTest) -> int:
    return sum(len(environment.cargas) for environment in _environments(app))


def _specific_load_names(app: AppTest) -> tuple[str, ...]:
    return tuple(
        load.nome for environment in _environments(app) for load in environment.cargas
    )


def _edit_target(app: AppTest) -> object:
    return app.session_state[EDIT_TARGET_STATE_KEY]


def _assert_no_residual_edit_state(app: AppTest) -> None:
    assert _edit_target(app) is None
    for key in LEGACY_EDIT_STATE_KEYS:
        assert key not in app.session_state


def _click_button(app: AppTest, label_key: str) -> AppTest:
    button = _last_element_by_label(app.button, label_key)
    return button.click().run(timeout=20)


def _set_text_input(app: AppTest, label_key: str, value: str) -> AppTest:
    text_input = _last_element_by_label(app.text_input, label_key)
    # Form values are submitted together, as in the browser.
    text_input.set_value(value)
    return app if text_input.form_id else text_input.run(timeout=20)


def _set_number_input(app: AppTest, label_key: str, value: int | float) -> AppTest:
    number_input = _last_element_by_label(app.number_input, label_key)
    # Form values are submitted together, as in the browser.
    number_input.set_value(value)
    return app if number_input.form_id else number_input.run(timeout=20)


def _set_selectbox(app: AppTest, label_key: str, value: int) -> AppTest:
    selectbox = _last_element_by_label(app.selectbox, label_key)
    # Form values are submitted together, as in the browser.
    selectbox.set_value(value)
    return app if selectbox.form_id else selectbox.run(timeout=20)


def _text_input_value(app: AppTest, label_key: str) -> str:
    return str(_last_element_by_label(app.text_input, label_key).value)


def _button_disabled(app: AppTest, label_key: str) -> bool:
    button = _last_element_by_label(app.button, label_key)
    return bool(getattr(button, "disabled", False))


def _text_contains(app: AppTest, expected_fragment: str) -> bool:
    normalized_fragment = _label_key(expected_fragment)
    return any(normalized_fragment in _label_key(text) for text in _visible_texts(app))


def _visible_texts(app: AppTest) -> tuple[str, ...]:
    values: list[str] = []
    for elements in (
        app.markdown,
        app.info,
        app.warning,
        app.success,
        app.caption,
    ):
        values.extend(str(element.value) for element in elements)
    return tuple(values)


def _last_element_by_label[T: LabeledElement](
    elements: Iterable[T],
    label_key: str,
) -> T:
    matches = [
        element for element in elements if _label_key(element.label) == label_key
    ]
    if not matches:
        available = [
            _label_key(element.label)
            for element in elements
            if hasattr(element, "label")
        ]
        msg = f"Elemento nao encontrado: {label_key}. Disponiveis: {available}"
        raise AssertionError(msg)
    return matches[-1]


def _label_key(label: str) -> str:
    return normalize("NFKD", label).encode("ascii", "ignore").decode("ascii").casefold()
