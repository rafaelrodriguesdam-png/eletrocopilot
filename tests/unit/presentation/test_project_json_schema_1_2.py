"Tests for current JSON Schema 1.4 and frozen historical contracts."

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, cast

import pytest
from jsonschema import Draft202012Validator
from jsonschema.exceptions import ValidationError as JsonSchemaValidationError

from eletrocopilot.domain.entities import LigacaoCircuito
from eletrocopilot.domain.enums import FaseAlimentacao
from eletrocopilot.engineering.circuits import (
    AssociacaoLigacaoCircuito,
    PlanoLigacoesCircuitos,
)
from eletrocopilot.presentation.streamlit.demo import (
    build_residential_demo_input,
)
from eletrocopilot.presentation.streamlit.json_local import (
    STREAMLIT_PROJECT_JSON_SCHEMA_VERSION,
    export_streamlit_project_to_json,
)

PROJECT_ROOT = Path(__file__).resolve().parents[3]
SCHEMA_11_PATH = PROJECT_ROOT / "schemas" / "eletrocopilot-project-1.1.schema.json"
HISTORICAL_SCHEMA_12_PATH = (
    PROJECT_ROOT / "schemas" / "eletrocopilot-project-1.2.schema.json"
)
CURRENT_SCHEMA_PATH = PROJECT_ROOT / "schemas" / "eletrocopilot-project-1.7.schema.json"

HISTORICAL_SCHEMA_1_1_SHA256 = (
    "e88f08415b25a9b2e6dde0ea49bcf169b5b2db1244475d746ad3fbd5d6281837"
)
HISTORICAL_SCHEMA_1_2_SHA256 = (
    "995cb7d1c10ecdbaa07975148f6ae589465b5773c3e2861e35e99af43d801457"
)

JsonObject = dict[str, Any]


def _load(path: Path) -> JsonObject:
    value: object = json.loads(path.read_text(encoding="utf-8"))
    assert isinstance(value, dict)
    return cast(JsonObject, value)


def _schema() -> JsonObject:
    return _load(CURRENT_SCHEMA_PATH)


def _validator() -> Draft202012Validator:
    return Draft202012Validator(_schema())


def _plan() -> PlanoLigacoesCircuitos:
    return PlanoLigacoesCircuitos(
        assinatura_divisao="a" * 64,
        assinatura_alimentacao="b" * 64,
        associacoes=(
            AssociacaoLigacaoCircuito(
                identificacao_circuito="CIR-ILU-01",
                ligacao=LigacaoCircuito(
                    fases_utilizadas=(FaseAlimentacao.FASE_1,),
                    neutro_utilizado=True,
                ),
            ),
        ),
    )


def test_current_public_schema_is_valid_draft_2020_12() -> None:
    schema = _schema()

    assert schema["$schema"] == ("https://json-schema.org/draft/2020-12/schema")
    assert schema["$id"] == "urn:eletrocopilot:schema:project:1.7"
    Draft202012Validator.check_schema(schema)


def test_current_public_schema_matches_runtime_version() -> None:
    properties = cast(JsonObject, _schema()["properties"])
    version = cast(JsonObject, properties["schema_version"])

    assert STREAMLIT_PROJECT_JSON_SCHEMA_VERSION == "1.7"
    assert version["const"] == "1.7"


def test_historical_schema_1_1_is_frozen() -> None:
    digest = hashlib.sha256(SCHEMA_11_PATH.read_bytes()).hexdigest()

    assert digest == HISTORICAL_SCHEMA_1_1_SHA256


def test_historical_schema_1_2_is_frozen() -> None:
    digest = hashlib.sha256(HISTORICAL_SCHEMA_12_PATH.read_bytes()).hexdigest()

    assert digest == HISTORICAL_SCHEMA_1_2_SHA256


@pytest.mark.parametrize(
    "environment_type",
    ["cozinha_area_servico", "analogo_cozinha_servico"],
)
def test_current_schema_accepts_new_environment_types(
    environment_type: str,
) -> None:
    exported = json.loads(
        export_streamlit_project_to_json(build_residential_demo_input())
    )
    environments = cast(JsonObject, exported["project"])["ambientes"]
    assert isinstance(environments, list)
    cast(JsonObject, environments[0])["tipo"] = environment_type

    _validator().validate(exported)


def test_historical_schema_1_2_rejects_new_environment_types() -> None:
    exported = json.loads(
        export_streamlit_project_to_json(build_residential_demo_input())
    )
    exported["schema_version"] = "1.2"
    environments = cast(JsonObject, cast(JsonObject, exported["project"])["ambientes"])
    assert isinstance(environments, list)
    cast(JsonObject, environments[0])["tipo"] = "cozinha_area_servico"
    historical_validator = Draft202012Validator(_load(HISTORICAL_SCHEMA_12_PATH))

    with pytest.raises(JsonSchemaValidationError):
        historical_validator.validate(exported)


@pytest.mark.parametrize("with_plan", [False, True])
def test_current_export_matches_public_1_4_schema(
    with_plan: bool,
) -> None:
    payload = export_streamlit_project_to_json(
        build_residential_demo_input(),
        plano_ligacoes_circuitos=_plan() if with_plan else None,
    )

    exported: object = json.loads(payload)
    _validator().validate(exported)


def test_public_1_3_schema_rejects_explicit_null_plan() -> None:
    exported = json.loads(
        export_streamlit_project_to_json(build_residential_demo_input())
    )
    exported["plano_ligacoes_circuitos"] = None

    with pytest.raises(JsonSchemaValidationError):
        _validator().validate(exported)


def test_public_1_3_schema_rejects_uppercase_plan_digest() -> None:
    exported = json.loads(
        export_streamlit_project_to_json(
            build_residential_demo_input(),
            plano_ligacoes_circuitos=_plan(),
        )
    )

    plan = cast(JsonObject, exported["plano_ligacoes_circuitos"])
    plan["assinatura_divisao"] = "A" * 64

    with pytest.raises(JsonSchemaValidationError):
        _validator().validate(exported)


def test_public_1_3_schema_rejects_duplicate_connection_phases() -> None:
    exported = json.loads(
        export_streamlit_project_to_json(
            build_residential_demo_input(),
            plano_ligacoes_circuitos=_plan(),
        )
    )

    plan = cast(JsonObject, exported["plano_ligacoes_circuitos"])
    associations = cast(
        list[JsonObject],
        plan["associacoes"],
    )
    connection = cast(
        JsonObject,
        associations[0]["ligacao"],
    )
    connection["fases_utilizadas"] = ["fase_1", "fase_1"]

    with pytest.raises(JsonSchemaValidationError):
        _validator().validate(exported)


def test_public_1_3_schema_rejects_single_phase_without_neutral() -> None:
    exported = json.loads(
        export_streamlit_project_to_json(
            build_residential_demo_input(),
            plano_ligacoes_circuitos=_plan(),
        )
    )

    plan = cast(JsonObject, exported["plano_ligacoes_circuitos"])
    associations = cast(
        list[JsonObject],
        plan["associacoes"],
    )
    connection = cast(
        JsonObject,
        associations[0]["ligacao"],
    )
    connection["neutro_utilizado"] = False

    with pytest.raises(JsonSchemaValidationError):
        _validator().validate(exported)
