"""Formal governance gate for the residential foundation before Phase 24A.

The gate consumes the immutable review produced after the engineering and
report package consistency checks. It does not recalculate electrical rules and
does not certify normative conformity.
"""

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass
from enum import StrEnum

from eletrocopilot.engineering.provenance import RulesetStatus
from eletrocopilot.engineering.review.models import (
    FindingReviewStatus,
    NormativeEvidenceKind,
    NormativeFindingSeverity,
    NormativeFindingStatus,
)
from eletrocopilot.engineering.review.residential import ResidentialProjectReview

GOVERNANCE_GATE_SCHEMA_VERSION = "1.0"
GOVERNANCE_RELEASE_TARGET = "fase-24a"

_CHECK_ID_PATTERN = re.compile(r"^GATE-[A-Z0-9]+(?:-[A-Z0-9]+)*$")


class GovernanceGateValidationError(ValueError):
    """Raised when governance gate inputs or outputs violate their contract."""


class GovernanceGateStatus(StrEnum):
    """Final decision for continuing to the next development phase."""

    LIBERADO = "liberado"
    REQUER_REVISAO_HUMANA = "requer_revisao_humana"
    BLOQUEADO = "bloqueado"


class GovernanceCheckStatus(StrEnum):
    """State of one objective governance check."""

    APROVADO = "aprovado"
    PENDENTE = "pendente"
    BLOQUEADO = "bloqueado"


@dataclass(frozen=True, slots=True)
class GovernanceGateCheck:
    """One deterministic and traceable governance check."""

    identificacao: str
    titulo: str
    descricao: str
    status: GovernanceCheckStatus
    referencias: tuple[str, ...]

    def __post_init__(self) -> None:
        _validate_identifier(self.identificacao)
        _validate_text(self.titulo, "titulo", max_length=200)
        _validate_text(self.descricao, "descricao", max_length=800)
        if not isinstance(self.status, GovernanceCheckStatus):
            raise GovernanceGateValidationError(
                "status deve ser GovernanceCheckStatus."
            )
        object.__setattr__(
            self,
            "referencias",
            _sorted_unique_texts(self.referencias, "referencias"),
        )


@dataclass(frozen=True, slots=True)
class ResidentialGovernanceGate:
    """Immutable gate result used to decide the Phase 24A handoff."""

    gate_schema_version: str
    release_target: str
    status: GovernanceGateStatus
    identificacao_tecnica_projeto: str
    ruleset_id: str
    ruleset_version: str
    ruleset_content_hash: str
    fingerprint_digest: str
    verificacoes: tuple[GovernanceGateCheck, ...]

    def __post_init__(self) -> None:
        _validate_text(
            self.gate_schema_version,
            "gate_schema_version",
            max_length=40,
        )
        _validate_text(self.release_target, "release_target", max_length=80)
        if not isinstance(self.status, GovernanceGateStatus):
            raise GovernanceGateValidationError("status deve ser GovernanceGateStatus.")
        _validate_text(
            self.identificacao_tecnica_projeto,
            "identificacao_tecnica_projeto",
            max_length=160,
        )
        _validate_text(self.ruleset_id, "ruleset_id", max_length=240)
        _validate_text(self.ruleset_version, "ruleset_version", max_length=80)
        _validate_sha256(self.ruleset_content_hash, "ruleset_content_hash")
        _validate_sha256(self.fingerprint_digest, "fingerprint_digest")
        object.__setattr__(
            self,
            "verificacoes",
            _sorted_checks(self.verificacoes),
        )

    @property
    def aprovadas(self) -> int:
        return sum(
            item.status == GovernanceCheckStatus.APROVADO for item in self.verificacoes
        )

    @property
    def pendentes(self) -> int:
        return sum(
            item.status == GovernanceCheckStatus.PENDENTE for item in self.verificacoes
        )

    @property
    def bloqueadas(self) -> int:
        return sum(
            item.status == GovernanceCheckStatus.BLOQUEADO for item in self.verificacoes
        )


def avaliar_gate_governanca_residencial(
    revisao: ResidentialProjectReview,
) -> ResidentialGovernanceGate:
    """Evaluate the formal handoff gate without recalculating engineering rules."""

    if not isinstance(revisao, ResidentialProjectReview):
        raise GovernanceGateValidationError(
            "revisao deve ser ResidentialProjectReview."
        )

    verificacoes = (
        _check_identity_and_provenance(revisao),
        _check_engine_ledger_report_evidence(revisao),
        _check_ruleset_state(revisao),
        _check_technical_findings(revisao),
        _check_human_review(revisao),
    )
    status = _derive_gate_status(verificacoes)

    return ResidentialGovernanceGate(
        gate_schema_version=GOVERNANCE_GATE_SCHEMA_VERSION,
        release_target=GOVERNANCE_RELEASE_TARGET,
        status=status,
        identificacao_tecnica_projeto=revisao.identificacao_tecnica_projeto,
        ruleset_id=revisao.ruleset.ruleset_id,
        ruleset_version=revisao.ruleset.ruleset_version,
        ruleset_content_hash=revisao.ruleset.content_hash,
        fingerprint_digest=revisao.fingerprint.fingerprint_digest,
        verificacoes=verificacoes,
    )


