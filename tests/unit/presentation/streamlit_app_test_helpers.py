"""Shared helpers for Streamlit AppTest regression tests."""

from __future__ import annotations

from collections.abc import Callable, Iterable
from decimal import Decimal
from pathlib import Path
from typing import Protocol, cast
from unicodedata import normalize

from streamlit.testing.v1 import AppTest

from eletrocopilot.domain.enums import (
    MaterialCondutor,
    MetodoInstalacao,
    NumeroCondutoresCarregados,
    TipoInstalacao,
    TipoIsolacao,
)
from eletrocopilot.engineering.circuits import PlanoLigacoesCircuitos
from eletrocopilot.presentation.streamlit import (
    StreamlitConductorCriteriaInput,
    StreamlitEnvironmentInput,
    StreamlitFlowResult,
    StreamlitProjectInput,
    StreamlitProjectInputSignature,
    StreamlitSupplySystemInput,
    export_streamlit_project_to_json,
)

PROJECT_ROOT = Path(__file__).resolve().parents[3]

ENVIRONMENTS_STATE_KEY = "eletrocopilot_streamlit_environments"
SUPPLY_SYSTEM_STATE_KEY = "eletrocopilot_streamlit_supply_system"
RESULT_STATE_KEY = "eletrocopilot_streamlit_result"
RESULT_INPUT_SIGNATURE_STATE_KEY = "eletrocopilot_streamlit_result_input_signature"
CIRCUIT_CONNECTION_PLAN_STATE_KEY = "eletrocopilot_streamlit_circuit_connection_plan"
PROJECT_NAME_STATE_KEY = "eletrocopilot_streamlit_project_name"
PROJECT_VOLTAGE_STATE_KEY = "eletrocopilot_streamlit_project_voltage"
CONDUCTOR_MATERIAL_STATE_KEY = "eletrocopilot_streamlit_conductor_material"
CONDUCTOR_INSULATION_STATE_KEY = "eletrocopilot_streamlit_conductor_insulation"
CONDUCTOR_METHOD_STATE_KEY = "eletrocopilot_streamlit_conductor_method"
CONDUCTOR_LOADED_STATE_KEY = "eletrocopilot_streamlit_conductor_loaded"
CONDUCTOR_INSTALLATION_STATE_KEY = "eletrocopilot_streamlit_conductor_installation"
CONDUCTOR_TEMPERATURE_STATE_KEY = "eletrocopilot_streamlit_conductor_temperature"
EDIT_TARGET_STATE_KEY = "eletrocopilot_streamlit_edit_target"
DEMO_CONFIRMATION_STATE_KEY = "eletrocopilot_streamlit_demo_load_confirmation_pending"

LEGACY_EDIT_STATE_KEYS = (
    "eletrocopilot_streamlit_environment_edit_index",
    "eletrocopilot_streamlit_load_edit_environment_index",
    "eletrocopilot_streamlit_load_edit_index",
)


class LabeledElement(Protocol):
    """Minimal protocol for AppTest elements selected by label."""

    label: str


def start_app() -> AppTest:
    """Start the Streamlit app in AppTest without a real browser."""

    app = AppTest.from_file(str(PROJECT_ROOT / "streamlit_app.py"))
    return app.run(timeout=20)


