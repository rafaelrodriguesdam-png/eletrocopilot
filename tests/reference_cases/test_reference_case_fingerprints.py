"""Fingerprint reuse of all independently reviewed Fase 23G cases."""

from __future__ import annotations

from collections.abc import Mapping
from copy import deepcopy
from typing import cast

import pytest

from eletrocopilot.engineering.provenance import (
    CURRENT_ENGINE_PROVENANCE,
    create_calculation_fingerprint,
)
from eletrocopilot.standards.nbr5410.ruleset_manifest import (
    RESIDENTIAL_RULESET_MANIFEST,
    build_residential_ruleset_payload,
)

from .fixture_contract import ReferenceCase, load_reference_cases

REFERENCE_CASES = load_reference_cases()
EXPECTED_FINGERPRINTS = {
    "REF-SPECIFIC-UNIT-001": (
        "35dd98c6292630e881baf0e333b2692ab966c9733f9ffd7a8a50410081107b48"
    ),
    "REF-LOAD-SUM-001": (
        "a25884f68b6449acaae1ff8f1aba814c0a7b314da7a572ef1d0526b0a9558753"
    ),
    "REF-LIGHTING-001": (
        "0bcf373049125695ca2c80c99de9a00fcf2819a66ab44e80bf1f9802dc6736d1"
    ),
    "REF-TUG-QUANTITY-001": (
        "aaf7cb1994d3417844490052fe360844123c3b6d16e75cceeaf2ae919d9573cd"
    ),
    "REF-TUG-POWER-001": (
        "f1f9df9457231f1a1a4900df9ca41f124d409d3dee7268a523878801995b924f"
    ),
    "REF-CURRENT-001": (
        "fe009597d3d37fa830576eb051593ad74d1ebe9cbb9b7547db0b57c33beceba6"
    ),
    "REF-COMPOSITE-001": (
        "5f843c5f47e671b254769b6e0eafc292d30cbe8c9b68d914fc857c34cac3aad1"
    ),
    "REF-QUANTITY-MAX-001": (
        "470883242f1c70f5c8590ffc95745b91513431cb3e9b05ba1a695778e014f9b3"
    ),
}

_SECTION_BY_EXPECTATION: dict[tuple[str, str], tuple[str, ...]] = {
    ("specific_load_unit_power", "specific"): ("specific_loads",),
    ("specific_load_aggregation", "specific"): ("specific_loads",),
    ("specific_load_quantity_boundary", "specific"): ("specific_loads",),
    ("lighting_minimum_power", "lighting"): ("lighting",),
    ("tug_minimum_quantity", "tug_quantity"): ("tug", "quantity"),
    ("tug_minimum_power", "tug_power"): ("tug", "power"),
    ("circuit_apparent_current", "current"): ("apparent_current",),
    ("composite_environment_circuit_current", "forecast"): ("load_forecast",),
    ("composite_environment_circuit_current", "division"): ("circuit_division",),
    ("composite_environment_circuit_current", "current_specific"): (
        "apparent_current",
    ),
}


@pytest.mark.parametrize(
    "reference_case",
    REFERENCE_CASES,
    ids=lambda case: case.case_id,
)
def test_reference_case_fingerprint_is_deterministic(
    reference_case: ReferenceCase,
) -> None:
    technical_inputs = _technical_inputs(reference_case)

    first = _fingerprint(reference_case, technical_inputs)
    second = _fingerprint(reference_case, deepcopy(technical_inputs))

    assert first == second
    assert first == EXPECTED_FINGERPRINTS[reference_case.case_id], (
        "Atualize o fingerprint esperado para "
        f"{reference_case.case_id}: {first}"
    )
    assert len(first) == 64
    assert first == first.lower()


def test_all_eight_reference_cases_participate() -> None:
    assert len(REFERENCE_CASES) == 8
    assert {case.case_id for case in REFERENCE_CASES} == {
        "REF-COMPOSITE-001",
        "REF-CURRENT-001",
        "REF-LIGHTING-001",
        "REF-LOAD-SUM-001",
        "REF-QUANTITY-MAX-001",
        "REF-SPECIFIC-UNIT-001",
        "REF-TUG-POWER-001",
        "REF-TUG-QUANTITY-001",
    }


def test_ruleset_formulas_and_references_cover_reference_case_ledgers() -> None:
    payload = build_residential_ruleset_payload()

    for reference_case in REFERENCE_CASES:
        for expectation in reference_case.ledger_expectations:
            path = _SECTION_BY_EXPECTATION[
                (reference_case.capability, expectation.ledger)
            ]
            section = _payload_section(payload, path)

            assert expectation.formula in _section_formulas(
                section
            ), reference_case.case_id
            assert (
                expectation.rule_code,
                expectation.rule_source,
            ) in _section_references(section), reference_case.case_id


def _fingerprint(
    reference_case: ReferenceCase,
    technical_inputs: dict[str, object],
) -> str:
    return create_calculation_fingerprint(
        project_schema_version="1.0",
        calculation_scope=f"reference_case:{reference_case.capability}",
        technical_inputs=technical_inputs,
        ruleset=RESIDENTIAL_RULESET_MANIFEST,
        engine=CURRENT_ENGINE_PROVENANCE,
        explicit_parameters={},
    ).fingerprint_digest


def _technical_inputs(reference_case: ReferenceCase) -> dict[str, object]:
    inputs = deepcopy(reference_case.inputs)
    if reference_case.capability == "lighting_minimum_power":
        return {"area_m2": inputs["area_m2"]}
    if reference_case.capability == "tug_minimum_quantity":
        return {
            key: inputs[key] for key in ("environment_type", "area_m2", "perimeter_m")
        }
    if reference_case.capability == "tug_minimum_power":
        return {key: inputs[key] for key in ("environment_type", "quantity")}
    if reference_case.capability == "specific_load_quantity_boundary":
        return {"loads": inputs["loads"]}
    if reference_case.capability == "composite_environment_circuit_current":
        inputs.pop("project_name")
    return inputs


def _payload_section(
    payload: Mapping[str, object],
    path: tuple[str, ...],
) -> Mapping[str, object]:
    current = payload
    for segment in path:
        value = current[segment]
        assert isinstance(value, Mapping)
        current = cast(Mapping[str, object], value)
    return current


def _section_formulas(section: Mapping[str, object]) -> set[str]:
    formulas: set[str] = set()
    formula = section.get("formula")
    if isinstance(formula, str):
        formulas.add(formula)

    declared = section.get("formulas")
    if isinstance(declared, Mapping):
        formulas.update(value for value in declared.values() if isinstance(value, str))
    elif isinstance(declared, tuple):
        formulas.update(value for value in declared if isinstance(value, str))
    return formulas


def _section_references(section: Mapping[str, object]) -> set[tuple[str, str]]:
    references: list[object] = []
    reference = section.get("reference")
    if reference is not None:
        references.append(reference)
    declared = section.get("references")
    if isinstance(declared, tuple):
        references.extend(declared)

    identifiers: set[tuple[str, str]] = set()
    for item in references:
        assert isinstance(item, Mapping)
        code = item.get("code")
        source = item.get("source")
        assert isinstance(code, str)
        assert isinstance(source, str)
        identifiers.add((code, source))
    return identifiers
