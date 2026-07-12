"""Tests for local JSON import/export used by the Streamlit MVP."""

from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path
from typing import Any, cast

import pytest
from streamlit.testing.v1 import AppTest

from eletrocopilot.domain.enums import TipoAmbiente, TipoCarga
from eletrocopilot.presentation.streamlit import (
    STREAMLIT_PROJECT_JSON_SCHEMA_VERSION,
    JsonProjectFileModel,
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

PROJECT_ROOT = Path(__file__).resolve().parents[3]
STREAMLIT_APP_SOURCE = (
    PROJECT_ROOT / "src" / "eletrocopilot" / "presentation" / "streamlit" / "app.py"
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
        "resultado",
        "corrente_circuitos",
        "previsao_carga",
        "pdf",
        "norma",
        "senha",
        "token",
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


def test_import_streamlit_project_from_json_accepts_utf8_bytes() -> None:
    payload = export_streamlit_project_to_json(_sample_project()).encode("utf-8")

    imported = import_streamlit_project_from_json(payload)

    assert imported.nome == "Casa JSON"


def test_import_streamlit_project_from_json_rejects_malformed_json() -> None:
    with pytest.raises(StreamlitInputValidationError) as exc_info:
        import_streamlit_project_from_json("{")

    assert exc_info.value.issues[0].campo == "json.arquivo"


def test_import_streamlit_project_from_json_rejects_missing_schema_version() -> None:
    payload = _payload_without(("schema_version",))

    with pytest.raises(StreamlitInputValidationError) as exc_info:
        import_streamlit_project_from_json(payload)

    assert exc_info.value.issues[0].campo == "json.schema_version"
    assert "Campo obrigatorio" in exc_info.value.issues[0].mensagem


def test_import_streamlit_project_from_json_rejects_unknown_schema_version() -> None:
    payload = _mutated_payload(("schema_version",), "2.0")

    with pytest.raises(StreamlitInputValidationError) as exc_info:
        import_streamlit_project_from_json(payload)

    assert exc_info.value.issues[0].campo == "json.schema_version"
    assert "Versao" in exc_info.value.issues[0].mensagem


def test_import_streamlit_project_from_json_rejects_unknown_root_field() -> None:
    data = _exported_data()
    data["resultado_calculado"] = {"nao": "permitido"}

    with pytest.raises(StreamlitInputValidationError) as exc_info:
        import_streamlit_project_from_json(json.dumps(data))

    assert exc_info.value.issues[0].campo == "json"
    assert "Campo desconhecido" in exc_info.value.issues[0].mensagem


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


def test_import_streamlit_project_from_json_rejects_wrong_environment_list_type() -> (
    None
):
    payload = _mutated_payload(("project", "ambientes"), "sala")

    with pytest.raises(StreamlitInputValidationError) as exc_info:
        import_streamlit_project_from_json(payload)

    assert exc_info.value.issues[0].campo == "projeto.ambientes"
    assert "lista" in exc_info.value.issues[0].mensagem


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


def test_import_streamlit_project_from_json_rejects_unknown_environment_type() -> None:
    payload = _mutated_payload(("project", "ambientes", 0, "tipo"), "castelo")

    with pytest.raises(StreamlitInputValidationError) as exc_info:
        import_streamlit_project_from_json(payload)

    assert exc_info.value.issues[0].campo == "ambientes[0].tipo"


def test_import_streamlit_project_from_json_rejects_invalid_load_voltage() -> None:
    payload = _mutated_payload(
        ("project", "ambientes", 1, "cargas", 0, "tensao_v"),
        "-220",
    )

    with pytest.raises(StreamlitInputValidationError) as exc_info:
        import_streamlit_project_from_json(payload)

    assert exc_info.value.issues[0].campo == "ambientes[1].cargas[0].tensao_v"


def test_import_json_rejects_unknown_conductor_criteria() -> None:
    payload = _mutated_payload(
        ("project", "criterios_condutor", "material"),
        "material_secreto",
    )

    with pytest.raises(StreamlitInputValidationError) as exc_info:
        import_streamlit_project_from_json(payload)

    assert exc_info.value.issues[0].campo == "condutor.material"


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

    import_call = source.index("imported_project = import_streamlit_project_from_json")
    error_handler = source.index("except StreamlitInputValidationError", import_call)
    state_load = source.index("_load_project_input(imported_project)", import_call)

    assert import_call < error_handler < state_load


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
    app.button[1].click().run(timeout=10)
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
    app.button[1].click().run(timeout=10)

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
