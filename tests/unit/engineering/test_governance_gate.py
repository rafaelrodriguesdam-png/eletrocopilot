"""Tests for the formal residential governance gate."""

from __future__ import annotations

from dataclasses import replace

from eletrocopilot.application.use_cases.revisar_projeto_residencial import (
    RevisarProjetoResidencial,
)
from eletrocopilot.engineering.provenance import RulesetStatus
from eletrocopilot.engineering.provenance.residential import (
    create_residential_project_fingerprint,
)
from eletrocopilot.engineering.review import (
    FindingReviewStatus,
    NormativeFindingSeverity,
    NormativeFindingStatus,
    NormativeSourceReference,
    NormativeSourceStatus,
    ResidentialProjectReview,
)
from eletrocopilot.engineering.review.governance import (
    GovernanceCheckStatus,
    GovernanceGateStatus,
    avaliar_gate_governanca_residencial,
)
from eletrocopilot.presentation.streamlit.demo import build_residential_demo_input
from eletrocopilot.presentation.streamlit.flow import execute_streamlit_mvp_flow
from eletrocopilot.standards.nbr5410.ruleset_manifest import (
    RESIDENTIAL_RULESET_MANIFEST,
)


def _review() -> ResidentialProjectReview:
    result = execute_streamlit_mvp_flow(build_residential_demo_input())
    package = result.pacote_relatorios
    fingerprint = create_residential_project_fingerprint(
        package.projeto,
        project_schema_version="1.0",
    )
    return RevisarProjetoResidencial().executar(
        pacote=package,
        fingerprint=fingerprint,
        ruleset=RESIDENTIAL_RULESET_MANIFEST,
        fontes=(
            NormativeSourceReference(
                identificacao="SRC-NBR5410-MVP",
                titulo="ABNT NBR 5410",
                edicao="2004, versão corrigida 2008",
                referencia_controlada="metadados internos controlados do MVP",
                status=NormativeSourceStatus.ADOTADA,
            ),
        ),
    )


def test_current_foundation_requires_human_review() -> None:
    gate = avaliar_gate_governanca_residencial(_review())

    assert gate.status == GovernanceGateStatus.REQUER_REVISAO_HUMANA
    assert gate.bloqueadas == 0
    assert gate.pendentes >= 1
    assert any(
        item.identificacao == "GATE-HUMAN-REVIEW"
        and item.status == GovernanceCheckStatus.PENDENTE
        for item in gate.verificacoes
    )


def test_high_not_met_finding_blocks_phase_24a() -> None:
    review = _review()
    changed_findings = tuple(
        (
            replace(
                item,
                status=NormativeFindingStatus.NAO_ATENDIDO,
                severidade=NormativeFindingSeverity.ALTA,
                dependencias_bloqueantes=(),
            )
            if item.identificacao == "FND-CAP-TUG-SEGREGATION"
            else item
        )
        for item in review.achados
    )
    changed_review = replace(review, achados=changed_findings)

    gate = avaliar_gate_governanca_residencial(changed_review)

    assert gate.status == GovernanceGateStatus.BLOQUEADO
    assert any(
        item.identificacao == "GATE-TECHNICAL-FINDINGS"
        and item.status == GovernanceCheckStatus.BLOQUEADO
        for item in gate.verificacoes
    )


def test_missing_report_evidence_blocks_traceability() -> None:
    review = _review()
    changed_findings = tuple(
        replace(
            item,
            evidencias=tuple(
                evidence
                for evidence in item.evidencias
                if evidence.referencia != "report:initial-package"
            ),
        )
        for item in review.achados
    )
    changed_review = replace(review, achados=changed_findings)

    gate = avaliar_gate_governanca_residencial(changed_review)

    assert gate.status == GovernanceGateStatus.BLOQUEADO
    assert any(
        item.identificacao == "GATE-ENGINE-LEDGER-REPORT"
        and item.status == GovernanceCheckStatus.BLOQUEADO
        for item in gate.verificacoes
    )


def test_fully_reviewed_approved_state_can_release_phase_24a() -> None:
    review = _review()
    approved_ruleset = replace(
        review.ruleset,
        status=RulesetStatus.APPROVED_FOR_USE,
    )
    approved_fingerprint = replace(
        review.fingerprint,
        ruleset=approved_ruleset,
    )
    approved_findings = tuple(
        replace(
            item,
            status=NormativeFindingStatus.ATENDIDO,
            estado_revisao=FindingReviewStatus.REVISADO_HUMANAMENTE,
            dependencias_bloqueantes=(),
        )
        for item in review.achados
    )
    approved_review = replace(
        review,
        ruleset=approved_ruleset,
        fingerprint=approved_fingerprint,
        achados=approved_findings,
    )

    gate = avaliar_gate_governanca_residencial(approved_review)

    assert gate.status == GovernanceGateStatus.LIBERADO
    assert gate.pendentes == 0
    assert gate.bloqueadas == 0
    assert gate.aprovadas == len(gate.verificacoes)
