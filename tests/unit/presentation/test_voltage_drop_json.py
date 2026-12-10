"""Versioned input-only persistence and real session/backup preservation."""

from __future__ import annotations

import json
from copy import deepcopy
from dataclasses import replace
from decimal import Decimal
from pathlib import Path
from typing import Any, cast
from unittest.mock import patch

import pytest
import streamlit as st
from jsonschema import Draft202012Validator
from streamlit_app_test_helpers import (
    click_button,
    generate_results,
    import_uploaded_json,
    start_app,
    upload_json,
)

from eletrocopilot.domain.enums import MaterialCondutor
from eletrocopilot.domain.value_objects import BitolaCondutorMM2, ComprimentoM
from eletrocopilot.engineering.voltage_drop import (
    DeclaredVoltageDropLimit,
    VoltageDropCableParameters,
    VoltageDropHypothesis,
)
from eletrocopilot.presentation.streamlit.app import _VOLTAGE_DROP_PARAMETERS_STATE_KEY
from eletrocopilot.presentation.streamlit.demo import build_residential_demo_input
from eletrocopilot.presentation.streamlit.flow import (
    StreamlitCircuitLengthInput,
    StreamlitInputValidationError,
    StreamlitProjectInput,
)
from eletrocopilot.presentation.streamlit.json_compatibility import (
    migrate_project_json_document,
)
from eletrocopilot.presentation.streamlit.json_local import (
    build_streamlit_project_json_data,
    export_streamlit_project_to_json,
    import_streamlit_project_from_json,
)
from eletrocopilot.presentation.streamlit.voltage_drop_inputs import (
    StreamlitVoltageDropParametersInput,
)

ROOT = Path(__file__).resolve().parents[3]
D = Decimal


def _project() -> StreamlitProjectInput:
    settings = StreamlitVoltageDropParametersInput(
        "CIR-ILU-01",
        "a" * 64,
        VoltageDropCableParameters(
            D("7.123456789012345678901234567"),
            D("0.08"),
            MaterialCondutor.COBRE,
            BitolaCondutorMM2(D("2.5")),
            "Cabo fictício",
            D("70"),
            D("60"),
            "Dois condutores iguais",
            "Referência fictícia — revisão técnica",
            "1",
        ),
        D("0.8123456789012345678901234567"),
        VoltageDropHypothesis.TWO_EQUAL_CONDUCTORS_SINUSOIDAL_END_LOAD,
        "Hipótese acadêmica explicitamente declarada.",
        DeclaredVoltageDropLimit(
            D("3.123456789012345678901234567"),
            "Critério fictício",
            "Somente o trecho declarado",
        ),
    )
    return replace(
        build_residential_demo_input(),
        parametros_queda_tensao=(settings,),
        comprimentos_circuitos=(
            StreamlitCircuitLengthInput(
                "CIR-ILU-01", "a" * 64, ComprimentoM(D("18.25"))
            ),
        ),
    )


def _data() -> dict[str, Any]:
    return cast(
        dict[str, Any], json.loads(export_streamlit_project_to_json(_project()))
    )


def test_exact_round_trip_schema_and_single_authoritative_route_length() -> None:
    project = _project()
    payload = export_streamlit_project_to_json(project)
    data = json.loads(payload)
    assert data["schema_version"] == "1.7"
    settings = data["parametros_queda_tensao"][0]
    assert "comprimento_m" not in settings
    assert settings["parametros"]["secao_mm2"] == "2.5"
    assert (
        settings["parametros"]["resistencia_ohm_km"] == "7.123456789012345678901234567"
    )
    assert settings["cos_phi"] == "0.8123456789012345678901234567"
    assert import_streamlit_project_from_json(payload) == project
    schema = json.loads(
        (ROOT / "schemas/eletrocopilot-project-1.7.schema.json").read_text()
    )
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema).validate(data)
    assert data["comprimentos_circuitos"][0]["comprimento_m"] == "18.25"


def test_unquoted_json_decimal_tokens_preserve_all_significant_digits() -> None:
    payload = export_streamlit_project_to_json(_project())
    payload = payload.replace(
        '"7.123456789012345678901234567"', "7.123456789012345678901234567"
    )
    assert import_streamlit_project_from_json(payload) == _project()