def restart_with_current_inputs(app: AppTest) -> AppTest:
    """Restart AppTest with the current input state to drop stale widget nodes."""

    restarted = AppTest.from_file(str(PROJECT_ROOT / "streamlit_app.py"))
    restarted.session_state[PROJECT_NAME_STATE_KEY] = app.session_state[
        PROJECT_NAME_STATE_KEY
    ]
    restarted.session_state[PROJECT_VOLTAGE_STATE_KEY] = app.session_state[
        PROJECT_VOLTAGE_STATE_KEY
    ]
    restarted.session_state[ENVIRONMENTS_STATE_KEY] = list(environments(app))
    restarted.session_state[SUPPLY_SYSTEM_STATE_KEY] = supply_system(app)
    for key in (
        CONDUCTOR_MATERIAL_STATE_KEY,
        CONDUCTOR_INSULATION_STATE_KEY,
        CONDUCTOR_METHOD_STATE_KEY,
        CONDUCTOR_LOADED_STATE_KEY,
        CONDUCTOR_INSTALLATION_STATE_KEY,
        CONDUCTOR_TEMPERATURE_STATE_KEY,
    ):
        restarted.session_state[key] = app.session_state[key]
    restarted.session_state[EDIT_TARGET_STATE_KEY] = None
    restarted.session_state[DEMO_CONFIRMATION_STATE_KEY] = demo_confirmation_pending(
        app
    )
    if RESULT_STATE_KEY in app.session_state:
        restarted.session_state[RESULT_STATE_KEY] = app.session_state[RESULT_STATE_KEY]
    if RESULT_INPUT_SIGNATURE_STATE_KEY in app.session_state:
        restarted.session_state[RESULT_INPUT_SIGNATURE_STATE_KEY] = app.session_state[
            RESULT_INPUT_SIGNATURE_STATE_KEY
        ]
    if CIRCUIT_CONNECTION_PLAN_STATE_KEY in app.session_state:
        restarted.session_state[CIRCUIT_CONNECTION_PLAN_STATE_KEY] = app.session_state[
            CIRCUIT_CONNECTION_PLAN_STATE_KEY
        ]
    return restarted.run(timeout=20)


def click_button(app: AppTest, label_key: str) -> AppTest:
    """Click the latest button matching a normalized visible label."""

    def action(current_app: AppTest) -> AppTest:
        button = last_element_by_label(current_app.button, label_key)
        return button.click().run(timeout=20)

    return _run_interaction(app, action)


def set_text_input(app: AppTest, label_key: str, value: str) -> AppTest:
    """Set a text input selected by visible label."""

    def action(current_app: AppTest) -> AppTest:
        text_input = last_element_by_label(current_app.text_input, label_key)
        # Form values are submitted together, as in the browser.
        text_input.set_value(value)
        return current_app if text_input.form_id else text_input.run(timeout=20)

    return _run_interaction(app, action)


def set_number_input(app: AppTest, label_key: str, value: int | float) -> AppTest:
    """Set a number input selected by visible label."""

    def action(current_app: AppTest) -> AppTest:
        number_input = last_element_by_label(current_app.number_input, label_key)
        # Form values are submitted together, as in the browser.
        number_input.set_value(value)
        return current_app if number_input.form_id else number_input.run(timeout=20)

    return _run_interaction(app, action)


def set_checkbox(app: AppTest, label_key: str, value: bool) -> AppTest:
    """Set a checkbox selected by visible label."""

    def action(current_app: AppTest) -> AppTest:
        checkbox = last_element_by_label(current_app.checkbox, label_key)
        # Form values are submitted together, as in the browser.
        checkbox.set_value(value)
        return current_app if checkbox.form_id else checkbox.run(timeout=20)

    return _run_interaction(app, action)


def set_selectbox(app: AppTest, label_key: str, value: int) -> AppTest:
    """Set a selectbox by option index."""

    def action(current_app: AppTest) -> AppTest:
        selectbox = last_element_by_label(current_app.selectbox, label_key)
        # Form values are submitted together, as in the browser.
        selectbox.set_value(value)
        return current_app if selectbox.form_id else selectbox.run(timeout=20)

    return _run_interaction(app, action)


def add_environment(
    app: AppTest,
    name: str,
    *,
    area_m2: float = 12.0,
    perimeter_m: float = 14.0,
) -> AppTest:
    """Add an environment through the official environment form."""

    app = set_text_input(app, "nome do ambiente", name)
    app = set_number_input(app, "area (m2)", area_m2)
    app = set_number_input(app, "perimetro (m)", perimeter_m)
    return click_button(app, "adicionar ambiente")


