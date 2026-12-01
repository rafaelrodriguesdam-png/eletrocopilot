"""Physical outlet points preserve historical contracts and invalidate identities."""

import json
from copy import deepcopy
from dataclasses import replace
from pathlib import Path
from typing import Any, cast

import pytest
from jsonschema import Draft202012Validator

from eletrocopilot.application.use_cases import CriarProjetoResidencial
from eletrocopilot.domain.enums import TipoAmbiente
from eletrocopilot.engineering.circuits import (
    criar_assinatura_divisao_circuitos,
    dividir_circuitos_residenciais,
)
from eletrocopilot.engineering.provenance.residential import (
    create_residential_project_fingerprint,
)
from eletrocopilot.presentation.streamlit.demo import build_residential_demo_input
from eletrocopilot.presentation.streamlit.flow import (
    StreamlitInputValidationError,
    build_project_dto,
    build_streamlit_input_signature,
)
from eletrocopilot.presentation.streamlit.json_compatibility import (
    migrate_project_json_document,
)
from eletrocopilot.presentation.streamlit.json_local import (
    build_streamlit_project_json_data,
    export_streamlit_project_to_json,
    import_streamlit_project_from_json,
)


def _data() -> dict[str, Any]:
    return cast(
        dict[str, Any],
        json.loads(export_streamlit_project_to_json(build_residential_demo_input())),
    )


def test_current_roundtrip_preserves_declared_points_and_justification() -> None:
    project = build_residential_demo_input()
    room = replace(
        project.ambientes[0],
        quantidade_pontos_tug_prevista=8,
        justificativa_analogia="Uso de preparo",
        tipo=TipoAmbiente.ANALOGO_COZINHA_SERVICO,
    )
    project = replace(project, ambientes=(room, *project.ambientes[1:]))
    data = build_streamlit_project_json_data(project)
    assert data["schema_version"] == "1.6"
    assert import_streamlit_project_from_json(json.dumps(data)) == project
    schema_path = (
        Path(__file__).resolve().parents[3]
        / "schemas/eletrocopilot-project-1.6.schema.json"
    )
    schema = json.loads(schema_path.read_text())
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema).validate(data)


@pytest.mark.parametrize("version", ["1.0", "1.1", "1.2", "1.3"])
def test_historical_migration_adds_nulls_without_mutating_original(
    version: str,
) -> None:
    data = _data()
    data["schema_version"] = version
    for room in data["project"]["ambientes"]:
        room.pop("quantidade_pontos_tug_prevista")
        room.pop("justificativa_analogia")
    if version == "1.0":
        data["project"].pop("sistema_alimentacao", None)
    original = deepcopy(data)
    migrated = migrate_project_json_document(data)
    assert data == original
    assert migrated["schema_version"] == "1.6"
    for room in cast(dict[str, Any], migrated["project"])["ambientes"]:
        assert room["quantidade_pontos_tug_prevista"] is None
        assert room["justificativa_analogia"] is None
    imported = import_streamlit_project_from_json(json.dumps(data))
    assert imported.ambientes[0].quantidade_pontos_tug_prevista is None


@pytest.mark.parametrize("version", ["1.0", "1.1", "1.2", "1.3"])
def test_old_contract_rejects_fields_introduced_in_1_4(version: str) -> None:
    data = _data()
    data["schema_version"] = version
    with pytest.raises(StreamlitInputValidationError):
        import_streamlit_project_from_json(json.dumps(data))


@pytest.mark.parametrize("value", [True, 0, -1, 1.5, "4", 1000001])
def test_invalid_point_counts_are_rejected_at_json_boundary(value: object) -> None:
    data = _data()
    data["project"]["ambientes"][0]["quantidade_pontos_tug_prevista"] = value
    with pytest.raises(StreamlitInputValidationError):
        import_streamlit_project_from_json(json.dumps(data))


