"Tests for the current EletroCopilot project JSON Schema 1.2."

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
SCHEMA_12_PATH = PROJECT_ROOT / "schemas" / "eletrocopilot-project-1.2.schema.json"

HISTORICAL_SCHEMA_1_1_SHA256 = (
    "e88f08415b25a9b2e6dde0ea49bcf169b5b2db1244475d746ad3fbd5d6281837"
)

JsonObject = dict[str, Any]


def _load(path: Path) -> JsonObject:
    value: object = json.loads(path.read_text(encoding="utf-8"))
    assert isinstance(value, dict)
    return cast(JsonObject, value)


def _schema() -> JsonObject:
    return _load(SCHEMA_12_PATH)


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
    assert schema["$id"] == "urn:eletrocopilot:schema:project:1.2"
    Draft202012Validator.check_schema(schema)


def test_current_public_schema_matches_runtime_version() -> None:
    properties = cast(JsonObject, _schema()["properties"])
    version = cast(JsonObject, properties["schema_version"])

    assert STREAMLIT_PROJECT_JSON_SCHEMA_VERSION == "1.2"
    assert version["const"] == "1.2"


def test_historical_schema_1_1_is_frozen() -> None:
    digest = hashlib.sha256(SCHEMA_11_PATH.read_bytes()).hexdigest()

    assert digest == HISTORICAL_SCHEMA_1_1_SHA256


@pytest.mark.parametrize("with_plan", [False, True])
def test_current_export_matches_public_1_2_schema(
    with_plan: bool,
) -> None:
    payload = export_streamlit_project_to_json(
        build_residential_demo_input(),
        plano_ligacoes_circuitos=_plan() if with_plan else None,
    )

    exported: object = json.loads(payload)
    _validator().validate(exported)


def test_public_1_2_schema_rejects_explicit_null_plan() -> None:
    exported = json.loads(
        export_streamlit_project_to_json(build_residential_demo_input())
    )
    exported["plano_ligacoes_circuitos"] = None

    with pytest.raises(JsonSchemaValidationError):
        _validator().validate(exported)


def test_public_1_2_schema_rejects_uppercase_plan_digest() -> None:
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


def test_public_1_2_schema_rejects_duplicate_connection_phases() -> None:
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


def test_public_1_2_schema_rejects_single_phase_without_neutral() -> None:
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
