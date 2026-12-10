"""Input-only upstream persistence, compatibility and freshness regressions."""

from __future__ import annotations

import json
from dataclasses import replace
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import Any
from unittest.mock import patch

import pytest
from jsonschema import Draft202012Validator, FormatChecker

from eletrocopilot.domain.entities import LigacaoCircuito
from eletrocopilot.domain.enums import FaseAlimentacao as F
from eletrocopilot.engineering.circuits import (
    AssociacaoLigacaoCircuito,
    PlanoLigacoesCircuitos,
    criar_plano_ligacoes_circuitos,
)
from eletrocopilot.engineering.voltage_drop.upstream import (
    UpstreamVoltageDropDeclaration,
    UpstreamVoltageDropSource,
    UpstreamVoltageDropState,
    construir_contexto_queda_montante,
    consultar_queda_montante,
)
from eletrocopilot.presentation.streamlit.demo import build_residential_demo_input
from eletrocopilot.presentation.streamlit.flow import (
    StreamlitFlowResult,
    StreamlitInputValidationError,
    StreamlitProjectInput,
    StreamlitResultState,
    build_streamlit_input_signature,
    determine_streamlit_result_state,
    execute_streamlit_mvp_flow,
)
from eletrocopilot.presentation.streamlit.json_local import (
    export_streamlit_project_to_json,
    import_streamlit_project_bundle_from_json,
    import_streamlit_project_from_json,
)
from eletrocopilot.presentation.streamlit.project_limits import MAX_CIRCUIT_LENGTHS

D = Decimal
ROOT = Path(__file__).resolve().parents[3]
ID = "CIR-ILU-01"


def _fixture() -> tuple[
    StreamlitProjectInput,
    StreamlitFlowResult,
    PlanoLigacoesCircuitos,
    UpstreamVoltageDropDeclaration,
]:
    project = build_residential_demo_input()
    result = execute_streamlit_mvp_flow(project)
    division = result.divisao_circuitos
    supply = division.projeto.sistema_alimentacao
    assert supply is not None
    plan = criar_plano_ligacoes_circuitos(
        divisao=division,
        sistema=supply,
        associacoes=(
            AssociacaoLigacaoCircuito(ID, LigacaoCircuito((F.FASE_1,), True)),
        ),
    )
    entry = UpstreamVoltageDropDeclaration(
        construir_contexto_queda_montante(
            division, plano=plan, identificacao_circuito=ID
        ),
        D("0"),
        "Origem fictícia",
        "Quadro fictício",
        UpstreamVoltageDropSource.MEDICAO,
        "Fonte fictícia",
        "1",
        date(2026, 11, 29),
        "Apenas teste",
    )
    return project, result, plan, entry


def _data() -> dict[str, Any]:
    project, _, plan, entry = _fixture()
    data = json.loads(
        export_streamlit_project_to_json(
            replace(project, quedas_montante=(entry,)), plano_ligacoes_circuitos=plan
        )
    )
    assert isinstance(data, dict)
    return data


@pytest.mark.parametrize("value", ["0", "0.1234567890123456789012345678", "127", "200"])
def test_round_trip_exact_and_schema(value: str) -> None:
    project, result, plan, entry = _fixture()
    entry = replace(entry, queda_v=D(value))
    updated = replace(project, quedas_montante=(entry,))
    payload = export_streamlit_project_to_json(updated, plano_ligacoes_circuitos=plan)
    schema = json.loads(
        (ROOT / "schemas/eletrocopilot-project-1.7.schema.json").read_text()
    )
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(
        json.loads(payload)
    )
    with patch(
        "eletrocopilot.engineering.voltage_drop.connections.calcular_queda_tensao",
        side_effect=AssertionError("no calculation"),
    ):
        bundle = import_streamlit_project_bundle_from_json(payload)
    assert bundle.project == updated
    assert bundle.plano_ligacoes_circuitos == plan
    assert (
        export_streamlit_project_to_json(bundle.project, plano_ligacoes_circuitos=plan)
        == payload
    )
    state = consultar_queda_montante(
        ID, bundle.project.quedas_montante, result.divisao_circuitos, plano=plan
    )
    assert state is (
        UpstreamVoltageDropState.REVISAR
        if D(value) >= entry.contexto.tensao_referencia_v
        else UpstreamVoltageDropState.ATUAL
    )
    assert "quedas_montante" not in json.loads(
        export_streamlit_project_to_json(project)
    )


@pytest.mark.parametrize("version", ["1.0", "1.1", "1.2", "1.3", "1.4", "1.5", "1.6"])
def test_legacy_import_does_not_invent_or_accept_upstream(version: str) -> None:
    data = _data()
    entries = data.pop("quedas_montante")
    data["schema_version"] = version
    if version in {"1.0", "1.1"}:
        data.pop("plano_ligacoes_circuitos")
    if version == "1.0":
        data["project"].pop("sistema_alimentacao")
    if version in {"1.0", "1.1", "1.2", "1.3"}:
        for room in data["project"]["ambientes"]:
            room.pop("quantidade_pontos_tug_prevista", None)
            room.pop("justificativa_analogia", None)
    assert import_streamlit_project_from_json(json.dumps(data)).quedas_montante == ()
    data["quedas_montante"] = entries
    with pytest.raises(StreamlitInputValidationError):
        import_streamlit_project_from_json(json.dumps(data))