@pytest.mark.parametrize("version", ["1.0", "1.1", "1.2", "1.3", "1.4", "1.5"])
def test_legacy_versions_migrate_without_inventing_settings_or_modifying_original(
    version: str,
) -> None:
    data = build_streamlit_project_json_data(build_residential_demo_input())
    data["schema_version"] = version
    project = data["project"]
    assert isinstance(project, dict)
    if version == "1.0":
        project.pop("sistema_alimentacao", None)
    if version in {"1.0", "1.1", "1.2", "1.3"}:
        for room in project["ambientes"]:
            room.pop("quantidade_pontos_tug_prevista", None)
            room.pop("justificativa_analogia", None)
    original = deepcopy(data)
    imported = import_streamlit_project_from_json(json.dumps(data))
    assert imported.parametros_queda_tensao == ()
    assert imported.comprimentos_circuitos == ()
    assert data == original
    migrated = migrate_project_json_document(data)
    assert migrated["schema_version"] == "1.7"
    assert "parametros_queda_tensao" not in migrated


def test_historical_1_5_stays_strict_and_keeps_stored_lengths() -> None:
    data = _data()
    data.pop("parametros_queda_tensao")
    data["schema_version"] = "1.5"
    schema = json.loads(
        (ROOT / "schemas/eletrocopilot-project-1.5.schema.json").read_text()
    )
    Draft202012Validator(schema).validate(data)
    imported = import_streamlit_project_from_json(json.dumps(data))
    assert imported.comprimentos_circuitos == _project().comprimentos_circuitos
    assert imported.parametros_queda_tensao == ()
    data["parametros_queda_tensao"] = _data()["parametros_queda_tensao"]
    with pytest.raises(StreamlitInputValidationError):
        import_streamlit_project_from_json(json.dumps(data))


@pytest.mark.parametrize(
    "field,value",
    [
        ("cos_phi", "NaN"),
        ("cos_phi", "Infinity"),
        ("cos_phi", True),
        ("cos_phi", "0"),
        ("cos_phi", "1.01"),
        ("cos_phi", "1e99"),
        ("hipotese", "trifasico"),
        ("assinatura_composicao", "bad"),
        ("identificacao_circuito", ""),
        ("justificativa_modelo", ""),
        ("corrente", "10"),
        ("comprimento_m", "18.25"),
        ("resultado", {}),
    ],
)
def test_invalid_or_derived_setting_fields_are_rejected(
    field: str, value: object
) -> None:
    data = _data()
    data["parametros_queda_tensao"][0][field] = value
    with pytest.raises(StreamlitInputValidationError, match="parametros_queda_tensao"):
        import_streamlit_project_from_json(json.dumps(data))


@pytest.mark.parametrize(
    "field,value",
    [
        ("resistencia_ohm_km", "0"),
        ("resistencia_ohm_km", "-1"),
        ("reatancia_ohm_km", "-1"),
        ("reatancia_ohm_km", "0"),
        ("secao_mm2", "0"),
        ("frequencia_hz", "0"),
        ("temperatura_condutor_c", "-273.15"),
        ("fonte", ""),
        ("revisao_fonte", ""),
        ("material", "inventado"),
        ("resistencia_ohm_km", "1e-99"),
        ("resistencia_ohm_km", False),
        ("resistencia_ohm_km", "1.12345678901234567890123456789"),
    ],
)
def test_invalid_cable_parameters_cannot_enter_the_session(
    field: str, value: object
) -> None:
    data = _data()
    data["parametros_queda_tensao"][0]["parametros"][field] = value
    with pytest.raises(StreamlitInputValidationError):
        import_streamlit_project_from_json(json.dumps(data))


@pytest.mark.parametrize("value", ["0", "100", "-1", "NaN", True])
def test_limit_range_remains_explicit_without_default(value: object) -> None:
    data = _data()
    data["parametros_queda_tensao"][0]["limite"]["percentual"] = value
    with pytest.raises(StreamlitInputValidationError):
        import_streamlit_project_from_json(json.dumps(data))


