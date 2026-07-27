"""Tests for immutable ruleset, engine and fingerprint models."""

from dataclasses import FrozenInstanceError, replace
from decimal import Decimal
from typing import cast

import pytest

from eletrocopilot import __version__
from eletrocopilot.engineering.provenance import (
    CURRENT_ENGINE_PROVENANCE,
    ENGINE_BUILD,
    ENGINE_ID,
    CalculationFingerprint,
    EngineProvenance,
    ProvenanceValidationError,
    RulesetManifest,
    RulesetStatus,
    create_calculation_fingerprint,
)
from eletrocopilot.standards.nbr5410.ruleset_manifest import (
    RESIDENTIAL_RULESET_MANIFEST,
)


def _fingerprint(
    *,
    inputs: dict[str, object] | None = None,
    ruleset: RulesetManifest = RESIDENTIAL_RULESET_MANIFEST,
    engine: EngineProvenance = CURRENT_ENGINE_PROVENANCE,
    project_schema_version: str = "1.0",
    calculation_scope: str = "test_scope",
) -> CalculationFingerprint:
    selected_inputs = inputs if inputs is not None else {"power_va": Decimal("1000")}
    return create_calculation_fingerprint(
        project_schema_version=project_schema_version,
        calculation_scope=calculation_scope,
        technical_inputs=selected_inputs,
        ruleset=ruleset,
        engine=engine,
        explicit_parameters={},
    )


def test_provenance_models_are_immutable() -> None:
    fingerprint = _fingerprint(inputs={"nested": {"value": Decimal("10")}})

    with pytest.raises(FrozenInstanceError):
        RESIDENTIAL_RULESET_MANIFEST.status = RulesetStatus.RETIRED  # type: ignore[misc]
    with pytest.raises(FrozenInstanceError):
        CURRENT_ENGINE_PROVENANCE.engine_build = "changed"  # type: ignore[misc]
    with pytest.raises(FrozenInstanceError):
        fingerprint.calculation_scope = "changed"  # type: ignore[misc]
    with pytest.raises(TypeError):
        cast(dict[str, object], fingerprint.technical_inputs)["new"] = "value"
    with pytest.raises(TypeError):
        nested = cast(
            dict[str, object],
            cast(dict[str, object], fingerprint.technical_inputs)["nested"],
        )
        nested["value"] = Decimal("20")


def test_engine_version_comes_from_package_version_source() -> None:
    assert CURRENT_ENGINE_PROVENANCE.engine_id == ENGINE_ID == "eletrocopilot"
    assert CURRENT_ENGINE_PROVENANCE.engine_version == __version__ == "0.1.0"
    assert CURRENT_ENGINE_PROVENANCE.engine_build == ENGINE_BUILD
    assert ENGINE_BUILD == "engineering-core-1"


@pytest.mark.parametrize(
    ("field_name", "value", "message"),
    [
        ("manifest_schema_version", "", "texto nao vazio"),
        ("content_hash_algorithm", "md5", "sha256"),
        ("content_hash", "ABC", "64 caracteres"),
        ("status", "draft", "RulesetStatus"),
    ],
)
def test_ruleset_manifest_rejects_invalid_fields(
    field_name: str,
    value: object,
    message: str,
) -> None:
    values: dict[str, object] = {
        "manifest_schema_version": "1.0",
        "ruleset_id": "ruleset",
        "ruleset_version": "1",
        "source_reference": "internal",
        "source_revision": "1",
        "ruleset_payload_schema_version": "1.0",
        "content_hash_algorithm": "sha256",
        "content_hash": "0" * 64,
        "status": RulesetStatus.DRAFT,
    }
    values[field_name] = value

    with pytest.raises(ProvenanceValidationError, match=message):
        RulesetManifest(**values)  # type: ignore[arg-type]


def test_calculation_fingerprint_validates_digest_against_payload() -> None:
    valid = _fingerprint()

    with pytest.raises(ProvenanceValidationError, match="nao corresponde"):
        replace(valid, fingerprint_digest="0" * 64)


def test_digest_is_not_part_of_its_own_payload() -> None:
    fingerprint = _fingerprint()
    payload = fingerprint.payload()

    assert "fingerprint_digest" not in payload
    assert fingerprint.fingerprint_digest not in str(payload)


def test_input_ruleset_and_engine_changes_alter_fingerprint() -> None:
    original = _fingerprint()
    changed_input = _fingerprint(inputs={"power_va": Decimal("1001")})
    changed_ruleset = _fingerprint(
        ruleset=replace(
            RESIDENTIAL_RULESET_MANIFEST,
            content_hash="1" * 64,
        )
    )
    changed_version = _fingerprint(
        engine=replace(CURRENT_ENGINE_PROVENANCE, engine_version="0.1.1")
    )
    changed_build = _fingerprint(
        engine=replace(CURRENT_ENGINE_PROVENANCE, engine_build="engineering-core-2")
    )
    changed_engine_id = _fingerprint(
        engine=replace(CURRENT_ENGINE_PROVENANCE, engine_id="other-engine")
    )
    changed_ruleset_id = _fingerprint(
        ruleset=replace(
            RESIDENTIAL_RULESET_MANIFEST,
            ruleset_id="other-ruleset",
        )
    )
    changed_ruleset_version = _fingerprint(
        ruleset=replace(
            RESIDENTIAL_RULESET_MANIFEST,
            ruleset_version="other-version",
        )
    )
    changed_project_schema = _fingerprint(project_schema_version="2.0")
    changed_scope = _fingerprint(calculation_scope="other_scope")

    assert original.fingerprint_digest != changed_input.fingerprint_digest
    assert original.fingerprint_digest != changed_ruleset.fingerprint_digest
    assert original.fingerprint_digest != changed_version.fingerprint_digest
    assert original.fingerprint_digest != changed_build.fingerprint_digest
    assert original.fingerprint_digest != changed_engine_id.fingerprint_digest
    assert original.fingerprint_digest != changed_ruleset_id.fingerprint_digest
    assert original.fingerprint_digest != changed_ruleset_version.fingerprint_digest
    assert original.fingerprint_digest != changed_project_schema.fingerprint_digest
    assert original.fingerprint_digest != changed_scope.fingerprint_digest


def test_ruleset_status_does_not_change_content_or_calculation_hash() -> None:
    reviewed_manifest = replace(
        RESIDENTIAL_RULESET_MANIFEST,
        status=RulesetStatus.INTERNALLY_REVIEWED,
    )

    original = _fingerprint()
    reviewed = _fingerprint(ruleset=reviewed_manifest)

    assert reviewed_manifest.content_hash == RESIDENTIAL_RULESET_MANIFEST.content_hash
    assert reviewed.fingerprint_digest == original.fingerprint_digest
