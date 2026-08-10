"""Reproducible state for explicit residential circuit connection plans."""

from __future__ import annotations

import re
from dataclasses import dataclass
from enum import StrEnum

from eletrocopilot.domain.entities import SistemaAlimentacao
from eletrocopilot.engineering.circuits.connections import (
    PlanoLigacoesCircuitos,
    plano_ligacoes_esta_atualizado,
)
from eletrocopilot.engineering.circuits.residential import CircuitDivisionResult
from eletrocopilot.engineering.provenance.canonical import canonical_sha256
from eletrocopilot.engineering.provenance.models import (
    CalculationFingerprint,
    ProvenanceValidationError,
)

RESIDENTIAL_CONNECTION_PLAN_DIGEST_SCHEMA_VERSION = "1.0"
RESIDENTIAL_REPRODUCIBLE_STATE_SCHEMA_VERSION = "1.0"
_SHA256_DIGEST_PATTERN = re.compile(r"^[0-9a-f]{64}$")


class ResidentialConnectionPlanFreshness(StrEnum):
    """Freshness of one explicit connection plan against current engineering state."""

    NAO_DEFINIDO = "nao_definido"
    ATUALIZADO = "atualizado"
    DESATUALIZADO = "desatualizado"


@dataclass(frozen=True, slots=True)
class ResidentialReproducibleFreshness:
    """Independent freshness dimensions of one generated reproducible state."""

    connection_plan_freshness: ResidentialConnectionPlanFreshness
    calculation_fingerprint_matches: bool
    connection_plan_digest_matches: bool
    state_digest_matches: bool

    def __post_init__(self) -> None:
        if not isinstance(
            self.connection_plan_freshness,
            ResidentialConnectionPlanFreshness,
        ):
            raise ProvenanceValidationError(
                "connection_plan_freshness deve ser "
                "ResidentialConnectionPlanFreshness."
            )

        for field_name in (
            "calculation_fingerprint_matches",
            "connection_plan_digest_matches",
            "state_digest_matches",
        ):
            if type(getattr(self, field_name)) is not bool:
                raise ProvenanceValidationError(f"{field_name} deve ser bool.")

        expected_state_digest_matches = (
            self.calculation_fingerprint_matches and self.connection_plan_digest_matches
        )
        if self.state_digest_matches != expected_state_digest_matches:
            raise ProvenanceValidationError(
                "state_digest_matches deve corresponder aos componentes "
                "do estado reproduzivel."
            )


@dataclass(frozen=True, slots=True)
class ResidentialReproducibleState:
    """Composite identity of calculations and the explicit connection plan."""

    state_schema_version: str
    calculation_fingerprint: CalculationFingerprint
    connection_plan: PlanoLigacoesCircuitos | None
    connection_plan_digest: str | None
    state_digest: str

    def __post_init__(self) -> None:
        if self.state_schema_version != RESIDENTIAL_REPRODUCIBLE_STATE_SCHEMA_VERSION:
            raise ProvenanceValidationError(
                "state_schema_version deve corresponder a versao atual."
            )
        if not isinstance(self.calculation_fingerprint, CalculationFingerprint):
            raise ProvenanceValidationError(
                "calculation_fingerprint deve ser CalculationFingerprint."
            )

        if self.connection_plan is None:
            if self.connection_plan_digest is not None:
                raise ProvenanceValidationError(
                    "connection_plan_digest deve ser None quando nao houver plano."
                )
        else:
            _validate_digest(self.connection_plan_digest, "connection_plan_digest")
            expected_plan_digest = create_residential_connection_plan_digest(
                self.connection_plan
            )
            if self.connection_plan_digest != expected_plan_digest:
                raise ProvenanceValidationError(
                    "connection_plan_digest nao corresponde ao plano."
                )

        _validate_digest(self.state_digest, "state_digest")
        expected_state_digest = canonical_sha256(self.payload())
        if self.state_digest != expected_state_digest:
            raise ProvenanceValidationError(
                "state_digest nao corresponde ao estado reproduzivel."
            )

    def payload(self) -> dict[str, object]:
        """Return the canonical composite identity without its own digest."""

        return {
            "state_schema_version": self.state_schema_version,
            "calculation_fingerprint_digest": (
                self.calculation_fingerprint.fingerprint_digest
            ),
            "connection_plan_digest": self.connection_plan_digest,
        }


def create_residential_connection_plan_digest(
    plan: PlanoLigacoesCircuitos,
) -> str:
    """Hash the complete explicit connection choice and its structural bindings."""

    if not isinstance(plan, PlanoLigacoesCircuitos):
        raise ProvenanceValidationError(
            "plan deve ser uma instancia de PlanoLigacoesCircuitos."
        )

    payload: dict[str, object] = {
        "schema_version": RESIDENTIAL_CONNECTION_PLAN_DIGEST_SCHEMA_VERSION,
        "division_signature": plan.assinatura_divisao,
        "supply_signature": plan.assinatura_alimentacao,
        "associations": [
            {
                "circuit_identification": association.identificacao_circuito,
                "phases": [
                    phase.value for phase in association.ligacao.fases_utilizadas
                ],
                "neutral_used": association.ligacao.neutro_utilizado,
            }
            for association in plan.associacoes
        ],
    }
    return canonical_sha256(payload)