def add_specific_load(
    app: AppTest,
    name: str,
    power_va: float,
    *,
    quantity: int = 1,
    voltage_v: float | None = 220.0,
    environment_index: int | None = None,
) -> AppTest:
    """Add a specific load/TUE through the single official load form."""

    if environment_index is not None:
        app = set_selectbox(app, "ambiente da carga", environment_index)
    app = set_text_input(app, "nome da carga", name)
    app = set_number_input(app, "potencia aparente unitaria (va)", power_va)
    app = set_number_input(app, "quantidade", quantity)
    if voltage_v is None:
        app = set_checkbox(app, "informar tensao da carga", False)
    else:
        app = set_checkbox(app, "informar tensao da carga", True)
        app = set_number_input(app, "tensao da carga (v)", voltage_v)
    return click_button(app, "adicionar carga especifica")


def generate_results(app: AppTest) -> AppTest:
    """Execute the Streamlit MVP flow from the interface."""

    return click_button(app, "gerar resultados do projeto")


def upload_json(
    app: AppTest, payload: str | bytes, *, name: str = "projeto.json"
) -> AppTest:
    """Upload a JSON payload through the Streamlit file uploader."""

    data = payload.encode("utf-8") if isinstance(payload, str) else payload
    return app.file_uploader[0].upload(name, data, "application/json").run(timeout=20)


def import_uploaded_json(app: AppTest) -> AppTest:
    """Submit the JSON import button after a file upload."""

    return click_button(app, "carregar json importado")


def export_current_project_json(app: AppTest) -> str:
    """Export current input-only session data using the production JSON exporter."""

    return export_streamlit_project_to_json(project_input_from_app(app))


def project_input_from_app(app: AppTest) -> StreamlitProjectInput:
    """Build the Streamlit project input currently held in session state."""

    return StreamlitProjectInput(
        nome=cast(str, app.session_state[PROJECT_NAME_STATE_KEY]),
        tensao_padrao_v=Decimal(str(app.session_state[PROJECT_VOLTAGE_STATE_KEY])),
        ambientes=tuple(environments(app)),
        sistema_alimentacao=supply_system(app),
        criterios_condutor=StreamlitConductorCriteriaInput(
            material=cast(
                MaterialCondutor, app.session_state[CONDUCTOR_MATERIAL_STATE_KEY]
            ),
            tipo_isolacao=cast(
                TipoIsolacao,
                app.session_state[CONDUCTOR_INSULATION_STATE_KEY],
            ),
            metodo_instalacao=cast(
                MetodoInstalacao,
                app.session_state[CONDUCTOR_METHOD_STATE_KEY],
            ),
            numero_condutores_carregados=cast(
                NumeroCondutoresCarregados,
                app.session_state[CONDUCTOR_LOADED_STATE_KEY],
            ),
            tipo_instalacao=cast(
                TipoInstalacao,
                app.session_state[CONDUCTOR_INSTALLATION_STATE_KEY],
            ),
            temperatura_ambiente_c=Decimal(
                str(app.session_state[CONDUCTOR_TEMPERATURE_STATE_KEY])
            ),
        ),
    )


def supply_system(app: AppTest) -> StreamlitSupplySystemInput | None:
    # Return the committed residential supply system from session state.

    return cast(
        StreamlitSupplySystemInput | None,
        app.session_state[SUPPLY_SYSTEM_STATE_KEY],
    )


def environments(app: AppTest) -> list[StreamlitEnvironmentInput]:
    """Return environments from the Streamlit session state."""

    return cast(
        list[StreamlitEnvironmentInput],
        app.session_state[ENVIRONMENTS_STATE_KEY],
    )


def result(app: AppTest) -> StreamlitFlowResult:
    """Return the last generated result from session state."""

    return cast(StreamlitFlowResult, app.session_state[RESULT_STATE_KEY])


def circuit_connection_plan(
    app: AppTest,
) -> PlanoLigacoesCircuitos | None:
    """Return the temporary manual connection plan from session state."""

    if CIRCUIT_CONNECTION_PLAN_STATE_KEY not in app.session_state:
        return None

    return cast(
        PlanoLigacoesCircuitos | None,
        app.session_state[CIRCUIT_CONNECTION_PLAN_STATE_KEY],
    )