def test_import_preserves_legacy_tug_and_blocks_only_when_total_is_declared() -> None:
    from eletrocopilot.engineering.exceptions import OutletPointReviewRequiredError

    data = _data()
    load = {"nome": "TUG legada", "tipo": "tug", "potencia_va": "200", "quantidade": 2}
    room = data["project"]["ambientes"][0]
    room["cargas"].append(load)
    room["quantidade_pontos_tug_prevista"] = 8
    imported = import_streamlit_project_from_json(json.dumps(data))
    assert imported.ambientes[0].cargas[-1].quantidade == 2
    domain = CriarProjetoResidencial().executar(build_project_dto(imported))
    with pytest.raises(OutletPointReviewRequiredError, match="reconcilie"):
        dividir_circuitos_residenciais(domain)
    again = import_streamlit_project_from_json(
        export_streamlit_project_to_json(imported)
    )
    assert again == imported


def test_reports_and_csv_show_resolved_origin_and_escape_analogy_text() -> None:
    import csv
    import io

    from eletrocopilot.presentation.streamlit.csv_export import export_load_forecast_csv
    from eletrocopilot.presentation.streamlit.flow import execute_streamlit_mvp_flow

    project = build_residential_demo_input()
    evidence = '=HYPERLINK("https://example.invalid") | <script>x</script>'
    room = replace(
        project.ambientes[0],
        quantidade_pontos_tug_prevista=8,
        tipo=TipoAmbiente.ANALOGO_COZINHA_SERVICO,
        justificativa_analogia=evidence,
    )
    project = replace(project, ambientes=(room, *project.ambientes[1:]))
    result = execute_streamlit_mvp_flow(project)
    for markdown in (result.memorial_markdown, result.relatorio_consolidado_markdown):
        assert "Origem dos pontos de tomada" in markdown
        assert "Declarada" in markdown
        assert "critério alternativo" in markdown
        assert "<script>" not in markdown
    rows = list(
        csv.reader(
            io.StringIO(export_load_forecast_csv(result).decode("utf-8-sig")),
            delimiter=";",
        )
    )
    assert rows[1][-2] == "Declarada"
    assert rows[1][-1].startswith("'=HYPERLINK")


@pytest.mark.parametrize(
    "changes",
    [
        {"quantidade_pontos_tug_prevista": 9},
        {"justificativa_analogia": "Nova justificativa"},
    ],
)
def test_each_input_invalidates_session_fingerprint_and_division_identity(
    changes: dict[str, Any],
) -> None:
    before = build_residential_demo_input()
    after = replace(
        before,
        ambientes=(replace(before.ambientes[0], **changes), *before.ambientes[1:]),
    )
    assert build_streamlit_input_signature(before) != build_streamlit_input_signature(
        after
    )
    old_project = CriarProjetoResidencial().executar(build_project_dto(before))
    new_project = CriarProjetoResidencial().executar(build_project_dto(after))
    assert create_residential_project_fingerprint(
        old_project, project_schema_version="1.4"
    ) != create_residential_project_fingerprint(
        new_project, project_schema_version="1.4"
    )
    assert criar_assinatura_divisao_circuitos(
        dividir_circuitos_residenciais(old_project)
    ) != criar_assinatura_divisao_circuitos(dividir_circuitos_residenciais(new_project))


def test_historical_schema_1_3_remains_frozen() -> None:
    import hashlib

    schema = (
        Path(__file__).resolve().parents[3]
        / "schemas/eletrocopilot-project-1.3.schema.json"
    )
    assert (
        hashlib.sha256(schema.read_bytes()).hexdigest()
        == "1043f182b20759c7475cfc6ea4b64290c51a637a21bf4fcf1a8d439bf91a8d83"
    )


def test_load_edit_preserves_declared_point_inputs() -> None:
    from decimal import Decimal

    from eletrocopilot.domain.enums import TipoCarga
    from eletrocopilot.presentation.streamlit.flow import (
        StreamlitLoadInput,
        add_streamlit_load,
    )

    project = build_residential_demo_input()
    room = replace(
        project.ambientes[0],
        quantidade_pontos_tug_prevista=8,
        justificativa_analogia="Uso declarado",
    )
    updated = add_streamlit_load(
        (room,),
        0,
        StreamlitLoadInput(
            nome="Equipamento ficticio", tipo=TipoCarga.TUE, potencia_va=Decimal("1000")
        ),
    )
    assert updated[0].quantidade_pontos_tug_prevista == 8
    assert updated[0].justificativa_analogia == "Uso declarado"
    assert room.cargas != updated[0].cargas
