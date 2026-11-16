"Runtime tests for current and historical local project JSON contracts."

from __future__ import annotations

import json
from typing import cast

import pytest

from eletrocopilot.domain.entities import LigacaoCircuito
from eletrocopilot.domain.enums import FaseAlimentacao
from eletrocopilot.engineering.circuits import (
    AssociacaoLigacaoCircuito,
    PlanoLigacoesCircuitos,
)
from eletrocopilot.presentation.streamlit.demo import (
    build_residential_demo_input,
)
from eletrocopilot.presentation.streamlit.flow import (
    StreamlitInputValidationError,
)
from eletrocopilot.presentation.streamlit.json_local import (
    STREAMLIT_PROJECT_JSON_SCHEMA_VERSION,
    build_streamlit_project_json_data,
    export_streamlit_project_to_json,
    import_streamlit_project_bundle_from_json,
    import_streamlit_project_from_json,
)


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


def test_current_runtime_contract_is_1_3() -> None:
    assert STREAMLIT_PROJECT_JSON_SCHEMA_VERSION == "1.5"


def test_export_1_3_without_plan_omits_optional_root_field() -> None:
    data = build_streamlit_project_json_data(build_residential_demo_input())

    assert data["schema_version"] == "1.5"
    assert "plano_ligacoes_circuitos" not in data


def test_json_1_3_rejects_explicit_null_connection_plan() -> None:
    data = build_streamlit_project_json_data(build_residential_demo_input())
    data["plano_ligacoes_circuitos"] = None

    with pytest.raises(StreamlitInputValidationError):
        import_streamlit_project_bundle_from_json(json.dumps(data))


def test_export_1_3_with_plan_uses_structural_root_contract() -> None:
    data = build_streamlit_project_json_data(
        build_residential_demo_input(),
        plano_ligacoes_circuitos=_plan(),
    )

    stored = cast(
        dict[str, object],
        data["plano_ligacoes_circuitos"],
    )

    assert stored["assinatura_divisao"] == "a" * 64
    assert stored["assinatura_alimentacao"] == "b" * 64

    serialized = repr(stored).lower()
    assert "corrente" not in serialized
    assert "balanceamento" not in serialized
    assert "disjuntor" not in serialized


def test_round_trip_1_3_preserves_project_and_plan() -> None:
    project = build_residential_demo_input()
    plan = _plan()

    payload = export_streamlit_project_to_json(
        project,
        plano_ligacoes_circuitos=plan,
    )

    imported = import_streamlit_project_bundle_from_json(payload)

    assert imported.project == project
    assert imported.plano_ligacoes_circuitos == plan


@pytest.mark.parametrize(
    "environment_type",
    ["cozinha_area_servico", "analogo_cozinha_servico"],
)
def test_json_1_3_round_trip_preserves_new_environment_types(
    environment_type: str,
) -> None:
    data = build_streamlit_project_json_data(build_residential_demo_input())
    project = cast(dict[str, object], data["project"])
    environments = cast(list[dict[str, object]], project["ambientes"])
    environments[0]["tipo"] = environment_type

    imported = import_streamlit_project_bundle_from_json(json.dumps(data))

    assert imported.project.ambientes[0].tipo.value == environment_type


def test_json_1_2_rejects_environment_types_introduced_in_1_3() -> None:
    data = build_streamlit_project_json_data(build_residential_demo_input())
    data["schema_version"] = "1.2"
    project = cast(dict[str, object], data["project"])
    environments = cast(list[dict[str, object]], project["ambientes"])
    environments[0]["tipo"] = "cozinha_area_servico"

    with pytest.raises(StreamlitInputValidationError):
        import_streamlit_project_bundle_from_json(json.dumps(data))


def test_legacy_project_only_import_api_ignores_plan_in_return_type() -> None:
    project = build_residential_demo_input()

    payload = export_streamlit_project_to_json(
        project,
        plano_ligacoes_circuitos=_plan(),
    )

    imported = import_streamlit_project_from_json(payload)

    assert imported == project


def test_legacy_1_1_migrates_without_inventing_plan() -> None:
    data = build_streamlit_project_json_data(build_residential_demo_input())
    data["schema_version"] = "1.1"
    for room in cast(
        list[dict[str, object]], cast(dict[str, object], data["project"])["ambientes"]
    ):
        room.pop("quantidade_pontos_tug_prevista")
        room.pop("justificativa_analogia")

    imported = import_streamlit_project_bundle_from_json(json.dumps(data))

    assert imported.plano_ligacoes_circuitos is None


def test_declared_1_1_rejects_future_connection_plan_field() -> None:
    data = build_streamlit_project_json_data(
        build_residential_demo_input(),
        plano_ligacoes_circuitos=_plan(),
    )
    data["schema_version"] = "1.1"

    with pytest.raises(StreamlitInputValidationError):
        import_streamlit_project_bundle_from_json(json.dumps(data))


def test_json_1_3_rejects_unknown_root_field() -> None:
    data = build_streamlit_project_json_data(build_residential_demo_input())
    data["campo_desconhecido"] = True

    with pytest.raises(StreamlitInputValidationError):
        import_streamlit_project_bundle_from_json(json.dumps(data))


def test_json_1_3_rejects_structurally_invalid_plan() -> None:
    data = build_streamlit_project_json_data(
        build_residential_demo_input(),
        plano_ligacoes_circuitos=_plan(),
    )

    plan = cast(
        dict[str, object],
        data["plano_ligacoes_circuitos"],
    )
    associations = cast(
        list[dict[str, object]],
        plan["associacoes"],
    )
    connection = cast(
        dict[str, object],
        associations[0]["ligacao"],
    )
    connection["neutro_utilizado"] = False

    with pytest.raises(StreamlitInputValidationError):
        import_streamlit_project_bundle_from_json(json.dumps(data))
