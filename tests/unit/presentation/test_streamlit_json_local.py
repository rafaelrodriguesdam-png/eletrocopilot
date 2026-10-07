Warning: truncated output (original token count: 12022)
Total output lines: 1462

"""Tests for local JSON import/export used by the Streamlit MVP."""

from __future__ import annotations

import json
import sys
from dataclasses import replace
from decimal import Decimal
from pathlib import Path
from typing import Any, cast

import pytest
from streamlit.testing.v1 import AppTest
from streamlit_app_test_helpers import (
    RESULT_STATE_KEY,
    generate_results,
    generated_signature,
    label_key,
    metric_value,
    result,
)

import eletrocopilot.presentation.streamlit.json_local as json_local_module
from eletrocopilot.domain.enums import TipoAmbiente, TipoCarga
from eletrocopilot.domain.numeric_safety import (
    MAX_AMBIENT_TEMPERATURE_C,
    MAX_LOAD_QUANTITY,
    MIN_AMBIENT_TEMPERATURE_C,
)
from eletrocopilot.presentation.streamlit import (
    STREAMLIT_PROJECT_JSON_SCHEMA_VERSION,
    JsonProjectFileModel,
    StreamlitConductorCriteriaInput,
    StreamlitEnvironmentInput,
    StreamlitInputValidationError,
    StreamlitLoadInput,
    StreamlitProjectInput,
    build_residential_demo_input,
    execute_streamlit_mvp_flow,
    export_streamlit_project_to_json,
    import_streamlit_project_from_json,
    remove_streamlit_environment,
    remove_streamlit_load,
    replace_streamlit_environment,
)
from eletrocopilot.presentation.streamlit.json_compatibility import (
    JsonCompatibilityError,
    JsonCompatibilityReason,
    JsonDocument,
)
from eletrocopilot.presentation.streamlit.json_local import (
    MAX_JSON_ENVIRONMENTS,
    MAX_JSON_LOADS_PER_ENVIRONMENT,
    MAX_JSON_NESTING_DEPTH,
    MAX_JSON_REPORTED_ISSUES,
    MAX_JSON_TEXT_LENGTH,
    MAX_JSON_TOTAL_LOADS,
    MAX_JSON_UPLOAD_BYTES,
    calculate_json_depth,
    validate_json_depth,
    validate_json_payload_size,
    validate_json_uploaded_file_size,
)

PROJECT_ROOT = Path(__file__).resolve().parents[3]
STREAMLIT_APP_SOURCE = (
    PROJECT_ROOT / "src" / "eletrocopilot" / "presentation" / "streamlit" / "app.py"
)
PENDING_PROJECT_INPUT_LOAD_STATE_KEY = (
    "eletrocopilot_streamlit_pending_project_input_load"
)


def _sample_project() -> StreamlitProjectInput:
    return StreamlitProjectInput(
        nome="Casa JSON",
        tensao_padrao_v=Decimal("127"),
        ambientes=(
            StreamlitEnvironmentInput(
                nome="Sala",
                tipo=TipoAmbiente.SALA,
                area_m2=Decimal("12"),
                perimetro_m=Decimal("14"),
            ),
            StreamlitEnvironmentInput(
                nome="Cozinha",
                tipo=TipoAmbiente.COZINHA,
                area_m2=Decimal("9"),
                perimetro_m=Decimal("12"),
                cargas=(
                    StreamlitLoadInput(
                        nome="Forno eletrico",
                        tipo=TipoCarga.TUE,
                        potencia_va=Decimal("2200"),
                        quantidade=1,
                        tensao_v=Decimal("220"),
                    ),
                ),
            ),
        ),
    )


def _exported_data(project: StreamlitProjectInput | None = None) -> dict[str, object]:
    payload = export_streamlit_project_to_json(project or _sample_project())
    return cast(dict[str, object], json.loads(payload))


def _mutated_payload(path: tuple[str | int, ...], value: object) -> str:
    data = _exported_data()
    current: Any = data
    for key in path[:-1]:
        current = current[key]
    last_key = path[-1]
    current[last_key] = value
    return json.dumps(data)