def create_residential_reproducible_state(
    *,
    calculation_fingerprint: CalculationFingerprint,
    connection_plan: PlanoLigacoesCircuitos | None,
) -> ResidentialReproducibleState:
    """Create a deterministic composite state without changing calculation scope."""

    if not isinstance(calculation_fingerprint, CalculationFingerprint):
        raise ProvenanceValidationError(
            "calculation_fingerprint deve ser CalculationFingerprint."
        )
    if connection_plan is not None and not isinstance(
        connection_plan,
        PlanoLigacoesCircuitos,
    ):
        raise ProvenanceValidationError(
            "connection_plan deve ser PlanoLigacoesCircuitos ou None."
        )

    connection_plan_digest = (
        create_residential_connection_plan_digest(connection_plan)
        if connection_plan is not None
        else None
    )
    payload: dict[str, object] = {
        "state_schema_version": RESIDENTIAL_REPRODUCIBLE_STATE_SCHEMA_VERSION,
        "calculation_fingerprint_digest": calculation_fingerprint.fingerprint_digest,
        "connection_plan_digest": connection_plan_digest,
    }
    return ResidentialReproducibleState(
        state_schema_version=RESIDENTIAL_REPRODUCIBLE_STATE_SCHEMA_VERSION,
        calculation_fingerprint=calculation_fingerprint,
        connection_plan=connection_plan,
        connection_plan_digest=connection_plan_digest,
        state_digest=canonical_sha256(payload),
    )


def determine_residential_reproducible_freshness(
    *,
    generated_state: ResidentialReproducibleState,
    current_calculation_fingerprint: CalculationFingerprint,
    current_connection_plan: PlanoLigacoesCircuitos | None,
    current_division: CircuitDivisionResult,
    current_supply_system: SistemaAlimentacao,
) -> ResidentialReproducibleFreshness:
    """Compare generated identity with current calculation and connection state."""

    if not isinstance(generated_state, ResidentialReproducibleState):
        raise ProvenanceValidationError(
            "generated_state deve ser ResidentialReproducibleState."
        )
    if not isinstance(
        current_calculation_fingerprint,
        CalculationFingerprint,
    ):
        raise ProvenanceValidationError(
            "current_calculation_fingerprint deve ser CalculationFingerprint."
        )

    plan_freshness = determine_residential_connection_plan_freshness(
        connection_plan=current_connection_plan,
        division=current_division,
        supply_system=current_supply_system,
    )

    current_state = create_residential_reproducible_state(
        calculation_fingerprint=current_calculation_fingerprint,
        connection_plan=current_connection_plan,
    )

    calculation_matches = (
        generated_state.calculation_fingerprint.fingerprint_digest
        == current_calculation_fingerprint.fingerprint_digest
    )
    plan_digest_matches = (
        generated_state.connection_plan_digest == current_state.connection_plan_digest
    )

    return ResidentialReproducibleFreshness(
        connection_plan_freshness=plan_freshness,
        calculation_fingerprint_matches=calculation_matches,
        connection_plan_digest_matches=plan_digest_matches,
        state_digest_matches=(
            generated_state.state_digest == current_state.state_digest
        ),
    )


def determine_residential_connection_plan_freshness(
    *,
    connection_plan: PlanoLigacoesCircuitos | None,
    division: CircuitDivisionResult,
    supply_system: SistemaAlimentacao,
) -> ResidentialConnectionPlanFreshness:
    """Classify whether an explicit plan still belongs to current structure."""

    if not isinstance(division, CircuitDivisionResult):
        raise ProvenanceValidationError("division deve ser CircuitDivisionResult.")
    if not isinstance(supply_system, SistemaAlimentacao):
        raise ProvenanceValidationError("supply_system deve ser SistemaAlimentacao.")

    if connection_plan is None:
        return ResidentialConnectionPlanFreshness.NAO_DEFINIDO

    if not isinstance(connection_plan, PlanoLigacoesCircuitos):
        raise ProvenanceValidationError(
            "connection_plan deve ser PlanoLigacoesCircuitos ou None."
        )

    if plano_ligacoes_esta_atualizado(
        connection_plan,
        divisao=division,
        sistema=supply_system,
    ):
        return ResidentialConnectionPlanFreshness.ATUALIZADO

    return ResidentialConnectionPlanFreshness.DESATUALIZADO


def _validate_digest(value: object, field_name: str) -> None:
    if not isinstance(value, str) or _SHA256_DIGEST_PATTERN.fullmatch(value) is None:
        raise ProvenanceValidationError(
            f"{field_name} deve possuir 64 caracteres hexadecimais minusculos."
        )


__all__ = [
    "RESIDENTIAL_CONNECTION_PLAN_DIGEST_SCHEMA_VERSION",
    "RESIDENTIAL_REPRODUCIBLE_STATE_SCHEMA_VERSION",
    "ResidentialConnectionPlanFreshness",
    "ResidentialReproducibleFreshness",
    "ResidentialReproducibleState",
    "create_residential_connection_plan_digest",
    "create_residential_reproducible_state",
    "determine_residential_connection_plan_freshness",
    "determine_residential_reproducible_freshness",
]