def _check_identity_and_provenance(
    revisao: ResidentialProjectReview,
) -> GovernanceGateCheck:
    expected_project_id = (
        f"PROJECT-SHA256-{revisao.fingerprint.fingerprint_digest.upper()}"
    )
    consistent = bool(
        revisao.identificacao_tecnica_projeto == expected_project_id
        and revisao.fingerprint.ruleset == revisao.ruleset
        and revisao.fingerprint.fingerprint_digest
        and revisao.ruleset.content_hash
    )

    return GovernanceGateCheck(
        identificacao="GATE-IDENTITY-PROVENANCE",
        titulo="Identidade e proveniência",
        descricao=(
            "Projeto, fingerprint e RulesetManifest possuem identidade coerente."
            if consistent
            else "Projeto, fingerprint ou RulesetManifest apresentam divergência."
        ),
        status=(
            GovernanceCheckStatus.APROVADO
            if consistent
            else GovernanceCheckStatus.BLOQUEADO
        ),
        referencias=(
            "fingerprint:residential-project",
            f"ruleset:{revisao.ruleset.ruleset_id}",
        ),
    )


def _check_engine_ledger_report_evidence(
    revisao: ResidentialProjectReview,
) -> GovernanceGateCheck:
    evidencias = tuple(
        evidence for finding in revisao.achados for evidence in finding.evidencias
    )
    references = {evidence.referencia for evidence in evidencias}
    required_references = {
        "engine:apparent-current:voltage-origin",
        "ledger:circuit-division",
        "report:initial-package",
        f"ruleset:{revisao.ruleset.ruleset_id}",
    }
    missing_references = sorted(required_references - references)

    blocked_findings_have_evidence = all(
        finding.status != NormativeFindingStatus.BLOQUEADO
        or (
            finding.dependencias_bloqueantes
            and any(
                evidence.tipo == NormativeEvidenceKind.BLOQUEIO
                for evidence in finding.evidencias
            )
        )
        for finding in revisao.achados
    )
    controlled_source_ids = {source.identificacao for source in revisao.fontes}
    sources_are_controlled = all(
        {source.identificacao for source in finding.fontes} <= controlled_source_ids
        for finding in revisao.achados
    )
    consistent = (
        not missing_references
        and blocked_findings_have_evidence
        and sources_are_controlled
    )

    if consistent:
        description = (
            "A revisão contém referências controladas ao motor, ao Calculation "
            "Ledger, ao pacote de relatórios, aos bloqueios e ao ruleset."
        )
    else:
        details: list[str] = []
        if missing_references:
            details.append("referências ausentes: " + ", ".join(missing_references))
        if not blocked_findings_have_evidence:
            details.append("bloqueio sem evidência ou dependência correspondente")
        if not sources_are_controlled:
            details.append("achado usa fonte fora do conjunto controlado")
        description = (
            "Concordância de evidências incompleta: " + "; ".join(details) + "."
        )

    return GovernanceGateCheck(
        identificacao="GATE-ENGINE-LEDGER-REPORT",
        titulo="Motor, Ledger e relatórios",
        descricao=description,
        status=(
            GovernanceCheckStatus.APROVADO
            if consistent
            else GovernanceCheckStatus.BLOQUEADO
        ),
        referencias=tuple(sorted(required_references)),
    )


def _check_ruleset_state(
    revisao: ResidentialProjectReview,
) -> GovernanceGateCheck:
    if revisao.ruleset.status == RulesetStatus.RETIRED:
        status = GovernanceCheckStatus.BLOQUEADO
        description = "O ruleset usado pela revisão está retirado."
    elif revisao.ruleset.status == RulesetStatus.DRAFT:
        status = GovernanceCheckStatus.PENDENTE
        description = (
            "O ruleset permanece DRAFT e precisa de revisão humana antes da "
            "liberação formal da Fase 24A."
        )
    else:
        status = GovernanceCheckStatus.APROVADO
        description = "O ruleset está marcado como aprovado para uso."

    return GovernanceGateCheck(
        identificacao="GATE-RULESET-STATE",
        titulo="Estado do ruleset",
        descricao=description,
        status=status,
        referencias=(f"ruleset:{revisao.ruleset.ruleset_id}",),
    )