def _payload_without(path: tuple[str | int, ...]) -> str:
    data = _exported_data()
    current: Any = data
    for key in path[:-1]:
        current = current[key]
    del current[path[-1]]
    return json.dumps(data)


def _payload_with_extra(path: tuple[str | int, ...], key: str) -> str:
    data = _exported_data()
    current: Any = data
    for path_item in path:
        current = current[path_item]
    current[key] = "nao permitido"
    return json.dumps(data)


def _assert_rejected(
    payload: str | bytes,
    expected_field: str,
    expected_message_fragment: str,
) -> None:
    with pytest.raises(StreamlitInputValidationError) as exc_info:
        import_streamlit_project_from_json(payload)

    issue = exc_info.value.issues[0]
    assert issue.campo == expected_field
    assert expected_message_fragment in issue.mensagem


def _load_data(index: int) -> dict[str, object]:
    return {
        "nome": f"Carga especifica {index:03d}",
        "tipo": TipoCarga.TUE.value,
        "potencia_va": "100",
        "quantidade": 1,
        "tensao_v": "127",
    }


def _environment_data(index: int, loads_count: int = 0) -> dict[str, object]:
    return {
        "nome": f"Ambiente {index:03d}",
        "tipo": TipoAmbiente.SALA.value,
        "area_m2": "10",
        "perimetro_m": "12",
        "cargas": [_load_data(index * 1000 + load) for load in range(loads_count)],
    }


def _payload_with_environments(
    environments: list[dict[str, object]],
) -> str:
    data = _exported_data()
    project = cast(dict[str, object], data["project"])
    project["ambientes"] = environments
    return json.dumps(data)


def _nested_json_value(depth: int) -> object:
    value: object = "folha"
    for index in range(depth):
        value = {f"nivel_{index}": value}
    return value


def test_export_streamlit_project_to_json_contains_schema_and_inputs_only() -> None:
    payload = export_streamlit_project_to_json(_sample_project())
    data = json.loads(payload)

    assert data["schema_version"] == STREAMLIT_PROJECT_JSON_SCHEMA_VERSION
    assert data["project"]["nome"] == "Casa JSON"
    assert data["project"]["tensao_padrao_v"] == "127"
    assert data["project"]["ambientes"][1]["cargas"][0]["potencia_va"] == "2200"
    assert data["project"]["criterios_condutor"]["material"]
    forbidden_terms = (
        "memorial",
        "relatorio",
        "relatorio_consolidado",
        "resultado",
        "corrente_circuitos",
        "previsao_carga",
        "materiais",
        "lista_materiais",
        "pdf",
        "norma",
        "tabela_normativa",
        "senha",
        "token",
        "chave",
        "cache",
        "session_state",
    )
    assert all(term not in payload.lower() for term in forbidden_terms)


def test_json_project_file_model_forbids_extra_fields() -> None:
    assert JsonProjectFileModel.model_config["extra"] == "forbid"


def test_import_streamlit_project_from_json_round_trips_valid_project() -> None:
    payload = export_streamlit_project_to_json(_sample_project())

    imported = import_streamlit_project_from_json(payload)

    assert imported == _sample_project()


def test_full_round_trip_preserves_all_decimal_inputs_and_canonical_strings() -> None:
    base = _sample_project()
    kitchen = base.ambientes[1]
    load = kitchen.cargas[0]
    project = replace(
        base,
        tensao_padrao_v=Decimal("127.00"),
        criterios_condutor=replace(
            base.criterios_condutor,
            temperatura_ambiente_c=Decimal("30.0"),
        ),
        ambientes=(
            replace(
                base.ambientes[0],
                area_m2=Decimal("12.50"),
                perimetro_m=Decimal("14.00"),
            ),
            replace(
                kitchen,
                area_m2=Decimal("9.00"),
                perimetro_m=Decimal("12.0"),
                cargas=(
                    replace(
                        load,
                        potencia_va=Decimal("2200.00"),
                        tensao_v=Decimal("220.0"),
                    ),
                ),
            ),
        ),
    )

    payload = export_streamlit_project_to_json(project)
    data = cast(dict[str, Any], json.loads(payload))
    project_data = cast(dict[str, Any], data["project"])
    criteria_data = cast(dict[str, Any], project_data["criterios_condutor"])
    environments_data = cast(list[dict[str, Any]], project_data["ambientes"])
    load_data = cast(list[dict[str, Any]], environments_data[1]["cargas"])[0]
 …8022 tokens truncated…_state_load,
    )
    pending_handler = source.index("def _apply_pending_project_input_load")
    pending_state_load = source.index("_load_project_input(project)", pending_handler)

    assert size_check < getvalue_call
    assert size_check < import_call
    assert import_call < error_handler < project_state_load
    assert project_state_load < plan_state_load
    assert pending_handler < pending_state_load


