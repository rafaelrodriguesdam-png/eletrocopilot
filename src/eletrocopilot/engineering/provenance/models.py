"""Immutable provenance models for rulesets and calculations."""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass
from decimal import Decimal
from enum import Enum, StrEnum
from types import MappingProxyType

from eletrocopilot.engineering.provenance.canonical import canonical_sha256

SHA256_ALGORITHM = "sha256"
_SHA256_DIGEST_PATTERN = re.compile(r"^[0-9a-f]{64}$")


class ProvenanceValidationError(ValueError):
    """Raised when provenance data violates its immutable contract."""


class RulesetStatus(StrEnum):
    """Internal lifecycle state of a ruleset manifest."""

    DRAFT = "draft"
    INTERNALLY_REVIEWED = "internally_reviewed"
    APPROVED_FOR_USE = "approved_for_use"
    RETIRED = "retired"


@dataclass(frozen=True, slots=True)
class RulesetManifest:
    """Identity and digest metadata for one effective ruleset payload."""

    manifest_schema_version: str
    ruleset_id: str
    ruleset_version: str
    source_reference: str
    source_revision: str
    ruleset_payload_schema_version: str
    content_hash_algorithm: str
    content_hash: str
    status: RulesetStatus

    def __post_init__(self) -> None:
        for field_name in (
            "manifest_schema_version",
            "ruleset_id",
            "ruleset_version",
            "source_reference",
            "source_revision",
            "ruleset_payload_schema_version",
        ):
            object.__setattr__(
                self,
                field_name,
                _validate_text(getattr(self, field_name), field_name),
            )
        _validate_algorithm(self.content_hash_algorithm, "content_hash_algorithm")
        _validate_digest(self.content_hash, "content_hash")
        if not isinstance(self.status, RulesetStatus):
            raise ProvenanceValidationError(
                "status deve ser uma instancia de RulesetStatus."
            )


@dataclass(frozen=True, slots=True)
class EngineProvenance:
    """Stable identity of the deterministic engine implementation."""

    engine_id: str
    engine_version: str
    engine_build: str

    def __post_init__(self) -> None:
        for field_name in ("engine_id", "engine_version", "engine_build"):
            object.__setattr__(
                self,
                field_name,
                _validate_text(getattr(self, field_name), field_name),
            )

    def payload(self) -> dict[str, str]:
        """Return the canonical engine identity fields."""

        return {
            "id": self.engine_id,
            "version": self.engine_version,
            "build": self.engine_build,
        }


@dataclass(frozen=True, slots=True)
class CalculationFingerprint:
    """Immutable logical identity of inputs, ruleset and engine."""

    fingerprint_schema_version: str
    fingerprint_algorithm: str
    fingerprint_digest: str
    project_schema_version: str
    calculation_scope: str
    technical_inputs: Mapping[str, object]
    ruleset: RulesetManifest
    engine: EngineProvenance
    explicit_parameters: Mapping[str, object]

    def __post_init__(self) -> None:
        for field_name in (
            "fingerprint_schema_version",
            "project_schema_version",
            "calculation_scope",
        ):
            object.__setattr__(
                self,
                field_name,
                _validate_text(getattr(self, field_name), field_name),
            )
        _validate_algorithm(self.fingerprint_algorithm, "fingerprint_algorithm")
        _validate_digest(self.fingerprint_digest, "fingerprint_digest")

        if not isinstance(self.ruleset, RulesetManifest):
            raise ProvenanceValidationError(
                "ruleset deve ser uma instancia de RulesetManifest."
            )
        if not isinstance(self.engine, EngineProvenance):
            raise ProvenanceValidationError(
                "engine deve ser uma instancia de EngineProvenance."
            )

        object.__setattr__(
            self,
            "technical_inputs",
            _freeze_mapping(self.technical_inputs, "technical_inputs"),
        )
        object.__setattr__(
            self,
            "explicit_parameters",
            _freeze_mapping(self.explicit_parameters, "explicit_parameters"),
        )

        expected_digest = canonical_sha256(self.payload())
        if self.fingerprint_digest != expected_digest:
            raise ProvenanceValidationError(
                "fingerprint_digest nao corresponde ao payload canonico."
            )

    def payload(self) -> dict[str, object]:
        """Return the logical payload without its own digest."""

        return {
            "fingerprint_schema_version": self.fingerprint_schema_version,
            "fingerprint_algorithm": self.fingerprint_algorithm,
            "project_schema_version": self.project_schema_version,
            "calculation_scope": self.calculation_scope,
            "technical_inputs": self.technical_inputs,
            "ruleset": {
                "id": self.ruleset.ruleset_id,
                "version": self.ruleset.ruleset_version,
                "hash_algorithm": self.ruleset.content_hash_algorithm,
                "content_hash": self.ruleset.content_hash,
            },
            "engine": self.engine.payload(),
            "explicit_parameters": self.explicit_parameters,
        }


def _validate_text(value: object, field_name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ProvenanceValidationError(f"{field_name} deve ser texto nao vazio.")
    if value != value.strip():
        raise ProvenanceValidationError(
            f"{field_name} nao deve conter espacos nas extremidades."
        )
    return value


def _validate_algorithm(value: object, field_name: str) -> None:
    if value != SHA256_ALGORITHM:
        raise ProvenanceValidationError(f"{field_name} deve ser sha256.")


def _validate_digest(value: object, field_name: str) -> None:
    if not isinstance(value, str) or _SHA256_DIGEST_PATTERN.fullmatch(value) is None:
        raise ProvenanceValidationError(
            f"{field_name} deve possuir 64 caracteres hexadecimais minusculos."
        )


def _freeze_mapping(
    value: object,
    field_name: str,
) -> Mapping[str, object]:
    if not isinstance(value, Mapping):
        raise ProvenanceValidationError(f"{field_name} deve ser um mapping.")

    frozen: dict[str, object] = {}
    for key, item in value.items():
        if type(key) is not str:
            raise ProvenanceValidationError(
                f"{field_name} deve possuir somente chaves string."
            )
        frozen[key] = _freeze_value(item)

    try:
        canonical_sha256(frozen)
    except ValueError as exc:
        raise ProvenanceValidationError(
            f"{field_name} contem valor nao canonicalizavel."
        ) from exc
    return MappingProxyType(frozen)


def _freeze_value(value: object) -> object:
    if isinstance(value, Mapping):
        return _freeze_mapping(value, "mapping interno")
    if isinstance(value, list | tuple):
        return tuple(_freeze_value(item) for item in value)
    if isinstance(value, set | frozenset):
        return frozenset(_freeze_value(item) for item in value)
    if isinstance(value, Decimal | str | int | bool | Enum) or value is None:
        return value
    return value
