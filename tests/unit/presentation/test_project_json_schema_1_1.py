"""Tests for the historical EletroCopilot project JSON Schema 1.1."""

from __future__ import annotations

import hashlib
import json
from dataclasses import replace
from decimal import Decimal
from pathlib import Path
from typing import Any, cast

import pytest
from jsonschema import Draft202012Validator
from jsonschema.exceptions import ValidationError as JsonSchemaValidationError

from eletrocopilot.domain.enums import FaseAlimentacao, OrigemDadosAlimentacao
from eletrocopilot.presentation.streamlit import (
    STREAMLIT_PROJECT_JSON_SCHEMA_VERSION,
    StreamlitInputValidationError,
    build_residential_demo_input,
    export_streamlit_project_to_json,
    import_streamlit_project_from_json,
)
from eletrocopilot.presentation.streamlit.flow import StreamlitSupplySystemInput

PROJECT_ROOT = Path(__file__).resolve().parents[3]
SCHEMA_10_PATH = PROJECT_ROOT / "schemas" / "eletrocopilot-project-1.0.schema.json"
SCHEMA_11_PATH = PROJECT_ROOT / "schemas" / "eletrocopilot-project-1.1.schema.json"
VALID_PATH = (
    PROJECT_ROOT / "schemas" / "examples" / "eletrocopilot-project-1.1.valid.json"
)
VALID_NO_SUPPLY_PATH = (
    PROJECT_ROOT
    / "schemas"
    / "examples"
    / "eletrocopilot-project-1.1.valid-without-supply.json"
)
INVALID_SUPPLY_PATH = (
    PROJECT_ROOT
    / "schemas"
    / "examples"
    / "eletrocopilot-project-1.1.invalid-supply.json"
)

HISTORICAL_SCHEMA_1_0_SHA256 = (
    "6809e15c20b23fadf2c4a3683dfcf0394865844fef93d6819090abd870adcb6e"
)
JsonObject = dict[str, Any]


def _load(path: Path) -> JsonObject:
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
    return _load(SCHEMA_11_PATH)


def _validator() -> Draft202012Validator:
    return Draft202012Validator(_schema())


def _supply() -> StreamlitSupplySystemInput:
    return StreamlitSupplySystemInput(
        fases_disponiveis=(FaseAlimentacao.FASE_2, FaseAlimentacao.FASE_1),
        neutro_disponivel=True,
        tensao_fase_neutro_v=Decimal("127"),
        tensao_fase_fase_v=Decimal("220"),
        origem_dados=OrigemDadosAlimentacao.DECLARADA_USUARIO,
    )


def test_current_public_schema_is_valid_draft_2020_12() -> None:
    schema = _schema()
    assert schema["$schema"] == "https://json-schema.org/draft/2020-12/schema"
    assert schema["$id"] == "urn:eletrocopilot:schema:project:1.1"
    Draft202012Validator.check_schema(schema)


def test_historical_public_schema_keeps_version_1_1() -> None:
    version = _mapping(_mapping(_schema()["properties"])["schema_version"])
    assert STREAMLIT_PROJECT_JSON_SCHEMA_VERSION == "1.6"
    assert version["const"] == "1.1"


def test_historical_schema_1_0_is_frozen() -> None:
    digest = hashlib.sha256(SCHEMA_10_PATH.read_bytes()).hexdigest()
    assert digest == HISTORICAL_SCHEMA_1_0_SHA256


@pytest.mark.parametrize(
    ("path", "expects_supply"), [(VALID_PATH, True), (VALID_NO_SUPPLY_PATH, False)]
)
def test_public_1_1_examples_validate_and_import(
    path: Path, expects_supply: bool
) -> None:
    data = _load(path)
    _validator().validate(data)
    imported = import_streamlit_project_from_json(json.dumps(data))
    assert (imported.sistema_alimentacao is not None) is expects_supply
    if imported.sistema_alimentacao is not None:
        assert imported.sistema_alimentacao.fases_disponiveis == (
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_2,
        )
        assert imported.sistema_alimentacao.tensao_fase_neutro_v == Decimal("127")
        assert imported.sistema_alimentacao.tensao_fase_fase_v == Decimal("220")


def test_invalid_supply_example_fails_schema_and_runtime() -> None:
    data = _load(INVALID_SUPPLY_PATH)
    with pytest.raises(JsonSchemaValidationError):
        _validator().validate(data)
    with pytest.raises(StreamlitInputValidationError):
        import_streamlit_project_from_json(json.dumps(data))


@pytest.mark.parametrize("with_supply", [False, True])
def test_current_export_matches_public_1_1_schema(with_supply: bool) -> None:
    project = replace(
        build_residential_demo_input(),
        sistema_alimentacao=_supply() if with_supply else None,
    )
    exported: object = json.loads(export_streamlit_project_to_json(project))
    assert isinstance(exported, dict)
    exported["schema_version"] = "1.1"
    for room in cast(
        list[JsonObject], cast(JsonObject, exported["project"])["ambientes"]
    ):
        room.pop("quantidade_pontos_tug_prevista")
        room.pop("justificativa_analogia")
    _validator().validate(exported)
    project_data = cast(JsonObject, exported["project"])
    if with_supply:
        supply = _mapping(project_data["sistema_alimentacao"])
        assert supply["fases_disponiveis"] == ["fase_1", "fase_2"]
    else:
        assert "sistema_alimentacao" not in project_data


def test_supply_schema_enum_values_match_domain_contract() -> None:
    defs = _mapping(_schema()["$defs"])
    supply = _mapping(defs["supplySystem"])
    properties = _mapping(supply["properties"])
    phases = _mapping(properties["fases_disponiveis"])
    items = _mapping(phases["items"])
    origin = _mapping(properties["origem_dados"])
    assert _string_list(items["enum"]) == [item.value for item in FaseAlimentacao]
    assert _string_list(origin["enum"]) == [
        item.value for item in OrigemDadosAlimentacao
    ]
    assert phases["minItems"] == 1
    assert phases["maxItems"] == 3
    assert phases["uniqueItems"] is True


def test_public_schema_rejects_duplicate_phases() -> None:
    data = _load(VALID_PATH)
    supply = _mapping(_mapping(data["project"])["sistema_alimentacao"])
    supply["fases_disponiveis"] = ["fase_1", "fase_1"]
    with pytest.raises(JsonSchemaValidationError):
        _validator().validate(data)
    with pytest.raises(StreamlitInputValidationError):
        import_streamlit_project_from_json(json.dumps(data))
