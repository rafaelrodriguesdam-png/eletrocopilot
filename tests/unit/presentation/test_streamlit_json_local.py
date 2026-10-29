"""Tests for local JSON import/export used by the Streamlit MVP."""

from __future__ import annotations

import json
import sys
import tomllib
from contextlib import nullcontext
from dataclasses import replace
from decimal import Decimal
from importlib import import_module
from pathlib import Path
from typing import Any, cast
from unittest.mock import MagicMock

import pytest
from streamlit.testing.v1 import AppTest
from streamlit_app_test_helpers import (
    CIRCUIT_CONNECTION_PLAN_STATE_KEY,
    RESULT_STATE_KEY,
    generate_results,
    generated_signature,
    label_key,
    metric_value,
    result,
)

import eletrocopilot.presentation.streamlit.json_local as json_local_module
from eletrocopilot.domain.entities import LigacaoCircuito
from eletrocopilot.domain.enums import FaseAlimentacao, TipoAmbiente, TipoCarga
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
from eletrocopilot.presentation.streamlit.circuit_connections import (
    StreamlitCircuitConnectionSelection,
    build_streamlit_circuit_connection_plan,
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


def test_import_preserves_precision_of_json_decimal_number_tokens() -> None:
    exact_area = "12.12345678901234567890"
    payload = export_streamlit_project_to_json(_sample_project())
    payload = payload.replace(
        '"area_m2": "12"',
        f'"area_m2": {exact_area}',
        1,
    )

    imported = import_streamlit_project_from_json(payload)

    assert imported.ambientes[0].area_m2 == Decimal(exact_area)
    exported_data = cast(
        dict[str, Any],
        json.loads(export_streamlit_project_to_json(imported)),
    )
    project_data = cast(dict[str, Any], exported_data["project"])
    environments_data = cast(list[dict[str, Any]], project_data["ambientes"])
    assert environments_data[0]["area_m2"] == exact_area


@pytest.mark.parametrize(
    "payload",
    (
        '{"schema_version":"1.3","schema_version":"1.3","project":{}}',
        '{"schema_version":"1.3","project":{"nome":"A","nome":"B"}}',
    ),
)
def test_import_rejects_duplicate_json_keys(payload: str) -> None:
    _assert_rejected(payload, "json.arquivo", "chaves duplicadas")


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
    decimal_values = (
        project_data["tensao_padrao_v"],
        criteria_data["temperatura_ambiente_c"],
        environments_data[0]["area_m2"],
        environments_data[0]["perimetro_m"],
        load_data["potencia_va"],
        load_data["tensao_v"],
    )

    imported = import_streamlit_project_from_json(payload)

    assert all(isinstance(value, str) for value in decimal_values)
    assert imported == project
    assert export_streamlit_project_to_json(imported) == payload
    assert isinstance(imported.criterios_condutor, StreamlitConductorCriteriaInput)


def test_import_streamlit_project_from_json_accepts_utf8_bytes() -> None:
    payload = export_streamlit_project_to_json(_sample_project()).encode("utf-8")

    imported = import_streamlit_project_from_json(payload)

    assert imported.nome == "Casa JSON"


def test_import_streamlit_project_from_json_rejects_malformed_json() -> None:
    _assert_rejected("{", "json.arquivo", "malformado")


def test_import_streamlit_project_from_json_rejects_empty_file() -> None:
    _assert_rejected("", "json.arquivo", "malformado")


def test_import_streamlit_project_from_json_rejects_blank_file() -> None:
    _assert_rejected("   ", "json.arquivo", "malformado")


def test_import_streamlit_project_from_json_rejects_invalid_utf8() -> None:
    _assert_rejected(b"\xff\xfe\x00", "json.arquivo", "UTF-8")


def test_json_size_validation_accepts_exact_upload_limit() -> None:
    payload = b"x" * MAX_JSON_UPLOAD_BYTES

    validate_json_uploaded_file_size(MAX_JSON_UPLOAD_BYTES)
    validate_json_payload_size(payload)


def test_json_size_validation_rejects_one_byte_above_limit() -> None:
    payload = b"x" * (MAX_JSON_UPLOAD_BYTES + 1)

    with pytest.raises(StreamlitInputValidationError) as upload_error:
        validate_json_uploaded_file_size(MAX_JSON_UPLOAD_BYTES + 1)
    with pytest.raises(StreamlitInputValidationError) as payload_error:
        validate_json_payload_size(payload)

    assert "1 MiB" in upload_error.value.issues[0].mensagem
    assert "1 MiB" in payload_error.value.issues[0].mensagem


def test_import_rejects_oversized_payload_before_json_loads(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fail_json_loads(_text: str, **_kwargs: object) -> object:
        raise AssertionError("json.loads nao deveria ser chamado")

    monkeypatch.setattr(cast(Any, json_local_module).json, "loads", fail_json_loads)

    _assert_rejected(
        b"x" * (MAX_JSON_UPLOAD_BYTES + 1),
        "json.arquivo",
        "1 MiB",
    )


def test_import_accepts_exact_environment_limit() -> None:
    payload = _payload_with_environments(
        [_environment_data(index) for index in range(MAX_JSON_ENVIRONMENTS)]
    )

    imported = import_streamlit_project_from_json(payload)

    assert len(imported.ambientes) == MAX_JSON_ENVIRONMENTS


def test_import_rejects_environment_limit_plus_one() -> None:
    payload = _payload_with_environments(
        [_environment_data(index) for index in range(MAX_JSON_ENVIRONMENTS + 1)]
    )

    _assert_rejected(payload, "projeto.ambientes", "100 ambientes")


def test_import_accepts_exact_loads_per_environment_limit() -> None:
    payload = _payload_with_environments(
        [_environment_data(0, MAX_JSON_LOADS_PER_ENVIRONMENT)]
    )

    imported = import_streamlit_project_from_json(payload)

    assert len(imported.ambientes[0].cargas) == MAX_JSON_LOADS_PER_ENVIRONMENT


def test_import_rejects_loads_per_environment_limit_plus_one() -> None:
    payload = _payload_with_environments(
        [_environment_data(0, MAX_JSON_LOADS_PER_ENVIRONMENT + 1)]
    )

    _assert_rejected(payload, "ambientes[0].cargas", "100 cargas especificas")


def test_import_accepts_exact_total_load_limit() -> None:
    payload = _payload_with_environments(
        [
            _environment_data(index, MAX_JSON_LOADS_PER_ENVIRONMENT)
            for index in range(MAX_JSON_TOTAL_LOADS // MAX_JSON_LOADS_PER_ENVIRONMENT)
        ]
    )

    imported = import_streamlit_project_from_json(payload)

    assert sum(len(environment.cargas) for environment in imported.ambientes) == (
        MAX_JSON_TOTAL_LOADS
    )


def test_import_rejects_total_load_limit_plus_one() -> None:
    payload = _payload_with_environments(
        [
            _environment_data(index, MAX_JSON_LOADS_PER_ENVIRONMENT)
            for index in range(MAX_JSON_TOTAL_LOADS // MAX_JSON_LOADS_PER_ENVIRONMENT)
        ]
        + [_environment_data(99, 1)]
    )

    _assert_rejected(payload, "json.project", "500 cargas especificas")


def test_import_accepts_text_with_exact_character_limit() -> None:
    text = "A" * MAX_JSON_TEXT_LENGTH
    data = _exported_data()
    project = cast(dict[str, object], data["project"])
    project["nome"] = text

    imported = import_streamlit_project_from_json(json.dumps(data))

    assert imported.nome == text


def test_streamlit_text_inputs_use_json_text_limit() -> None:
    source = STREAMLIT_APP_SOURCE.read_text(encoding="utf-8")
    expected_occurrences = 3

    assert source.count("max_chars=MAX_JSON_TEXT_LENGTH") == expected_occurrences
    for label in ("Nome do projeto", "Nome do ambiente", "Nome da carga"):
        label_index = source.index(label)
        limit_index = source.index("max_chars=MAX_JSON_TEXT_LENGTH", label_index)
        assert limit_index > label_index


@pytest.mark.parametrize(
    ("path", "expected_field"),
    [
        (("project", "nome"), "projeto.nome"),
        (("project", "ambientes", 0, "nome"), "ambientes[0].nome"),
        (
            ("project", "ambientes", 1, "cargas", 0, "nome"),
            "ambientes[1].cargas[0].nome",
        ),
    ],
)
def test_import_rejects_text_above_character_limit(
    path: tuple[str | int, ...],
    expected_field: str,
) -> None:
    text = "A" * (MAX_JSON_TEXT_LENGTH + 1)
    payload = _mutated_payload(path, text)

    _assert_rejected(payload, expected_field, "120 caracteres")


def test_json_depth_validation_accepts_exact_limit() -> None:
    value = _nested_json_value(MAX_JSON_NESTING_DEPTH)

    assert calculate_json_depth(value) == MAX_JSON_NESTING_DEPTH
    validate_json_depth(value)


def test_json_depth_validation_rejects_limit_plus_one() -> None:
    value = _nested_json_value(MAX_JSON_NESTING_DEPTH + 1)

    with pytest.raises(StreamlitInputValidationError) as exc_info:
        validate_json_depth(value)

    assert exc_info.value.issues[0].campo == "json.arquivo"
    assert "profundidade 20" in exc_info.value.issues[0].mensagem


def test_json_depth_ignores_brackets_and_quotes_inside_strings() -> None:
    value = {"texto": '{"nao": ["aumenta", "profundidade"]}'}

    assert calculate_json_depth(value) == 1


def test_json_loads_recursion_error_is_controlled(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def raise_recursion(_text: str, **_kwargs: object) -> object:
        raise RecursionError

    monkeypatch.setattr(cast(Any, json_local_module).json, "loads", raise_recursion)

    _assert_rejected(b"{}", "json.arquivo", "recursiva")


def test_json_loads_value_error_is_controlled(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def raise_value_error(_text: str, **_kwargs: object) -> object:
        raise ValueError("detalhe interno sensivel")

    monkeypatch.setattr(cast(Any, json_local_module).json, "loads", raise_value_error)

    with pytest.raises(StreamlitInputValidationError) as exc_info:
        import_streamlit_project_from_json(b"{}")

    issue = exc_info.value.issues[0]
    assert issue.campo == "json.arquivo"
    assert "valor numerico excessivamente grande ou invalido" in issue.mensagem
    assert "detalhe interno" not in issue.mensagem


def test_import_rejects_integer_literal_above_python_digit_limit_when_enabled() -> None:
    digit_limit_getter = getattr(sys, "get_int_max_str_digits", None)
    if digit_limit_getter is None:
        pytest.skip("Ambiente Python sem limite configuravel de digitos inteiros.")
    digit_limit = digit_limit_getter()
    if digit_limit <= 0:
        pytest.skip("Limite de digitos inteiros desabilitado neste ambiente.")

    payload = '{"numero": ' + ("9" * (digit_limit + 1)) + "}"

    _assert_rejected(
        payload,
        "json.arquivo",
        "valor numerico excessivamente grande ou invalido",
    )


def test_json_depth_recursion_error_is_controlled(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def raise_recursion(_value: object) -> int:
        raise RecursionError

    monkeypatch.setattr(json_local_module, "calculate_json_depth", raise_recursion)

    with pytest.raises(StreamlitInputValidationError) as exc_info:
        validate_json_depth({})

    assert exc_info.value.issues[0].campo == "json.arquivo"
    assert "recursiva" in exc_info.value.issues[0].mensagem


@pytest.mark.parametrize("payload", ["[]", '"texto"', "null"])
def test_import_streamlit_project_from_json_rejects_non_object_root(
    payload: str,
) -> None:
    _assert_rejected(payload, "json", "objeto")


def test_import_streamlit_project_from_json_rejects_empty_json_object() -> None:
    _assert_rejected("{}", "json.schema_version", "Campo obrigatorio")


def test_import_streamlit_project_from_json_rejects_missing_schema_version() -> None:
    payload = _payload_without(("schema_version",))

    _assert_rejected(payload, "json.schema_version", "Campo obrigatorio")


@pytest.mark.parametrize("version", ["0.9", "2.0"])
def test_import_streamlit_project_from_json_rejects_unknown_schema_version(
    version: str,
) -> None:
    payload = _mutated_payload(("schema_version",), version)

    _assert_rejected(payload, "json.schema_version", "Versao")


def test_import_streamlit_project_from_json_rejects_wrong_schema_type() -> None:
    payload = _mutated_payload(("schema_version",), 1)

    _assert_rejected(payload, "json.schema_version", "Versao")


def test_import_validates_declared_source_contract_before_migration(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    data = _exported_data()
    data["schema_version"] = "1.0"
    project = cast(dict[str, object], data["project"])
    project["sistema_alimentacao"] = {
        "fases_disponiveis": ["fase_1"],
        "neutro_disponivel": True,
        "tensao_fase_neutro_v": "127",
        "tensao_fase_fase_v": None,
        "origem_dados": "declarada_usuario",
    }
    migration_called = False

    def unexpected_migration(document: JsonDocument) -> JsonDocument:
        nonlocal migration_called
        migration_called = True
        return document

    monkeypatch.setattr(
        json_local_module,
        "migrate_project_json_document",
        unexpected_migration,
    )

    with pytest.raises(StreamlitInputValidationError):
        import_streamlit_project_from_json(json.dumps(data))

    assert migration_called is False


def test_import_hides_internal_migration_failure_details(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fail_migration(_document: JsonDocument) -> JsonDocument:
        raise JsonCompatibilityError(
            JsonCompatibilityReason.MIGRATION_CYCLE,
            "detalhe interno do registro sintetico",
        )

    monkeypatch.setattr(
        json_local_module,
        "migrate_project_json_document",
        fail_migration,
    )

    with pytest.raises(StreamlitInputValidationError) as exc_info:
        import_streamlit_project_from_json(
            export_streamlit_project_to_json(_sample_project())
        )

    issue = exc_info.value.issues[0]
    assert issue.campo == "json.schema_version"
    assert "nao pode ser convertido" in issue.mensagem
    assert "detalhe interno" not in issue.mensagem


def test_import_streamlit_project_from_json_rejects_unknown_root_field() -> None:
    data = _exported_data()
    data["resultado_calculado"] = {"nao": "permitido"}

    with pytest.raises(StreamlitInputValidationError) as exc_info:
        import_streamlit_project_from_json(json.dumps(data))

    assert exc_info.value.issues[0].campo == "json"
    assert "Campo desconhecido" in exc_info.value.issues[0].mensagem


def test_import_limits_reported_validation_issues() -> None:
    data = _exported_data()
    project = cast(dict[str, object], data["project"])
    project["ambientes"] = [
        {"tipo": TipoAmbiente.SALA.value}
        for _ in range((MAX_JSON_REPORTED_ISSUES // 4) + 1)
    ]

    with pytest.raises(StreamlitInputValidationError) as exc_info:
        import_streamlit_project_from_json(json.dumps(data))

    issues = exc_info.value.issues
    assert len(issues) == MAX_JSON_REPORTED_ISSUES + 1
    assert [issue.campo for issue in issues[:4]] == [
        "ambientes[0].nome",
        "ambientes[0].area_m2",
        "ambientes[0].perimetro_m",
        "ambientes[0].cargas",
    ]
    summary = issues[-1]
    assert summary.campo == "json"
    assert "outros erros de validacao" in summary.mensagem
    assert "Sala" not in summary.mensagem
    assert "ValidationError" not in summary.mensagem


def test_import_streamlit_project_from_json_rejects_extra_project_field() -> None:
    payload = _payload_with_extra(("project",), "resultado_calculado")

    with pytest.raises(StreamlitInputValidationError) as exc_info:
        import_streamlit_project_from_json(payload)

    assert exc_info.value.issues[0].campo == "json.project"
    assert "resultado_calculado" in exc_info.value.issues[0].mensagem


def test_import_streamlit_project_from_json_rejects_extra_environment_field() -> None:
    payload = _payload_with_extra(("project", "ambientes", 0), "resultado")

    with pytest.raises(StreamlitInputValidationError) as exc_info:
        import_streamlit_project_from_json(payload)

    assert exc_info.value.issues[0].campo == "ambientes[0]"
    assert "resultado" in exc_info.value.issues[0].mensagem


def test_import_streamlit_project_from_json_rejects_extra_load_field() -> None:
    payload = _payload_with_extra(
        ("project", "ambientes", 1, "cargas", 0),
        "corrente_calculada",
    )

    with pytest.raises(StreamlitInputValidationError) as exc_info:
        import_streamlit_project_from_json(payload)

    assert exc_info.value.issues[0].campo == "ambientes[1].cargas[0]"
    assert "corrente_calculada" in exc_info.value.issues[0].mensagem


def test_import_streamlit_project_from_json_rejects_extra_conductor_field() -> None:
    payload = _payload_with_extra(
        ("project", "criterios_condutor"),
        "tabela_normativa",
    )

    with pytest.raises(StreamlitInputValidationError) as exc_info:
        import_streamlit_project_from_json(payload)

    assert exc_info.value.issues[0].campo == "json.project.criterios_condutor"
    assert "tabela_normativa" in exc_info.value.issues[0].mensagem


def test_import_streamlit_project_from_json_rejects_wrong_environment_list_type() -> (
    None
):
    payload = _mutated_payload(("project", "ambientes"), "sala")

    _assert_rejected(payload, "projeto.ambientes", "lista")


def test_import_json_rejects_environment_object_instead_list() -> None:
    payload = _mutated_payload(("project", "ambientes"), {"nome": "Sala"})

    _assert_rejected(payload, "projeto.ambientes", "lista")


def test_import_streamlit_project_from_json_rejects_missing_environment_name() -> None:
    payload = _payload_without(("project", "ambientes", 0, "nome"))

    _assert_rejected(payload, "ambientes[0].nome", "Campo obrigatorio")


def test_import_streamlit_project_from_json_rejects_blank_environment_name() -> None:
    payload = _mutated_payload(("project", "ambientes", 0, "nome"), " ")

    _assert_rejected(payload, "ambientes[0].nome", "texto obrigatorio")


def test_import_streamlit_project_from_json_rejects_missing_load_name() -> None:
    payload = _payload_without(("project", "ambientes", 1, "cargas", 0, "nome"))

    _assert_rejected(payload, "ambientes[1].cargas[0].nome", "Campo obrigatorio")


def test_import_streamlit_project_from_json_rejects_blank_load_name() -> None:
    payload = _mutated_payload(("project", "ambientes", 1, "cargas", 0, "nome"), " ")

    _assert_rejected(payload, "ambientes[1].cargas[0].nome", "texto obrigatorio")


def test_import_streamlit_project_from_json_rejects_missing_conductor_criteria() -> (
    None
):
    payload = _payload_without(("project", "criterios_condutor"))

    _assert_rejected(
        payload,
        "json.project.criterios_condutor",
        "Campo obrigatorio",
    )


def test_import_streamlit_project_from_json_rejects_wrong_conductor_type() -> None:
    payload = _mutated_payload(("project", "criterios_condutor"), "cobre")

    _assert_rejected(payload, "json.project.criterios_condutor", "objeto")


def test_import_streamlit_project_from_json_rejects_wrong_loads_list_type() -> None:
    payload = _mutated_payload(("project", "ambientes", 1, "cargas"), {"nome": "X"})

    _assert_rejected(payload, "ambientes[1].cargas", "lista")


def test_import_streamlit_project_from_json_rejects_wrong_load_type_value() -> None:
    payload = _mutated_payload(("project", "ambientes", 1, "cargas", 0, "tipo"), 123)

    _assert_rejected(payload, "ambientes[1].cargas[0].tipo", "Valor nao reconhecido")


def test_import_streamlit_project_from_json_rejects_unknown_load_type() -> None:
    payload = _mutated_payload(
        ("project", "ambientes", 1, "cargas", 0, "tipo"),
        "carga_futura",
    )

    _assert_rejected(payload, "ambientes[1].cargas[0].tipo", "Valor nao reconhecido")


@pytest.mark.parametrize(
    ("path", "value", "expected_field"),
    [
        (("project", "nome"), " ", "projeto.nome"),
        (("project", "tensao_padrao_v"), "0", "projeto.tensao_padrao_v"),
        (("project", "ambientes", 0, "area_m2"), "0", "ambientes[0].area_m2"),
        (("project", "ambientes", 0, "area_m2"), "-1", "ambientes[0].area_m2"),
        (
            ("project", "ambientes", 0, "perimetro_m"),
            "0",
            "ambientes[0].perimetro_m",
        ),
        (
            ("project", "ambientes", 0, "perimetro_m"),
            "-1",
            "ambientes[0].perimetro_m",
        ),
        (
            ("project", "ambientes", 1, "cargas", 0, "potencia_va"),
            "0",
            "ambientes[1].cargas[0].potencia_va",
        ),
        (
            ("project", "ambientes", 1, "cargas", 0, "potencia_va"),
            "-10",
            "ambientes[1].cargas[0].potencia_va",
        ),
        (
            ("project", "ambientes", 1, "cargas", 0, "quantidade"),
            0,
            "ambientes[1].cargas[0].quantidade",
        ),
        (
            ("project", "ambientes", 1, "cargas", 0, "quantidade"),
            -1,
            "ambientes[1].cargas[0].quantidade",
        ),
        (
            ("project", "ambientes", 1, "cargas", 0, "quantidade"),
            1.5,
            "ambientes[1].cargas[0].quantidade",
        ),
        (
            ("project", "ambientes", 1, "cargas", 0, "tensao_v"),
            "0",
            "ambientes[1].cargas[0].tensao_v",
        ),
        (
            ("project", "ambientes", 1, "cargas", 0, "tensao_v"),
            "-220",
            "ambientes[1].cargas[0].tensao_v",
        ),
    ],
)
def test_import_streamlit_project_from_json_rejects_invalid_positive_values(
    path: tuple[str | int, ...],
    value: object,
    expected_field: str,
) -> None:
    payload = _mutated_payload(path, value)

    with pytest.raises(StreamlitInputValidationError) as exc_info:
        import_streamlit_project_from_json(payload)

    assert exc_info.value.issues[0].campo == expected_field


@pytest.mark.parametrize("quantity", [1, MAX_LOAD_QUANTITY - 1, MAX_LOAD_QUANTITY])
def test_import_accepts_operational_load_quantity_interval(quantity: int) -> None:
    payload = _mutated_payload(
        ("project", "ambientes", 1, "cargas", 0, "quantidade"),
        quantity,
    )

    imported = import_streamlit_project_from_json(payload)

    assert imported.ambientes[1].cargas[0].quantidade == quantity


@pytest.mark.parametrize(
    "quantity",
    [MAX_LOAD_QUANTITY + 1, 10**12, 10**28, int("9" * 1000)],
)
def test_import_rejects_load_quantity_above_operational_limit(
    quantity: int,
) -> None:
    payload = _mutated_payload(
        ("project", "ambientes", 1, "cargas", 0, "quantidade"),
        quantity,
    )

    _assert_rejected(
        payload,
        "ambientes[1].cargas[0].quantidade",
        str(MAX_LOAD_QUANTITY),
    )


@pytest.mark.parametrize("quantity", [1.0, "1", True, False])
def test_import_requires_real_json_integer_for_load_quantity(quantity: object) -> None:
    payload = _mutated_payload(
        ("project", "ambientes", 1, "cargas", 0, "quantidade"),
        quantity,
    )

    _assert_rejected(
        payload,
        "ambientes[1].cargas[0].quantidade",
        "inteiro valido",
    )


@pytest.mark.parametrize("value", [float("nan"), float("inf"), float("-inf")])
def test_import_streamlit_project_from_json_rejects_non_finite_numbers(
    value: float,
) -> None:
    payload = _mutated_payload(
        ("project", "ambientes", 1, "cargas", 0, "potencia_va"),
        value,
    )

    _assert_rejected(
        payload,
        "ambientes[1].cargas[0].potencia_va",
        "numero finito",
    )


_DECIMAL_JSON_FIELDS = (
    (("project", "tensao_padrao_v"), "projeto.tensao_padrao_v"),
    (
        ("project", "criterios_condutor", "temperatura_ambiente_c"),
        "condutor.temperatura_ambiente_c",
    ),
    (("project", "ambientes", 0, "area_m2"), "ambientes[0].area_m2"),
    (("project", "ambientes", 0, "perimetro_m"), "ambientes[0].perimetro_m"),
    (
        ("project", "ambientes", 1, "cargas", 0, "potencia_va"),
        "ambientes[1].cargas[0].potencia_va",
    ),
    (
        ("project", "ambientes", 1, "cargas", 0, "tensao_v"),
        "ambientes[1].cargas[0].tensao_v",
    ),
)


@pytest.mark.parametrize(("path", "expected_field"), _DECIMAL_JSON_FIELDS)
@pytest.mark.parametrize(
    "value",
    [
        float("nan"),
        float("inf"),
        float("-inf"),
        "NaN",
        "Infinity",
        "-Infinity",
    ],
)
def test_import_rejects_non_finite_values_in_every_decimal_field(
    path: tuple[str | int, ...],
    expected_field: str,
    value: object,
) -> None:
    payload = _mutated_payload(path, value)

    _assert_rejected(payload, expected_field, "numero finito")


@pytest.mark.parametrize(("path", "expected_field"), _DECIMAL_JSON_FIELDS)
@pytest.mark.parametrize(
    "value",
    [1e308, "1e308", "1e999999999", "1e-999999999"],
)
def test_import_rejects_unsafe_magnitude_in_every_decimal_field(
    path: tuple[str | int, ...],
    expected_field: str,
    value: object,
) -> None:
    payload = _mutated_payload(path, value)

    _assert_rejected(payload, expected_field, "faixa computacional segura")


@pytest.mark.parametrize(("path", "_expected_field"), _DECIMAL_JSON_FIELDS)
@pytest.mark.parametrize("value", [12, 12.5, "12", "12.5"])
def test_import_accepts_normal_numeric_forms_in_every_decimal_field(
    path: tuple[str | int, ...],
    _expected_field: str,
    value: object,
) -> None:
    payload = _mutated_payload(path, value)

    imported = import_streamlit_project_from_json(payload)

    assert imported.nome == "Casa JSON"


@pytest.mark.parametrize("value", [127, "127", 5500, "5500"])
@pytest.mark.parametrize(
    "path",
    [path for path, field in _DECIMAL_JSON_FIELDS if "temperatura" not in field],
)
def test_import_preserves_common_numeric_and_string_forms_for_positive_fields(
    path: tuple[str | int, ...],
    value: object,
) -> None:
    imported = import_streamlit_project_from_json(_mutated_payload(path, value))

    assert imported.nome == "Casa JSON"


@pytest.mark.parametrize(
    "temperature",
    [MIN_AMBIENT_TEMPERATURE_C, MAX_AMBIENT_TEMPERATURE_C],
)
def test_import_accepts_temperature_boundaries(temperature: Decimal) -> None:
    payload = _mutated_payload(
        ("project", "criterios_condutor", "temperatura_ambiente_c"),
        format(temperature, "f"),
    )

    imported = import_streamlit_project_from_json(payload)

    assert imported.criterios_condutor.temperatura_ambiente_c == temperature


@pytest.mark.parametrize(
    "temperature",
    ["-50.1", "100.1", "1e308", "0e-999999999"],
)
def test_import_rejects_temperature_outside_field_or_computational_range(
    temperature: str,
) -> None:
    payload = _mutated_payload(
        ("project", "criterios_condutor", "temperatura_ambiente_c"),
        temperature,
    )

    expected_message = (
        "faixa computacional segura"
        if temperature in {"1e308", "0e-999999999"}
        else "entre -50 e 100"
    )
    _assert_rejected(
        payload,
        "condutor.temperatura_ambiente_c",
        expected_message,
    )


@pytest.mark.parametrize(
    "value",
    ["1e-12", "9.999999999999999999999999999e12"],
)
@pytest.mark.parametrize(
    "path",
    [path for path, field in _DECIMAL_JSON_FIELDS if "temperatura" not in field],
)
def test_import_accepts_computational_boundaries_for_positive_decimal_fields(
    path: tuple[str | int, ...],
    value: str,
) -> None:
    imported = import_streamlit_project_from_json(_mutated_payload(path, value))

    assert imported.nome == "Casa JSON"


def test_import_streamlit_project_from_json_rejects_unknown_environment_type() -> None:
    payload = _mutated_payload(("project", "ambientes", 0, "tipo"), "castelo")

    with pytest.raises(StreamlitInputValidationError) as exc_info:
        import_streamlit_project_from_json(payload)

    assert exc_info.value.issues[0].campo == "ambientes[0].tipo"


def test_import_json_rejects_unknown_conductor_criteria() -> None:
    payload = _mutated_payload(
        ("project", "criterios_condutor", "material"),
        "material_secreto",
    )

    with pytest.raises(StreamlitInputValidationError) as exc_info:
        import_streamlit_project_from_json(payload)

    assert exc_info.value.issues[0].campo == "condutor.material"


def test_import_streamlit_project_from_json_preserves_special_characters() -> None:
    project = StreamlitProjectInput(
        nome="Casa São João - QA #15.2",
        tensao_padrao_v=Decimal("127"),
        ambientes=(
            StreamlitEnvironmentInput(
                nome="Cozinha gourmet / área social",
                tipo=TipoAmbiente.COZINHA,
                area_m2=Decimal("14.5"),
                perimetro_m=Decimal("16.25"),
                cargas=(
                    StreamlitLoadInput(
                        nome="Forno elétrico inox 220 V",
                        tipo=TipoCarga.TUE,
                        potencia_va=Decimal("3200"),
                        quantidade=1,
                        tensao_v=Decimal("220"),
                    ),
                ),
            ),
        ),
    )

    imported = import_streamlit_project_from_json(
        export_streamlit_project_to_json(project)
    )

    assert imported == project


def test_import_streamlit_project_from_json_accepts_names_at_text_limit() -> None:
    project_name = "P" * MAX_JSON_TEXT_LENGTH
    environment_name = "A" * MAX_JSON_TEXT_LENGTH
    load_name = "C" * MAX_JSON_TEXT_LENGTH
    project = StreamlitProjectInput(
        nome=project_name,
        tensao_padrao_v=Decimal("127"),
        ambientes=(
            StreamlitEnvironmentInput(
                nome=environment_name,
                tipo=TipoAmbiente.SALA,
                area_m2=Decimal("20"),
                perimetro_m=Decimal("18"),
                cargas=(
                    StreamlitLoadInput(
                        nome=load_name,
                        tipo=TipoCarga.EQUIPAMENTO_ESPECIFICO,
                        potencia_va=Decimal("800"),
                        quantidade=1,
                    ),
                ),
            ),
        ),
    )

    imported = import_streamlit_project_from_json(
        export_streamlit_project_to_json(project)
    )

    assert imported.nome == project_name
    assert imported.ambientes[0].nome == environment_name
    assert imported.ambientes[0].cargas[0].nome == load_name


def test_residential_demo_can_be_exported_and_imported() -> None:
    demo = build_residential_demo_input()
    payload = export_streamlit_project_to_json(demo)

    imported = import_streamlit_project_from_json(payload)

    assert imported == demo
    assert len(imported.ambientes) >= 5
    assert any(environment.cargas for environment in imported.ambientes)


def test_flow_generates_results_after_imported_json() -> None:
    imported = import_streamlit_project_from_json(
        export_streamlit_project_to_json(_sample_project())
    )

    result = execute_streamlit_mvp_flow(imported)

    assert result.projeto.nome == "Casa JSON"
    assert result.divisao_circuitos.circuitos
    assert all(
        status.status.value == "bloqueado"
        for status in result.status_dimensionamento_condutores
    )


def test_import_valid_json_after_invalid_json_succeeds() -> None:
    invalid_payload = _mutated_payload(("project", "ambientes", 0, "area_m2"), "-1")
    with pytest.raises(StreamlitInputValidationError):
        import_streamlit_project_from_json(invalid_payload)

    imported = import_streamlit_project_from_json(
        export_streamlit_project_to_json(_sample_project())
    )

    assert imported == _sample_project()

    result = execute_streamlit_mvp_flow(imported)

    assert result.projeto.nome == "Casa JSON"
    assert result.divisao_circuitos.circuitos
    assert all(
        status.status.value == "bloqueado"
        for status in result.status_dimensionamento_condutores
    )


def test_edit_and_remove_helpers_work_after_imported_json() -> None:
    imported = import_streamlit_project_from_json(
        export_streamlit_project_to_json(_sample_project())
    )
    updated_environment = StreamlitEnvironmentInput(
        nome="Sala importada",
        tipo=TipoAmbiente.SALA,
        area_m2=Decimal("13"),
        perimetro_m=Decimal("15"),
    )

    edited = replace_streamlit_environment(
        imported.ambientes,
        0,
        updated_environment,
    )
    without_load = remove_streamlit_load(edited, 1, 0)
    without_environment = remove_streamlit_environment(without_load, 0)

    assert edited[0].nome == "Sala importada"
    assert without_load[1].cargas == ()
    assert len(without_environment) == 1


def test_streamlit_import_applies_state_only_after_valid_json() -> None:
    source = STREAMLIT_APP_SOURCE.read_text(encoding="utf-8")

    size_check = source.index("validate_json_uploaded_file_size(uploaded_file.size)")
    import_call = source.index(
        "imported_bundle = import_streamlit_project_bundle_from_json"
    )
    getvalue_call = source.index("uploaded_file.getvalue()", size_check)
    error_handler = source.index("except StreamlitInputValidationError", import_call)
    project_state_load = source.index(
        "imported_bundle.project",
        import_call,
    )
    plan_state_load = source.index(
        "imported_bundle.plano_ligacoes_circuitos",
        project_state_load,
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
    flow = result(app)
    supply = flow.projeto.sistema_alimentacao
    assert supply is not None
    before_plan = build_streamlit_circuit_connection_plan(
        divisao=flow.divisao_circuitos,
        sistema=supply,
        selecoes=(
            StreamlitCircuitConnectionSelection(
                identificacao_circuito=flow.divisao_circuitos.circuitos[
                    0
                ].identificacao,
                ligacao=LigacaoCircuito(
                    fases_utilizadas=(FaseAlimentacao.FASE_1,),
                    neutro_utilizado=True,
                ),
            ),
        ),
    )
    app.session_state[CIRCUIT_CONNECTION_PLAN_STATE_KEY] = before_plan
    app.run(timeout=10)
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

    assert app.session_state[CIRCUIT_CONNECTION_PLAN_STATE_KEY] == before_plan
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


@pytest.mark.parametrize("page", ("overview.py", "project.py"))
def test_json_uploader_advertises_exact_one_mib_limit(page: str) -> None:
    app = AppTest.from_file(str(PROJECT_ROOT / "streamlit_app.py")).run(timeout=10)
    app = app.switch_page(f"src/eletrocopilot/presentation/streamlit/pages/{page}").run(
        timeout=10
    )
    assert (
        app.file_uploader[0].proto.max_upload_size_mb * 1024**2 == MAX_JSON_UPLOAD_BYTES
    )
    text = "\n".join(element.value for element in app.caption)
    assert "Limite: 1 MiB (1.048.576 bytes) por arquivo JSON." in text
    assert app.exception == []


def test_json_upload_server_config_reserves_multipart_margin() -> None:
    config = tomllib.loads((PROJECT_ROOT / ".streamlit/config.toml").read_text())
    assert config["server"]["maxUploadSize"] == 2
    assert config["client"]["toolbarMode"] == "minimal"


def test_valid_utf8_json_import_at_exact_byte_limit() -> None:
    project = replace(_sample_project(), nome="Projeto fictício — São José")
    payload = export_streamlit_project_to_json(project).encode("utf-8")
    assert len(payload) > len(payload.decode("utf-8"))
    padded = payload + b" " * (MAX_JSON_UPLOAD_BYTES - len(payload))
    assert len(padded) == MAX_JSON_UPLOAD_BYTES
    assert import_streamlit_project_from_json(padded) == project
    _assert_rejected(padded + b" ", "json.arquivo", "1 MiB")


def test_oversized_json_is_rejected_before_decoding() -> None:
    _assert_rejected(b"\xff" * (MAX_JSON_UPLOAD_BYTES + 1), "json.arquivo", "1 MiB")


def test_json_import_rejects_metadata_before_reading_body(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    module = import_module("eletrocopilot.presentation.streamlit.app")
    uploaded = MagicMock(size=MAX_JSON_UPLOAD_BYTES + 1)
    uploaded.getvalue.side_effect = AssertionError("body must not be read")
    warning = MagicMock()
    monkeypatch.setattr(module.st, "expander", lambda *_a, **_k: nullcontext())
    for name in ("subheader", "caption"):
        monkeypatch.setattr(module.st, name, MagicMock())
    monkeypatch.setattr(module.st, "file_uploader", MagicMock(return_value=uploaded))
    monkeypatch.setattr(module.st, "button", MagicMock(return_value=True))
    monkeypatch.setattr(module.st, "warning", warning)
    module._render_json_import()
    uploaded.getvalue.assert_not_called()
    assert any("1 MiB" in str(call) for call in warning.call_args_list)
