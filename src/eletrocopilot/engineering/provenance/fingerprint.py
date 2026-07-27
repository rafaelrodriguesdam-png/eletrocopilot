"""Pure construction of deterministic calculation fingerprints."""

from __future__ import annotations

from collections.abc import Mapping

from eletrocopilot.engineering.provenance.canonical import canonical_sha256
from eletrocopilot.engineering.provenance.models import (
    SHA256_ALGORITHM,
    CalculationFingerprint,
    EngineProvenance,
    RulesetManifest,
)

FINGERPRINT_SCHEMA_VERSION = "1.0"


def create_calculation_fingerprint(
    *,
    project_schema_version: str,
    calculation_scope: str,
    technical_inputs: Mapping[str, object],
    ruleset: RulesetManifest,
    engine: EngineProvenance,
    explicit_parameters: Mapping[str, object],
) -> CalculationFingerprint:
    """Create a calculation fingerprint from already classified inputs."""

    payload: dict[str, object] = {
        "fingerprint_schema_version": FINGERPRINT_SCHEMA_VERSION,
        "fingerprint_algorithm": SHA256_ALGORITHM,
        "project_schema_version": project_schema_version,
        "calculation_scope": calculation_scope,
        "technical_inputs": technical_inputs,
        "ruleset": {
            "id": ruleset.ruleset_id,
            "version": ruleset.ruleset_version,
            "hash_algorithm": ruleset.content_hash_algorithm,
            "content_hash": ruleset.content_hash,
        },
        "engine": engine.payload(),
        "explicit_parameters": explicit_parameters,
    }
    digest = canonical_sha256(payload)
    return CalculationFingerprint(
        fingerprint_schema_version=FINGERPRINT_SCHEMA_VERSION,
        fingerprint_algorithm=SHA256_ALGORITHM,
        fingerprint_digest=digest,
        project_schema_version=project_schema_version,
        calculation_scope=calculation_scope,
        technical_inputs=technical_inputs,
        ruleset=ruleset,
        engine=engine,
        explicit_parameters=explicit_parameters,
    )


__all__ = [
    "FINGERPRINT_SCHEMA_VERSION",
    "create_calculation_fingerprint",
]
