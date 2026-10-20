"""Runtime contract tests for local project JSON version 1.1."""

from __future__ import annotations

import json
from dataclasses import replace
from decimal import Decimal
from pathlib import Path
from typing import cast

import pytest
from streamlit.testing.v1 import AppTest

from eletrocopilot.domain.enums import FaseAlimentacao, OrigemDadosAlimentacao
from eletrocopilot.presentation.streamlit.demo import build_residential_demo_input
from eletrocopilot.presentation.streamlit.flow import (
    StreamlitInputValidationError,
    StreamlitProjectInput,
    StreamlitSupplySystemInput,
)
from eletrocopilot.presentation.streamlit.json_local import (
    STREAMLIT_PROJECT_JSON_SCHEMA_VERSION,
    build_streamlit_project_json_data,
    export_streamlit_project_to_json,
    import_streamlit_project_from_json,
)

PROJECT_ROOT = Path(__file__).resolve().parents[3]
SUPPLY_STATE_KEY = "eletrocopilot_streamlit_supply_system"


def _supply(*, reverse: bool = False) -> StreamlitSupplySystemInput:
    phases: tuple[FaseAlimentacao, ...] = (
        FaseAlimentacao.FASE_1,
        FaseAlimentacao.FASE_2,
    )
    if reverse:
        phases = tuple(reversed(phases))
    return StreamlitSupplySystemInput(
        fases_disponiveis=phases,
        neutro_disponivel=True,
        tensao_fase_neutro_v=Decimal("127"),
        tensao_fase_fase_v=Decimal("220"),
        origem_dados=OrigemDadosAlimentacao.DECLARADA_USUARIO,
    )


def _project(*, with_supply: bool = True) -> StreamlitProjectInput:
    return replace(
        build_residential_demo_input(),
        sistema_alimentacao=_supply(reverse=True) if with_supply else None,
    )


def _click_button(app: AppTest, label: str) -> AppTest:
    matches = [button for button in app.button if button.label == label]
    assert matches, f"Botao nao encontrado: {label}"
    return matches[-1].click().run(timeout=20)


def test_export_1_1_includes_canonical_supply_system() -> None:
    data = build_streamlit_project_json_data(_project())
    assert STREAMLIT_PROJECT_JSON_SCHEMA_VERSION == "1.4"
    assert data["schema_version"] == "1.4"
    project = cast(dict[str, object], data["project"])
    supply = cast(dict[str, object], project["sistema_alimentacao"])
    assert supply["fases_disponiveis"] == ["fase_1", "fase_2"]
    assert supply["neutro_disponivel"] is True
    assert supply["tensao_fase_neutro_v"] == "127"
    assert supply["tensao_fase_fase_v"] == "220"
    assert supply["origem_dados"] == "declarada_usuario"


def test_export_1_1_omits_undeclared_supply_system() -> None:
    data = build_streamlit_project_json_data(_project(with_supply=False))
    project = cast(dict[str, object], data["project"])
    assert "sistema_alimentacao" not in project


def test_round_trip_1_1_preserves_supply_system() -> None:
    imported = import_streamlit_project_from_json(
        export_streamlit_project_to_json(_project())
    )
    assert imported.sistema_alimentacao is not None
    assert imported.sistema_alimentacao.fases_disponiveis == (
        FaseAlimentacao.FASE_1,
        FaseAlimentacao.FASE_2,
    )
    assert imported.sistema_alimentacao.neutro_disponivel is True
    assert imported.sistema_alimentacao.tensao_fase_neutro_v == Decimal("127")
    assert imported.sistema_alimentacao.tensao_fase_fase_v == Decimal("220")
    assert imported.sistema_alimentacao.origem_dados == (
        OrigemDadosAlimentacao.DECLARADA_USUARIO
    )


def test_legacy_1_0_migrates_without_inventing_supply_system() -> None:
    data = build_streamlit_project_json_data(_project(with_supply=False))
    data["schema_version"] = "1.0"
    for room in cast(
        list[dict[str, object]], cast(dict[str, object], data["project"])["ambientes"]
    ):
        room.pop("quantidade_pontos_tug_prevista")
        room.pop("justificativa_analogia")
    imported = import_streamlit_project_from_json(json.dumps(data))
    assert imported.sistema_alimentacao is None


def test_json_1_1_rejects_extra_supply_field() -> None:
    data = build_streamlit_project_json_data(_project())
    project = cast(dict[str, object], data["project"])
    supply = cast(dict[str, object], project["sistema_alimentacao"])
    supply["resultado_calculado"] = "nao permitido"
    with pytest.raises(StreamlitInputValidationError):
        import_streamlit_project_from_json(json.dumps(data))


def test_json_1_1_rejects_incoherent_supply_system() -> None:
    data = build_streamlit_project_json_data(_project())
    project = cast(dict[str, object], data["project"])
    supply = cast(dict[str, object], project["sistema_alimentacao"])
    supply["tensao_fase_fase_v"] = None
    with pytest.raises(StreamlitInputValidationError):
        import_streamlit_project_from_json(json.dumps(data))


def test_streamlit_import_preserves_supply_in_visible_session_state() -> None:
    payload = export_streamlit_project_to_json(_project()).encode("utf-8")
    app = AppTest.from_file(str(PROJECT_ROOT / "streamlit_app.py"))
    app.run(timeout=20)
    app.file_uploader[0].upload(
        "eletrocopilot-projeto-1.1.json",
        payload,
        "application/json",
    ).run(timeout=20)
    app = _click_button(app, "Carregar JSON importado")
    stored = cast(
        StreamlitSupplySystemInput | None,
        app.session_state[SUPPLY_STATE_KEY],
    )
    assert stored is not None
    assert stored.fases_disponiveis == (
        FaseAlimentacao.FASE_1,
        FaseAlimentacao.FASE_2,
    )
    assert stored.tensao_fase_fase_v == Decimal("220")
    assert any(
        metric.label == "Fases disponíveis" and str(metric.value) == "F1 · F2"
        for metric in app.metric
    )
    assert app.exception == []
