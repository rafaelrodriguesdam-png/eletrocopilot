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
    "REF-COMPOSITE-001": (
        "ab6720ae9a72cfba5ad4035cedfaf28ce32a83a0f556880a16c18a0971fd7c6d"
    ),
    "REF-CURRENT-001": (
        "e0e598688205a622a12bcf540e5cf2f483bf75f12cd28395e64b5f15745ec13b"
    ),
    "REF-LIGHTING-001": (
        "a64e12287b380f42ad10212a89d54865e95089eacc9d704f1178eb24030d7536"
    ),
    "REF-LOAD-SUM-001": (
        "f36fd2e1ac0df8d37de9c2d2ddd3aa2095e2ca24734ef5db547c2ce3fec281df"
    ),
    "REF-QUANTITY-MAX-001": (
        "145f599d1f7bb47d915b14f6e99566253cfd1079963380d5f6dda5b0029deab4"
    ),
    "REF-SPECIFIC-UNIT-001": (
        "dddeceb2a9d9040f078746983d640447dd377c3dbee3d6e39fde46a2dc7310a0"
    ),
    "REF-TUG-POWER-001": (
        "6daee7c00b2accfa7618342bd0cfc8d164328df5c557425515a12524427689eb"
    ),
    "REF-TUG-QUANTITY-001": (
        "3e9b211e9027175e3eb11679064f7aaab12cb83bcdd90309982874cd3fccc161"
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