def _check_technical_findings(
    revisao: ResidentialProjectReview,
) -> GovernanceGateCheck:
    blocking_failures = tuple(
        finding
        for finding in revisao.achados
        if finding.status == NormativeFindingStatus.NAO_ATENDIDO
        and finding.severidade
        in {
            NormativeFindingSeverity.ALTA,
            NormativeFindingSeverity.BLOQUEADORA,
        }
    )
    pending_findings = tuple(
        finding
        for finding in revisao.achados
        if finding.status
        in {
            NormativeFindingStatus.NAO_ATENDIDO,
            NormativeFindingStatus.PENDENTE,
            NormativeFindingStatus.BLOQUEADO,
        }
    )

    if blocking_failures:
        status = GovernanceCheckStatus.BLOQUEADO
        description = (
            "Existem achados técnicos não atendidos de severidade alta ou "
            "bloqueadora: "
            + ", ".join(item.identificacao for item in blocking_failures)
            + "."
        )
    elif pending_findings:
        status = GovernanceCheckStatus.PENDENTE
        description = (
            "Existem limitações ou dependências explicitamente registradas. "
            "Elas não são ocultadas e devem ser analisadas no acompanhamento: "
            + ", ".join(item.identificacao for item in pending_findings)
            + "."
        )
    else:
        status = GovernanceCheckStatus.APROVADO
        description = (
            "Não existem achados técnicos pendentes, bloqueados ou não atendidos."
        )

    return GovernanceGateCheck(
        identificacao="GATE-TECHNICAL-FINDINGS",
        titulo="Achados técnicos",
        descricao=description,
        status=status,
        referencias=tuple(item.identificacao for item in revisao.achados),
    )


def _check_human_review(
    revisao: ResidentialProjectReview,
) -> GovernanceGateCheck:
    pending = tuple(
        finding
        for finding in revisao.achados
        if finding.estado_revisao != FindingReviewStatus.REVISADO_HUMANAMENTE
    )
    if pending:
        status = GovernanceCheckStatus.PENDENTE
        description = (
            "A revisão humana ainda não foi concluída para todos os achados. "
            "Este é o ponto formal de parada para acompanhamento do professor."
        )
    else:
        status = GovernanceCheckStatus.APROVADO
        description = "Todos os achados registram revisão humana concluída."

    return GovernanceGateCheck(
        identificacao="GATE-HUMAN-REVIEW",
        titulo="Revisão humana",
        descricao=description,
        status=status,
        referencias=tuple(item.identificacao for item in pending)
        or ("review:all-findings-human-reviewed",),
    )


def _derive_gate_status(
    checks: Sequence[GovernanceGateCheck],
) -> GovernanceGateStatus:
    if any(item.status == GovernanceCheckStatus.BLOQUEADO for item in checks):
        return GovernanceGateStatus.BLOQUEADO
    if any(item.status == GovernanceCheckStatus.PENDENTE for item in checks):
        return GovernanceGateStatus.REQUER_REVISAO_HUMANA
    return GovernanceGateStatus.LIBERADO


def _validate_identifier(value: object) -> str:
    text = _validate_text(value, "identificacao", max_length=160)
    if not _CHECK_ID_PATTERN.fullmatch(text):
        raise GovernanceGateValidationError(
            "identificacao do gate possui formato invalido."
        )
    return text


def _validate_text(value: object, field: str, *, max_length: int) -> str:
    if not isinstance(value, str) or not value:
        raise GovernanceGateValidationError(f"{field} deve ser texto nao vazio.")
    if value != value.strip():
        raise GovernanceGateValidationError(
            f"{field} nao pode conter espacos externos."
        )
    if len(value) > max_length:
        raise GovernanceGateValidationError(
            f"{field} deve ter no maximo {max_length} caracteres."
        )
    return value


def _validate_sha256(value: object, field: str) -> str:
    text = _validate_text(value, field, max_length=64)
    if not re.fullmatch(r"[0-9a-f]{64}", text):
        raise GovernanceGateValidationError(
            f"{field} deve ser SHA-256 hexadecimal minusculo."
        )
    return text


def _sorted_unique_texts(value: object, field: str) -> tuple[str, ...]:
    if not isinstance(value, Sequence) or isinstance(value, (str, bytes)):
        raise GovernanceGateValidationError(f"{field} deve ser uma sequencia.")
    items = tuple(_validate_text(item, field, max_length=280) for item in value)
    if not items:
        raise GovernanceGateValidationError(f"{field} deve possuir ao menos um item.")
    if len(set(items)) != len(items):
        raise GovernanceGateValidationError(f"{field} contem itens duplicados.")
    return tuple(sorted(items))


def _sorted_checks(value: object) -> tuple[GovernanceGateCheck, ...]:
    if not isinstance(value, Sequence) or isinstance(value, (str, bytes)):
        raise GovernanceGateValidationError("verificacoes deve ser uma sequencia.")
    checks: list[GovernanceGateCheck] = []
    identifiers: set[str] = set()
    for item in value:
        if not isinstance(item, GovernanceGateCheck):
            raise GovernanceGateValidationError(
                "verificacoes contem item de tipo invalido."
            )
        if item.identificacao in identifiers:
            raise GovernanceGateValidationError(
                "verificacoes contem identificacoes duplicadas."
            )
        identifiers.add(item.identificacao)
        checks.append(item)
    if not checks:
        raise GovernanceGateValidationError(
            "verificacoes deve possuir ao menos um item."
        )
    return tuple(sorted(checks, key=lambda item: item.identificacao))


__all__ = [
    "GOVERNANCE_GATE_SCHEMA_VERSION",
    "GOVERNANCE_RELEASE_TARGET",
    "GovernanceCheckStatus",
    "GovernanceGateCheck",
    "GovernanceGateStatus",
    "GovernanceGateValidationError",
    "ResidentialGovernanceGate",
    "avaliar_gate_governanca_residencial",
]
