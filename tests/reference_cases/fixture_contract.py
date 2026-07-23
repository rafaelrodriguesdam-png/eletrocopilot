"""Small validation contract for versioned reference-case fixtures."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import cast

REFERENCE_CASES_PATH = Path(__file__).parent / "fixtures" / "reference_cases.json"

_CASE_REQUIRED_FIELDS = frozenset(
    {
        "case_id",
        "title",
        "capability",
        "purpose",
        "inputs",
        "expected",
        "expected_metadata",
        "derivation",
        "formula",
        "parameter_sources",
        "repository_references",
        "ledger_expectations",
        "review_notes",
        "review_status",
    }
)
_LEDGER_EXPECTATION_REQUIRED_FIELDS = frozenset(
    {
        "ledger",
        "formula",
        "rule_code",
        "rule_source",
        "result",
        "input_values",
    }
)
_REVIEW_STATUSES = frozenset(
    {
        "pending_human_review",
        "human_reviewed",
        "approved_as_project_reference_case",
    }
)
_FORBIDDEN_NONDETERMINISTIC_KEYS = frozenset(
    {
        "created_at",
        "generated_at",
        "timestamp",
        "uuid",
        "random_id",
        "absolute_path",
    }
)
_CASE_ID_PATTERN = re.compile(r"^REF-[A-Z0-9]+(?:-[A-Z0-9]+)+$")
_ABSOLUTE_PATH_PATTERN = re.compile(r"^(?:[A-Za-z]:[\\/]|/)")
_TIMESTAMP_PATTERN = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:")


class ReferenceCaseFixtureError(ValueError):
    """Raised when a reference-case fixture violates its test contract."""


@dataclass(frozen=True, slots=True)
class LedgerExpectation:
    """Stable Calculation Ledger fields expected by one reference case."""

    ledger: str
    formula: str
    rule_code: str
    rule_source: str
    result: str
    input_values: dict[str, str]


@dataclass(frozen=True, slots=True)
class ReferenceCase:
    """Validated, independently derived reference-case declaration."""

    case_id: str
    title: str
    capability: str
    purpose: str
    inputs: dict[str, object]
    expected: dict[str, str]
    expected_metadata: dict[str, object]
    derivation: str
    formula: str
    parameter_sources: tuple[str, ...]
    repository_references: tuple[str, ...]
    ledger_expectations: tuple[LedgerExpectation, ...]
    review_notes: str
    review_status: str


def load_reference_document(
    path: Path = REFERENCE_CASES_PATH,
) -> dict[str, object]:
    """Load the raw JSON document without deriving any expected result."""

    raw: object = json.loads(path.read_text(encoding="utf-8"))
    return _require_mapping(raw, "documento raiz")


def load_reference_cases(
    path: Path = REFERENCE_CASES_PATH,
) -> tuple[ReferenceCase, ...]:
    """Load and validate all versioned reference cases."""

    return parse_reference_document(load_reference_document(path))


def parse_reference_document(document: object) -> tuple[ReferenceCase, ...]:
    """Validate a raw fixture document and return immutable case models."""

    root = _require_mapping(document, "documento raiz")
    if set(root) != {"fixture_schema_version", "cases"}:
        raise ReferenceCaseFixtureError(
            "documento raiz deve conter apenas fixture_schema_version e cases."
        )
    if _require_string(root, "fixture_schema_version") != "1.0":
        raise ReferenceCaseFixtureError("fixture_schema_version deve ser 1.0.")

    raw_cases = _require_list(_required(root, "cases"), "cases")
    if not raw_cases:
        raise ReferenceCaseFixtureError("cases nao pode ser vazio.")

    cases = tuple(_parse_case(item, index) for index, item in enumerate(raw_cases))
    case_ids = [case.case_id for case in cases]
    if len(case_ids) != len(set(case_ids)):
        raise ReferenceCaseFixtureError("case_id duplicado.")

    _validate_deterministic_content(root)
    return cases


def _parse_case(value: object, index: int) -> ReferenceCase:
    context = f"cases[{index}]"
    item = _require_mapping(value, context)
    missing = _CASE_REQUIRED_FIELDS - set(item)
    if missing:
        fields = ", ".join(sorted(missing))
        raise ReferenceCaseFixtureError(f"{context} possui campos ausentes: {fields}.")
    extra = set(item) - _CASE_REQUIRED_FIELDS
    if extra:
        fields = ", ".join(sorted(extra))
        raise ReferenceCaseFixtureError(f"{context} possui campos extras: {fields}.")

    case_id = _require_string(item, "case_id", context=context)
    if _CASE_ID_PATTERN.fullmatch(case_id) is None:
        raise ReferenceCaseFixtureError(f"{context}.case_id possui formato invalido.")

    inputs = _require_mapping(_required(item, "inputs"), f"{context}.inputs")
    if not inputs:
        raise ReferenceCaseFixtureError(f"{context}.inputs nao pode ser vazio.")

    expected = _parse_expected(
        _required(item, "expected"),
        context=f"{context}.expected",
    )
    expected_metadata = _require_mapping(
        _required(item, "expected_metadata"),
        f"{context}.expected_metadata",
    )
    ledger_expectations = _parse_ledger_expectations(
        _required(item, "ledger_expectations"),
        context=f"{context}.ledger_expectations",
    )
    review_status = _require_string(item, "review_status", context=context)
    if review_status not in _REVIEW_STATUSES:
        raise ReferenceCaseFixtureError(f"{context}.review_status invalido.")

    return ReferenceCase(
        case_id=case_id,
        title=_require_string(item, "title", context=context),
        capability=_require_string(item, "capability", context=context),
        purpose=_require_string(item, "purpose", context=context),
        inputs=inputs,
        expected=expected,
        expected_metadata=expected_metadata,
        derivation=_require_string(item, "derivation", context=context),
        formula=_require_string(item, "formula", context=context),
        parameter_sources=_require_string_tuple(
            _required(item, "parameter_sources"),
            f"{context}.parameter_sources",
        ),
        repository_references=_require_string_tuple(
            _required(item, "repository_references"),
            f"{context}.repository_references",
        ),
        ledger_expectations=ledger_expectations,
        review_notes=_require_string(item, "review_notes", context=context),
        review_status=review_status,
    )


def _parse_expected(value: object, *, context: str) -> dict[str, str]:
    expected = _require_mapping(value, context)
    if not expected:
        raise ReferenceCaseFixtureError(f"{context} nao pode ser vazio.")

    parsed: dict[str, str] = {}
    for name, raw_value in expected.items():
        if not isinstance(raw_value, str) or not raw_value.strip():
            raise ReferenceCaseFixtureError(
                f"{context}.{name} deve ser Decimal esperado em texto."
            )
        try:
            decimal_value = Decimal(raw_value)
        except InvalidOperation as exc:
            raise ReferenceCaseFixtureError(
                f"{context}.{name} possui Decimal esperado invalido."
            ) from exc
        if not decimal_value.is_finite():
            raise ReferenceCaseFixtureError(
                f"{context}.{name} possui Decimal esperado nao finito."
            )
        parsed[name] = raw_value
    return parsed


def _parse_ledger_expectations(
    value: object,
    *,
    context: str,
) -> tuple[LedgerExpectation, ...]:
    raw_expectations = _require_list(value, context)
    if not raw_expectations:
        raise ReferenceCaseFixtureError(f"{context} nao pode ser vazio.")

    expectations: list[LedgerExpectation] = []
    for index, raw_expectation in enumerate(raw_expectations):
        item_context = f"{context}[{index}]"
        item = _require_mapping(raw_expectation, item_context)
        missing = _LEDGER_EXPECTATION_REQUIRED_FIELDS - set(item)
        if missing:
            fields = ", ".join(sorted(missing))
            raise ReferenceCaseFixtureError(
                f"{item_context} possui campos ausentes: {fields}."
            )
        extra = set(item) - _LEDGER_EXPECTATION_REQUIRED_FIELDS
        if extra:
            fields = ", ".join(sorted(extra))
            raise ReferenceCaseFixtureError(
                f"{item_context} possui campos extras: {fields}."
            )
        result = _require_string(item, "result", context=item_context)
        try:
            result_decimal = Decimal(result)
        except InvalidOperation as exc:
            raise ReferenceCaseFixtureError(
                f"{item_context}.result possui Decimal invalido."
            ) from exc
        if not result_decimal.is_finite():
            raise ReferenceCaseFixtureError(f"{item_context}.result deve ser finito.")

        raw_inputs = _require_mapping(
            _required(item, "input_values"),
            f"{item_context}.input_values",
        )
        input_values = {
            name: _require_non_blank_text(raw_value, f"{item_context}.{name}")
            for name, raw_value in raw_inputs.items()
        }
        expectations.append(
            LedgerExpectation(
                ledger=_require_string(item, "ledger", context=item_context),
                formula=_require_string(item, "formula", context=item_context),
                rule_code=_require_string(
                    item,
                    "rule_code",
                    context=item_context,
                ),
                rule_source=_require_string(
                    item,
                    "rule_source",
                    context=item_context,
                ),
                result=result,
                input_values=input_values,
            )
        )
    return tuple(expectations)


def _validate_deterministic_content(value: object, *, location: str = "root") -> None:
    if isinstance(value, dict):
        mapping = cast(dict[object, object], value)
        for key, item in mapping.items():
            if isinstance(key, str) and key.lower() in _FORBIDDEN_NONDETERMINISTIC_KEYS:
                raise ReferenceCaseFixtureError(
                    f"{location} contem campo nao deterministico: {key}."
                )
            _validate_deterministic_content(item, location=f"{location}.{key}")
        return

    if isinstance(value, list):
        for index, item in enumerate(value):
            _validate_deterministic_content(item, location=f"{location}[{index}]")
        return

    if isinstance(value, str):
        if _ABSOLUTE_PATH_PATTERN.match(value):
            raise ReferenceCaseFixtureError(
                f"{location} contem caminho absoluto nao permitido."
            )
        if _TIMESTAMP_PATTERN.search(value):
            raise ReferenceCaseFixtureError(
                f"{location} contem timestamp nao permitido."
            )


def _required(mapping: dict[str, object], key: str) -> object:
    if key not in mapping:
        raise ReferenceCaseFixtureError(f"campo obrigatorio ausente: {key}.")
    return mapping[key]


def _require_string(
    mapping: dict[str, object],
    key: str,
    *,
    context: str = "documento",
) -> str:
    return _require_non_blank_text(_required(mapping, key), f"{context}.{key}")


def _require_non_blank_text(value: object, context: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ReferenceCaseFixtureError(f"{context} deve ser texto nao vazio.")
    return value


def _require_mapping(value: object, context: str) -> dict[str, object]:
    if not isinstance(value, dict) or not all(isinstance(key, str) for key in value):
        raise ReferenceCaseFixtureError(f"{context} deve ser objeto JSON.")
    return cast(dict[str, object], value)


def _require_list(value: object, context: str) -> list[object]:
    if not isinstance(value, list):
        raise ReferenceCaseFixtureError(f"{context} deve ser lista JSON.")
    return cast(list[object], value)


def _require_string_tuple(value: object, context: str) -> tuple[str, ...]:
    raw_items = _require_list(value, context)
    if not raw_items:
        raise ReferenceCaseFixtureError(f"{context} nao pode ser vazio.")
    return tuple(
        _require_non_blank_text(item, f"{context}[{index}]")
        for index, item in enumerate(raw_items)
    )
