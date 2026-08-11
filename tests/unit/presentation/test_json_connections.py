"Tests for persisted structural circuit connection plans."

from __future__ import annotations

from typing import cast

import pytest

from eletrocopilot.domain.entities import LigacaoCircuito
from eletrocopilot.domain.enums import FaseAlimentacao
from eletrocopilot.engineering.circuits import (
    AssociacaoLigacaoCircuito,
    PlanoLigacoesCircuitos,
)
from eletrocopilot.presentation.streamlit.json_connections import (
    CircuitConnectionPlanJsonError,
    build_circuit_connection_plan_json_data,
    parse_circuit_connection_plan_json_data,
)


def _plan() -> PlanoLigacoesCircuitos:
    return PlanoLigacoesCircuitos(
        assinatura_divisao="a" * 64,
        assinatura_alimentacao="b" * 64,
        associacoes=(
            AssociacaoLigacaoCircuito(
                identificacao_circuito="CIR-TUG-02",
                ligacao=LigacaoCircuito(
                    fases_utilizadas=(FaseAlimentacao.FASE_2,),
                    neutro_utilizado=True,
                ),
            ),
            AssociacaoLigacaoCircuito(
                identificacao_circuito="CIR-ILU-01",
                ligacao=LigacaoCircuito(
                    fases_utilizadas=(FaseAlimentacao.FASE_1,),
                    neutro_utilizado=True,
                ),
            ),
        ),
    )


def _payload() -> dict[str, object]:
    return build_circuit_connection_plan_json_data(_plan())


def _first_connection(
    payload: dict[str, object],
) -> dict[str, object]:
    associations = cast(
        list[dict[str, object]],
        payload["associacoes"],
    )
    return cast(
        dict[str, object],
        associations[0]["ligacao"],
    )


def test_connection_plan_json_round_trip_is_deterministic() -> None:
    plan = _plan()

    payload = build_circuit_connection_plan_json_data(plan)
    rebuilt = parse_circuit_connection_plan_json_data(payload)

    assert rebuilt == plan
    assert build_circuit_connection_plan_json_data(rebuilt) == payload

    associations = cast(
        list[dict[str, object]],
        payload["associacoes"],
    )
    assert [association["identificacao_circuito"] for association in associations] == [
        "CIR-ILU-01",
        "CIR-TUG-02",
    ]


def test_connection_plan_json_contains_only_structural_fields() -> None:
    payload = _payload()

    assert set(payload) == {
        "assinatura_divisao",
        "assinatura_alimentacao",
        "associacoes",
    }

    serialized = repr(payload).lower()

    for forbidden in (
        "corrente",
        "potencia",
        "tensao",
        "balanceamento",
        "disjuntor",
        "condutor",
    ):
        assert forbidden not in serialized


def test_connection_plan_json_rejects_extra_fields() -> None:
    payload = _payload()
    payload["nao_permitido"] = True

    with pytest.raises(CircuitConnectionPlanJsonError):
        parse_circuit_connection_plan_json_data(payload)


def test_connection_plan_json_rejects_invalid_digest() -> None:
    payload = _payload()
    payload["assinatura_divisao"] = "nao-e-sha256"

    with pytest.raises(CircuitConnectionPlanJsonError):
        parse_circuit_connection_plan_json_data(payload)


def test_connection_plan_json_rejects_uppercase_digest() -> None:
    payload = _payload()
    payload["assinatura_divisao"] = "A" * 64

    with pytest.raises(CircuitConnectionPlanJsonError):
        parse_circuit_connection_plan_json_data(payload)


def test_connection_plan_json_rejects_identifier_with_whitespace() -> None:
    payload = _payload()
    associations = cast(
        list[dict[str, object]],
        payload["associacoes"],
    )
    associations[0]["identificacao_circuito"] = " CIR-ILU-01 "

    with pytest.raises(CircuitConnectionPlanJsonError):
        parse_circuit_connection_plan_json_data(payload)


def test_connection_plan_json_rejects_duplicate_phases() -> None:
    payload = _payload()
    connection = _first_connection(payload)
    connection["fases_utilizadas"] = ["fase_1", "fase_1"]

    with pytest.raises(CircuitConnectionPlanJsonError):
        parse_circuit_connection_plan_json_data(payload)


def test_connection_plan_json_rejects_invalid_phase_identifier() -> None:
    payload = _payload()
    connection = _first_connection(payload)
    connection["fases_utilizadas"] = ["fase_99"]

    with pytest.raises(CircuitConnectionPlanJsonError):
        parse_circuit_connection_plan_json_data(payload)


def test_connection_plan_json_rejects_single_phase_without_neutral() -> None:
    payload = _payload()
    connection = _first_connection(payload)
    connection["neutro_utilizado"] = False

    with pytest.raises(CircuitConnectionPlanJsonError):
        parse_circuit_connection_plan_json_data(payload)


def test_connection_plan_json_rejects_duplicate_circuit_associations() -> None:
    payload = _payload()
    associations = cast(
        list[dict[str, object]],
        payload["associacoes"],
    )
    associations.append(dict(associations[0]))

    with pytest.raises(CircuitConnectionPlanJsonError):
        parse_circuit_connection_plan_json_data(payload)
