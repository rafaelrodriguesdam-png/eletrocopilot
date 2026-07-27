"""Versioned provenance primitives for deterministic calculations."""

from eletrocopilot.engineering.provenance.canonical import (
    CanonicalizationError,
    canonical_decimal,
    canonical_json_bytes,
    canonical_sha256,
)
from eletrocopilot.engineering.provenance.engine import (
    CURRENT_ENGINE_PROVENANCE,
    ENGINE_BUILD,
    ENGINE_ID,
)
from eletrocopilot.engineering.provenance.file_hash import report_file_hash
from eletrocopilot.engineering.provenance.fingerprint import (
    FINGERPRINT_SCHEMA_VERSION,
    create_calculation_fingerprint,
)
from eletrocopilot.engineering.provenance.models import (
    SHA256_ALGORITHM,
    CalculationFingerprint,
    EngineProvenance,
    ProvenanceValidationError,
    RulesetManifest,
    RulesetStatus,
)

__all__ = [
    "CURRENT_ENGINE_PROVENANCE",
    "ENGINE_BUILD",
    "ENGINE_ID",
    "FINGERPRINT_SCHEMA_VERSION",
    "SHA256_ALGORITHM",
    "CalculationFingerprint",
    "CanonicalizationError",
    "EngineProvenance",
    "ProvenanceValidationError",
    "RulesetManifest",
    "RulesetStatus",
    "canonical_decimal",
    "canonical_json_bytes",
    "canonical_sha256",
    "create_calculation_fingerprint",
    "report_file_hash",
]
