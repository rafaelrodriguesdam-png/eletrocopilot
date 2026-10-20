"""Tests for the public EletroCopilot project JSON Schema 1.0."""

from __future__ import annotations

import json
from copy import deepcopy
from decimal import Decimal
from pathlib import Path
from typing import Any, cast

import pytest
from jsonschema import Draft202012Validator
from jsonschema.exceptions import ValidationError as JsonSchemaValidationError

from eletrocopilot.domain.enums import (
    MaterialCondutor,
    MetodoInstalacao,
    NumeroCondutoresCarregados,
    TipoAmbiente,
    TipoCarga,
    TipoInstalacao,
    TipoIsolacao,
)
from eletrocopilot.domain.numeric_safety import MAX_LOAD_QUANTITY
from eletrocopilot.presentation.streamlit import (
    STREAMLIT_PROJECT_JSON_SCHEMA_VERSION,
    StreamlitInputValidationError,
    build_residential_demo_input,
    export_streamlit_project_to_json,
    import_streamlit_project_from_json,
)
from eletrocopilot.presentation.streamlit.json_local import (
    MAX_JSON_ENVIRONMENTS,
    MAX_JSON_LOADS_PER_ENVIRONMENT,
    MAX_JSON_TEXT_LENGTH,
)

PROJECT_ROOT = Path(__file__).resolve().parents[3]
SCHEMA_PATH = PROJECT_ROOT / "schemas" / "eletrocopilot-project-1.0.schema.json"
VALID_EXAMPLE_PATH = (
    PROJECT_ROOT / "schemas" / "examples" / "eletrocopilot-project-1.0.valid.json"
)
INVALID_VERSION_EXAMPLE_PATH = (
    PROJECT_ROOT
    / "schemas"
    / "examples"
    / "eletrocopilot-project-1.0.invalid-unknown-version.json"
)
INVALID_EXTRA_FIELD_EXAMPLE_PATH = (
    PROJECT_ROOT
    / "schemas"
    / "examples"
    / "eletrocopilot-project-1.0.invalid-extra-field.json"
)

JsonObject = dict[str, Any]


def _load_json_object(path: Path) -> JsonObject:
    value: object = json.loads(path.read_text(encoding="utf-8"))
    assert isinstance(value, dict)
    return cast(JsonObject, value)


def _mapping(value: object) -> JsonObject:
    assert isinstance(value, dict)
    return cast(JsonObject, value)


def _string_list(value: object) -> list[str]:
    assert isinstance(value, list)
    assert all(isinstance(item, str) for item in value)
    return cast(list[str], value)


def _schema() -> JsonObject:
    return _load_json_object(SCHEMA_PATH)


def _validator() -> Draft202012Validator:
    return Draft202012Validator(_schema())


def _valid_example() -> JsonObject:
    return _load_json_object(VALID_EXAMPLE_PATH)


def _project(data: JsonObject) -> JsonObject:
    return _mapping(data["project"])


def _first_environment(data: JsonObject) -> JsonObject:
    environments = _project(data)["ambientes"]
    assert isinstance(environments, list)
    return _mapping(environments[0])


def _first_load(data: JsonObject) -> JsonObject:
    loads = _first_environment(data)["cargas"]
    assert isinstance(loads, list)
    return _mapping(loads[0])


def _property(definitions: JsonObject, definition: str, name: str) -> JsonObject:
    properties = _mapping(_mapping(definitions[definition])["properties"])
    return _mapping(properties[name])


def test_public_schema_is_valid_draft_2020_12() -> None:
    schema = _schema()

    assert schema["$schema"] == "https://json-schema.org/draft/2020-12/schema"
    assert schema["$id"] == "urn:eletrocopilot:schema:project:1.0"
    Draft202012Validator.check_schema(schema)


def test_historical_public_schema_keeps_project_version_1_0() -> None:
    schema = _schema()
    properties = _mapping(schema["properties"])
    version = _mapping(properties["schema_version"])

    assert version["const"] == "1.0"
    assert STREAMLIT_PROJECT_JSON_SCHEMA_VERSION == "1.4"


def test_current_export_is_not_misclassified_as_historical_1_0() -> None:
    payload = export_streamlit_project_to_json(build_residential_demo_input())
    exported: object = json.loads(payload)

    with pytest.raises(JsonSchemaValidationError):
        _validator().validate(exported)