def test_streamlit_invalid_json_import_preserves_session_state() -> None:
    payload = export_streamlit_project_to_json(build_residential_demo_input()).encode(
        "utf-8"
    )
    app = AppTest.from_file(str(PROJECT_ROOT / "streamlit_app.py"))
    app.run(timeout=10)
    app.file_uploader[0].upload(
        "eletrocopilot-projeto.json",
        payload,
        "application/json",
    ).run(timeout=10)
    app = _click_button(app, "Carregar JSON importado")
    before_name = app.session_state["eletrocopilot_streamlit_project_name"]
    before_environments = tuple(
        environment.nome
        for environment in app.session_state["eletrocopilot_streamlit_environments"]
    )

    invalid_payload = _mutated_payload(("schema_version",), "2.0").encode("utf-8")
    app.file_uploader[0].upload(
        "invalido.json",
        invalid_payload,
        "application/json",
    ).run(timeout=10)
    app = _click_button(app, "Carregar JSON importado")

    after_name = app.session_state["eletrocopilot_streamlit_project_name"]
    after_environments = tuple(
        environment.nome
        for environment in app.session_state["eletrocopilot_streamlit_environments"]
    )

    assert after_name == before_name
    assert after_environments == before_environments
    assert app.exception == []
    assert any(
        "Versao do arquivo JSON nao reconhecida" in warning.value
        for warning in app.warning
    )


def test_streamlit_oversized_json_import_preserves_session_state() -> None:
    payload = export_streamlit_project_to_json(build_residential_demo_input()).encode(
        "utf-8"
    )
    app = AppTest.from_file(str(PROJECT_ROOT / "streamlit_app.py"))
    app.run(timeout=10)
    app.file_uploader[0].upload(
        "eletrocopilot-projeto.json",
        payload,
        "application/json",
    ).run(timeout=10)
    app = _click_button(app, "Carregar JSON importado")
    app = generate_results(app)
    before_name = app.session_state["eletrocopilot_streamlit_project_name"]
    before_environments = tuple(
        environment.nome
        for environment in app.session_state["eletrocopilot_streamlit_environments"]
    )
    before_result = result(app)
    before_signature = generated_signature(app)
    assert before_signature is not None
    assert app.session_state[PENDING_PROJECT_INPUT_LOAD_STATE_KEY] is None
    assert label_key(metric_value(app, "resultados")) == "atualizados"

    app.file_uploader[0].upload(
        "grande.json",
        b"x" * (MAX_JSON_UPLOAD_BYTES + 1),
        "application/json",
    ).run(timeout=10)
    app = _click_button(app, "Carregar JSON importado")

    after_name = app.session_state["eletrocopilot_streamlit_project_name"]
    after_environments = tuple(
        environment.nome
        for environment in app.session_state["eletrocopilot_streamlit_environments"]
    )

    assert after_name == before_name
    assert after_environments == before_environments
    assert app.session_state[PENDING_PROJECT_INPUT_LOAD_STATE_KEY] is None
    assert app.session_state[RESULT_STATE_KEY] == before_result
    assert generated_signature(app) == before_signature
    assert label_key(metric_value(app, "resultados")) == "atualizados"
    assert app.exception == []
    assert any("1 MiB" in warning.value for warning in app.warning)