@pytest.mark.parametrize(
    "field,value",
    [
        ("queda_v", "-1"),
        ("queda_v", "NaN"),
        ("queda_v", "Infinity"),
        ("queda_v", "1e99"),
        ("queda_v", True),
        ("fonte", " "),
        ("fonte", "x" * 121),
        ("data_referencia", "2026-02-29"),
        ("data_referencia", "20261129"),
        ("data_referencia", 20261129),
        ("tipo_informacao", "inexistente"),
        ("resultado", {}),
        ("contexto_revisado", True),
        ("estado", "entrada_atual"),
    ],
)
def test_invalid_or_derived_values_rejected(field: str, value: object) -> None:
    data = _data()
    data["quedas_montante"][0][field] = value
    with pytest.raises(StreamlitInputValidationError):
        import_streamlit_project_from_json(json.dumps(data))


@pytest.mark.parametrize(
    "field,value",
    [
        ("assinatura_contexto", "bad"),
        ("versao_assinatura", "2.0"),
        ("tensao_referencia_v", "0"),
        ("tensao_referencia_v", "NaN"),
        ("ligacao", {"fases_utilizadas": ["fase_1"], "neutro_utilizado": 1}),
        (
            "ligacao",
            {
                "fases_utilizadas": ["fase_1", "fase_2", "fase_3"],
                "neutro_utilizado": False,
            },
        ),
    ],
)
def test_invalid_context_rejected(field: str, value: object) -> None:
    data = _data()
    data["quedas_montante"][0]["contexto"][field] = value
    with pytest.raises(StreamlitInputValidationError):
        import_streamlit_project_from_json(json.dumps(data))


def test_duplicate_and_collection_limit_are_rejected() -> None:
    project, _, _, entry = _fixture()
    data = _data()
    data["quedas_montante"] *= 2
    with pytest.raises(StreamlitInputValidationError):
        import_streamlit_project_from_json(json.dumps(data))
    entries = tuple(
        replace(
            entry, contexto=replace(entry.contexto, identificacao_circuito=f"CIR-{i}")
        )
        for i in range(MAX_CIRCUIT_LENGTHS + 1)
    )
    invalid = replace(project, quedas_montante=entries)
    assert not build_streamlit_input_signature(invalid).is_valid
    with pytest.raises(StreamlitInputValidationError):
        export_streamlit_project_to_json(invalid)


def test_stale_context_and_orphan_survive_import_without_reassociation() -> None:
    project, result, plan, entry = _fixture()
    stale = replace(
        entry, contexto=replace(entry.contexto, assinatura_contexto="a" * 64)
    )
    orphan = replace(
        entry, contexto=replace(entry.contexto, identificacao_circuito="CIR-ORFAO")
    )
    bundle = import_streamlit_project_bundle_from_json(
        export_streamlit_project_to_json(
            replace(project, quedas_montante=(stale, orphan)),
            plano_ligacoes_circuitos=plan,
        )
    )
    assert bundle.project.quedas_montante == (stale, orphan)
    for identifier, state in [
        (ID, UpstreamVoltageDropState.REVISAR),
        ("CIR-ORFAO", UpstreamVoltageDropState.CIRCUITO_AUSENTE),
    ]:
        assert (
            consultar_queda_montante(
                identifier,
                bundle.project.quedas_montante,
                result.divisao_circuitos,
                plano=plan,
            )
            is state
        )


def test_all_persisted_fields_change_freshness_without_changing_calculations() -> None:
    project, result, _plan, entry = _fixture()
    updated = replace(project, quedas_montante=(entry,))
    base = build_streamlit_input_signature(updated)
    variants = [
        replace(entry, queda_v=D("1")),
        replace(entry, origem_percurso="Outro"),
        replace(entry, destino_percurso="Outro"),
        replace(entry, tipo_informacao=UpstreamVoltageDropSource.CALCULO_EXTERNO),
        replace(entry, fonte="Outra"),
        replace(entry, revisao_fonte="2"),
        replace(entry, data_referencia=date(2026, 12, 1)),
        replace(entry, justificativa_uso="Outra"),
        replace(
            entry,
            contexto=replace(entry.contexto, identificacao_circuito="CIR-OUTRO"),
        ),
        replace(entry, contexto=replace(entry.contexto, assinatura_contexto="a" * 64)),
        replace(
            entry,
            contexto=replace(
                entry.contexto, ligacao=LigacaoCircuito((F.FASE_2,), True)
            ),
        ),
        replace(entry, contexto=replace(entry.contexto, tensao_referencia_v=D("220"))),
    ]
    for variant in variants:
        signature = build_streamlit_input_signature(
            replace(project, quedas_montante=(variant,))
        )
        assert (
            determine_streamlit_result_state(
                result=result, current_signature=signature, generated_signature=base
            )
            is StreamlitResultState.DESATUALIZADOS
        )
    assert build_streamlit_input_signature(project) != base
    regenerated = execute_streamlit_mvp_flow(updated)

    def currents(
        flow: StreamlitFlowResult,
    ) -> list[tuple[str, Decimal, Decimal, Decimal]]:
        return [
            (c.identificacao, c.potencia_total.valor, c.tensao.valor, c.corrente.valor)
            for c in flow.correntes_circuitos.circuitos
        ]

    assert currents(regenerated) == currents(result)
    assert regenerated.memorial_markdown == result.memorial_markdown
    assert regenerated.lista_materiais_markdown == result.lista_materiais_markdown