def generated_signature(app: AppTest) -> StreamlitProjectInputSignature | None:
    """Return the input signature saved with the last generated result."""

    if RESULT_INPUT_SIGNATURE_STATE_KEY not in app.session_state:
        return None
    return cast(
        StreamlitProjectInputSignature | None,
        app.session_state[RESULT_INPUT_SIGNATURE_STATE_KEY],
    )


def environment_names(app: AppTest) -> tuple[str, ...]:
    """Return environment names currently registered in the app."""

    return tuple(environment.nome for environment in environments(app))


def specific_load_names(app: AppTest) -> tuple[str, ...]:
    """Return all specific load names currently registered in the app."""

    return tuple(
        load.nome for environment in environments(app) for load in environment.cargas
    )


def specific_load_count(app: AppTest) -> int:
    """Return the total number of specific loads in session state."""

    return sum(len(environment.cargas) for environment in environments(app))


def metric_value(app: AppTest, label_key: str) -> str:
    """Return a metric value selected by visible label."""

    metric = last_element_by_label(app.metric, label_key)
    return str(metric.value)


def selectbox_value(app: AppTest, label_key: str) -> int:
    """Return the selected option index for a selectbox."""

    selectbox = last_element_by_label(app.selectbox, label_key)
    return cast(int, selectbox.value)


def selectbox_options(app: AppTest, label_key: str) -> tuple[str, ...]:
    """Return visible options for a selectbox selected by label."""

    selectbox = last_element_by_label(app.selectbox, label_key)
    return tuple(str(option) for option in selectbox.options)


def button_disabled(app: AppTest, label_key: str) -> bool:
    """Return whether a visible button is disabled."""

    button = last_element_by_label(app.button, label_key)
    return bool(getattr(button, "disabled", False))


def _run_interaction(
    app: AppTest,
    action: Callable[[AppTest], AppTest],
) -> AppTest:
    try:
        return action(app)
    except (AttributeError, KeyError):
        return action(restart_with_current_inputs(app))


def edit_target(app: AppTest) -> object:
    """Return the active edit target from session state."""

    return app.session_state[EDIT_TARGET_STATE_KEY]


def demo_confirmation_pending(app: AppTest) -> bool:
    """Return whether demo replacement confirmation is pending."""

    return bool(app.session_state[DEMO_CONFIRMATION_STATE_KEY])


def assert_no_residual_edit_state(app: AppTest) -> None:
    """Assert that edit state was fully cleared after a user action."""

    assert edit_target(app) is None
    for key in LEGACY_EDIT_STATE_KEYS:
        assert key not in app.session_state


def markdown_values(app: AppTest) -> set[str]:
    """Return visible markdown values."""

    return {str(markdown.value) for markdown in app.markdown}


def visible_texts(app: AppTest) -> tuple[str, ...]:
    """Return common visible text emitted by the Streamlit app."""

    values: list[str] = []
    for elements in (
        app.markdown,
        app.info,
        app.warning,
        app.error,
        app.success,
        app.caption,
        app.toast,
    ):
        values.extend(str(element.value) for element in elements)
    return tuple(values)


def text_contains(app: AppTest, expected_fragment: str) -> bool:
    """Return whether a normalized visible text fragment is present."""

    normalized_fragment = label_key(expected_fragment)
    return any(normalized_fragment in label_key(text) for text in visible_texts(app))


def download_button_labels(app: AppTest) -> set[str]:
    """Return normalized labels from visible download buttons."""

    return {label_key(button.label) for button in app.download_button}


def last_element_by_label[T: LabeledElement](
    elements: Iterable[T],
    label: str,
) -> T:
    """Find the latest AppTest element matching a normalized label."""

    elements_list = list(elements)
    matches = [
        element for element in elements_list if label_key(element.label) == label
    ]
    if not matches:
        available = [
            label_key(element.label)
            for element in elements_list
            if hasattr(element, "label")
        ]
        msg = f"Elemento nao encontrado: {label}. Disponiveis: {available}"
        raise AssertionError(msg)
    return matches[-1]


def label_key(label: str) -> str:
    """Normalize labels to make tests resilient to accents and case."""

    return normalize("NFKD", label).encode("ascii", "ignore").decode("ascii").casefold()