def test_zero_reactance_needs_a_persisted_justification_and_limit_can_be_absent() -> (
    None
):
    data = _data()
    setting = data["parametros_queda_tensao"][0]
    setting.pop("limite")
    setting["parametros"]["reatancia_ohm_km"] = "0"
    setting["parametros"][
        "justificativa_reatancia_zero"
    ] = "Hipótese resistiva fictícia."
    imported = import_streamlit_project_from_json(json.dumps(data))
    assert imported.parametros_queda_tensao[0].limite is None
    assert imported.parametros_queda_tensao[0].parametros.justificativa_reatancia_zero
    assert (
        import_streamlit_project_from_json(export_streamlit_project_to_json(imported))
        == imported
    )


@pytest.mark.parametrize("value", [None, {}, [None]])
def test_optional_collection_must_be_omitted_or_a_valid_array(value: object) -> None:
    data = _data()
    data["parametros_queda_tensao"] = value
    with pytest.raises(StreamlitInputValidationError):
        import_streamlit_project_from_json(json.dumps(data))


def test_duplicate_and_excess_settings_are_rejected() -> None:
    data = _data()
    setting = data["parametros_queda_tensao"][0]
    data["parametros_queda_tensao"] = [setting, setting]
    with pytest.raises(StreamlitInputValidationError, match="apenas um"):
        import_streamlit_project_from_json(json.dumps(data))
    data["parametros_queda_tensao"] = [
        dict(setting, identificacao_circuito=f"CIR-{n}") for n in range(504)
    ]
    with pytest.raises(StreamlitInputValidationError):
        import_streamlit_project_from_json(json.dumps(data))


def test_settings_without_a_length_and_orphans_are_preserved_as_inputs() -> None:
    project = _project()
    settings = replace(
        project.parametros_queda_tensao[0], identificacao_circuito="CIR-REMOVIDO"
    )
    project = replace(
        project, parametros_queda_tensao=(settings,), comprimentos_circuitos=()
    )
    assert (
        import_streamlit_project_from_json(export_streamlit_project_to_json(project))
        == project
    )


def test_repeated_nested_json_keys_are_rejected() -> None:
    payload = export_streamlit_project_to_json(_project())
    payload = payload.replace('"cos_phi":', '"cos_phi":"1", "cos_phi":', 1)
    with pytest.raises(StreamlitInputValidationError):
        import_streamlit_project_from_json(payload)


def test_real_import_export_backup_cancel_and_replace_preserve_the_new_inputs() -> None:
    project = _project()
    app = import_uploaded_json(
        upload_json(start_app(), export_streamlit_project_to_json(project))
    )
    assert (
        app.session_state[_VOLTAGE_DROP_PARAMETERS_STATE_KEY]
        == project.parametros_queda_tensao
    )
    app = generate_results(app)
    captured: dict[str, str] = {}
    original = st.download_button

    def capture(label: str, **kwargs: Any) -> Any:
        if label in {"Exportar projeto JSON", "Baixar backup do projeto atual"}:
            captured[label] = kwargs["data"]
        return original(label, **kwargs)

    with patch("streamlit.download_button", side_effect=capture):
        app = app.switch_page(
            "src/eletrocopilot/presentation/streamlit/pages/reports.py"
        ).run()
    assert (
        import_streamlit_project_from_json(captured["Exportar projeto JSON"]) == project
    )
    app = app.switch_page(
        "src/eletrocopilot/presentation/streamlit/pages/overview.py"
    ).run()
    replacement = export_streamlit_project_to_json(build_residential_demo_input())
    with patch("streamlit.download_button", side_effect=capture):
        app = import_uploaded_json(
            upload_json(app, replacement, name="replacement.json")
        )
    assert (
        import_streamlit_project_from_json(captured["Baixar backup do projeto atual"])
        == project
    )
    app = click_button(app, "cancelar importacao")
    assert (
        app.session_state[_VOLTAGE_DROP_PARAMETERS_STATE_KEY]
        == project.parametros_queda_tensao
    )
    app = import_uploaded_json(upload_json(app, replacement, name="confirmed.json"))
    app = click_button(app, "confirmar substituicao")
    assert app.session_state[_VOLTAGE_DROP_PARAMETERS_STATE_KEY] == ()
    assert app.exception == []