def test_valid_public_example_is_importable_by_runtime_contract() -> None:
    data = _valid_example()

    _validator().validate(data)
    imported = import_streamlit_project_from_json(json.dumps(data))

    assert imported.nome == "Residencia exemplo"
    assert imported.tensao_padrao_v == Decimal("127")
    assert imported.ambientes[0].nome == "Sala"


@pytest.mark.parametrize(
    "path",
    [
        INVALID_VERSION_EXAMPLE_PATH,
        INVALID_EXTRA_FIELD_EXAMPLE_PATH,
    ],
)
def test_invalid_public_examples_fail_schema_and_runtime(path: Path) -> None:
    data = _load_json_object(path)

    with pytest.raises(JsonSchemaValidationError):
        _validator().validate(data)
    with pytest.raises(StreamlitInputValidationError):
        import_streamlit_project_from_json(json.dumps(data))


def test_public_schema_accepts_runtime_numeric_input_forms() -> None:
    data = _valid_example()
    project = _project(data)
    environment = _first_environment(data)
    load = _first_load(data)
    criteria = _mapping(project["criterios_condutor"])

    project["tensao_padrao_v"] = "1.27e2"
    environment["area_m2"] = 12.5
    load["potencia_va"] = "2e2"
    criteria["temperatura_ambiente_c"] = "3e1"

    _validator().validate(data)
    imported = import_streamlit_project_from_json(json.dumps(data))

    assert imported.tensao_padrao_v == Decimal("127")
    assert imported.ambientes[0].area_m2 == Decimal("12.5")
    assert imported.ambientes[0].cargas[0].potencia_va == Decimal("2E+2")


@pytest.mark.parametrize(
    ("path", "value"),
    [
        (("project", "nome"), "   "),
        (("project", "tensao_padrao_v"), "0"),
        (("project", "ambientes", 0, "area_m2"), -1),
        (("project", "ambientes", 0, "cargas", 0, "quantidade"), True),
        (
            ("project", "ambientes", 0, "cargas", 0, "quantidade"),
            MAX_LOAD_QUANTITY + 1,
        ),
    ],
)
def test_public_schema_rejects_selected_invalid_values(
    path: tuple[str | int, ...],
    value: object,
) -> None:
    data = deepcopy(_valid_example())
    current: Any = data
    for part in path[:-1]:
        current = current[part]
    current[path[-1]] = value

    with pytest.raises(JsonSchemaValidationError):
        _validator().validate(data)


def test_public_schema_limits_match_runtime_constants() -> None:
    schema = _schema()
    definitions = _mapping(schema["$defs"])

    required_text = _mapping(definitions["requiredText"])
    project_environments = _property(definitions, "project", "ambientes")
    environment_loads = _property(definitions, "environment", "cargas")
    quantity = _property(definitions, "load", "quantidade")

    assert required_text["maxLength"] == MAX_JSON_TEXT_LENGTH
    assert project_environments["maxItems"] == MAX_JSON_ENVIRONMENTS
    assert environment_loads["maxItems"] == MAX_JSON_LOADS_PER_ENVIRONMENT
    assert quantity["maximum"] == MAX_LOAD_QUANTITY


def test_public_schema_enum_values_match_domain_contract() -> None:
    schema = _load_json_object(
        PROJECT_ROOT / "schemas" / "eletrocopilot-project-1.3.schema.json"
    )
    definitions = _mapping(schema["$defs"])

    assert _string_list(_property(definitions, "load", "tipo")["enum"]) == [
        member.value for member in TipoCarga
    ]
    assert _string_list(_property(definitions, "environment", "tipo")["enum"]) == [
        member.value for member in TipoAmbiente
    ]
    assert _string_list(
        _property(definitions, "conductorCriteria", "material")["enum"]
    ) == [member.value for member in MaterialCondutor]
    assert _string_list(
        _property(definitions, "conductorCriteria", "tipo_isolacao")["enum"]
    ) == [member.value for member in TipoIsolacao]
    assert _string_list(
        _property(definitions, "conductorCriteria", "metodo_instalacao")["enum"]
    ) == [member.value for member in MetodoInstalacao]
    assert _string_list(
        _property(
            definitions,
            "conductorCriteria",
            "numero_condutores_carregados",
        )["enum"]
    ) == [member.value for member in NumeroCondutoresCarregados]
    assert _string_list(
        _property(definitions, "conductorCriteria", "tipo_instalacao")["enum"]
    ) == [member.value for member in TipoInstalacao]
