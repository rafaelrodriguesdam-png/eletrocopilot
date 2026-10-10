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
        "d44c2b4af0057b99e33a66c8e1c2b7de2b69afa5017a6de7db6a450e41a0eadd"
    ),
    "REF-LOAD-SUM-001": (
        "b5ec2b0f39c80b5543613843ec695f693b3fd876f6c5c6b0c9ad1706af5eb6b4"
    ),
    "REF-LIGHTING-001": (
        "5b9ffa51df241eb779944972428fd58bbebccbed31820e3081d6ace4cc5d7258"
    ),
    "REF-TUG-QUANTITY-001": (
        "defa82029bcbfc0c35bbf4e30dcc9acf1ad43ea731205f26822f5872e8fcabf9"
    ),
    "REF-TUG-POWER-001": (
        "fbf3d29958f855e6b43383c06dba5dc7b38a8b2d4062753c2871a3bd09edba0c"
    ),
    "REF-CURRENT-001": (
        "1cf9d70713919858bade261249fa4a6b87a8c03e2b5f9109fc599a7d0d9629a0"
    ),
    "REF-COMPOSITE-001": (
        "c23a713fe809c867d3f4648c02133e4c9d5e7db194b4cad609cf088c0ec3a587"
    ),
    "REF-QUANTITY-MAX-001": (
        "ae93c0053f2f3515a576824401b7de1d67b398b247655b5450d12031735d4ec9"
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
    assert first == EXPECTED_FINGERPRINTS[reference_case.case_id]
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

            assert any(
                expectation.formula in formula
                for formula in _section_formulas(section)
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