@pytest.mark.parametrize(
    "temperature",
    ["-50.1", "100.1", "1e999999999", "0e-999999999"],
)
def test_invalid_imported_temperature_preserves_project_result_and_signature(
    temperature: str,
) -> None:
    payload = export_streamlit_project_to_json(build_residential_demo_input()).encode(
        "utf-8"
    )
    app = AppTest.from_file(str(PROJECT_ROOT / "streamlit_app.py"))
    app.run(timeout=10)
    app.file_uploader[0].upload(
        "eletrocopilot-projeto.json",
        payload,
        "application/json",
    ).run(timeout=10)
    app = _click_button(app, "Carregar JSON importado")
    app = generate_results(app)
    before_name = app.session_state["eletrocopilot_streamlit_project_name"]
    before_temperature = app.session_state[
        "eletrocopilot_streamlit_conductor_temperature"
    ]
    before_result = result(app)
    before_signature = generated_signature(app)
    invalid_payload = _mutated_payload(
        ("project", "criterios_condutor", "temperatura_ambiente_c"),
        temperature,
    ).encode("utf-8")

    app.file_uploader[0].upload(
        "temperatura-invalida.json",
        invalid_payload,
        "application/json",
    ).run(timeout=10)
    app = _click_button(app, "Carregar JSON importado")

    assert app.session_state["eletrocopilot_streamlit_project_name"] == before_name
    assert (
        app.session_state["eletrocopilot_streamlit_conductor_temperature"]
        == before_temperature
    )
    assert app.session_state[PENDING_PROJECT_INPUT_LOAD_STATE_KEY] is None
    assert app.session_state[RESULT_STATE_KEY] == before_result
    assert generated_signature(app) == before_signature
    assert label_key(metric_value(app, "resultados")) == "atualizados"
    assert app.exception == []
    assert any("Temperatura ambiente" in warning.value for warning in app.warning)


def test_quantity_above_limit_import_preserves_project_result_and_signature() -> None:
    payload = export_streamlit_project_to_json(build_residential_demo_input()).encode(
        "utf-8"
    )
    app = AppTest.from_file(str(PROJECT_ROOT / "streamlit_app.py"))
    app.run(timeout=10)
    app.file_uploader[0].upload(
        "eletrocopilot-projeto.json",
        payload,
        "application/json",
    ).run(timeout=10)
    app = _click_button(app, "Carregar JSON importado")
    app = generate_results(app)
    before_name = app.session_state["eletrocopilot_streamlit_project_name"]
    before_environments = tuple(
        app.session_state["eletrocopilot_streamlit_environments"]
    )
    before_result = result(app)
    before_signature = generated_signature(app)
    invalid_payload = _mutated_payload(
        ("project", "ambientes", 1, "cargas", 0, "quantidade"),
        MAX_LOAD_QUANTITY + 1,
    ).encode("utf-8")

    app.file_uploader[0].upload(
        "quantidade-invalida.json",
        invalid_payload,
        "application/json",
    ).run(timeout=10)
    app = _click_button(app, "Carregar JSON importado")

    assert app.session_state["eletrocopilot_streamlit_project_name"] == before_name
    assert (
        tuple(app.session_state["eletrocopilot_streamlit_environments"])
        == before_environments
    )
    assert app.session_state[RESULT_STATE_KEY] == before_result
    assert generated_signature(app) == before_signature
    assert label_key(metric_value(app, "resultados")) == "atualizados"
    assert app.exception == []
    assert any(str(MAX_LOAD_QUANTITY) in warning.value for warning in app.warning)


def test_streamlit_quantity_widget_uses_operational_maximum() -> None:
    app = AppTest.from_file(str(PROJECT_ROOT / "streamlit_app.py"))
    app.run(timeout=10)
    app = _click_button(app, "Carregar exemplo residencial")
    quantity_widgets = [
        widget for widget in app.number_input if widget.label == "Quantidade"
    ]

    assert quantity_widgets
    assert all(widget.max == float(MAX_LOAD_QUANTITY) for widget in quantity_widgets)


def _click_button(app: AppTest, label: str) -> AppTest:
    for button in app.button:
        if button.label == label:
            return button.click().run(timeout=20)
    labels = [button.label for button in app.button]
    msg = f"Botao nao encontrado: {label}. Disponiveis: {labels}"
    raise AssertionError(msg)