def test_limit_and_settings_are_optional_and_the_maximum_collection_is_supported() -> (
    None
):
    data = _data()
    setting = data["parametros_queda_tensao"][0]
    data["parametros_queda_tensao"] = [
        dict(setting, identificacao_circuito=f"CIR-{n}") for n in range(503)
    ]
    imported = import_streamlit_project_from_json(json.dumps(data))
    assert len(imported.parametros_queda_tensao) == 503
    assert imported.parametros_queda_tensao[0].identificacao_circuito == "CIR-0"
    data.pop("parametros_queda_tensao")
    assert (
        import_streamlit_project_from_json(json.dumps(data)).parametros_queda_tensao
        == ()
    )


def test_serialization_never_executes_voltage_drop_math() -> None:
    project = _project()
    with (
        patch(
            "eletrocopilot.engineering.voltage_drop.residential.calcular_queda_tensao",
            side_effect=AssertionError("no electrical calculation in JSON"),
        ),
        patch(
            "eletrocopilot.engineering.voltage_drop.connections.avaliar_queda_tensao_circuitos",
            side_effect=AssertionError("no project calculation in JSON"),
        ),
    ):
        payload = export_streamlit_project_to_json(project)
        assert import_streamlit_project_from_json(payload) == project
    keys: set[str] = set()

    def visit(value: object) -> None:
        if isinstance(value, dict):
            keys.update(value)
            for nested in value.values():
                visit(nested)
        elif isinstance(value, list):
            for nested in value:
                visit(nested)

    visit(json.loads(payload))
    assert not keys & {
        "ledger",
        "resultado",
        "queda_v",
        "queda_percentual",
        "corrente",
        "identidade",
    }


def test_historical_schema_1_5_is_frozen() -> None:
    import hashlib

    source = ROOT / "schemas/eletrocopilot-project-1.5.schema.json"
    assert (
        hashlib.sha256(source.read_bytes()).hexdigest()
        == "0b992fbec10b03d1e416cb2e32469ff5f9d9d16600a2159e2af38876b1a3f06c"
    )


def test_export_rejects_oversized_utf8_before_offering_an_unreadable_file() -> None:
    project = _project()
    setting = project.parametros_queda_tensao[0]
    long = "á" * 120
    cable = replace(
        setting.parametros,
        identificacao_cabo=long,
        disposicao=long,
        fonte=long,
        revisao_fonte=long,
        justificativa_reatancia_zero=long,
    )
    setting = replace(
        setting,
        parametros=cable,
        justificativa_modelo=long,
        limite=DeclaredVoltageDropLimit(D("4"), long, long),
    )
    project = replace(
        project,
        parametros_queda_tensao=tuple(
            replace(setting, identificacao_circuito=f"CIR-{n}") for n in range(503)
        ),
    )
    assert len(project.parametros_queda_tensao) == 503
    with pytest.raises(StreamlitInputValidationError, match="1 MiB"):
        export_streamlit_project_to_json(project)
    assert project.parametros_queda_tensao[0].parametros.fonte == long


def test_json_and_session_do_not_import_or_call_voltage_drop_calculators() -> None:
    import ast

    forbidden = {"calcular_queda_tensao", "avaliar_queda_tensao_circuitos"}
    for name in [
        "app.py",
        "flow.py",
        "json_local.py",
        "json_voltage_drop.py",
        "voltage_drop_inputs.py",
    ]:
        source = ROOT / "src/eletrocopilot/presentation/streamlit" / name
        tree = ast.parse(source.read_text())
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                assert not {alias.name for alias in node.names} & forbidden, name
            elif isinstance(node, ast.Call):
                called = (
                    node.func.id
                    if isinstance(node.func, ast.Name)
                    else node.func.attr if isinstance(node.func, ast.Attribute) else ""
                )
                assert called not in forbidden, name
