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
        "8622c012e4fdd9c0663e3330f004a55d8c8f5e500421009ba3627335f98c0079"
    ),
    "REF-LOAD-SUM-001": (
        "a40bc7739378fb9a48851b9615d509e744733bbfe83cbc89e4674627a5217dcc"
    ),
    "REF-LIGHTING-001": (
        "d4776e0333eece96f2c7d1f04b18ec6304d830341af2020834652df8d9749a6d"
    ),
    "REF-TUG-QUANTITY-001": (
        "e18e2916ae0ef62ba50d816fc3343d9fa176baf0f59ecec70b45e9c8ccd717d5"
    ),
    "REF-TUG-POWER-001": (
        "a40a147a127546b31e1d387c27d2256e2578f51c3c2c84ef7dbc86bd3e4fcaa4"
    ),
    "REF-CURRENT-001": (
        "690f0b28a7ec2ca1d1be591908c94e9b3f8ced43d48ab022c556e900927eaa99"
    ),
    "REF-COMPOSITE-001": (
        "e54c8978aee52bd6147fb33a79a1c5196d3af000eb42fd9dcced96fdec1e5380"
    ),
    "REF-QUANTITY-MAX-001": (
        "85e2d49582b1231944343f8596e9c1df61f8653c641c32ac3df2faf7dc7e5bd2"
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
