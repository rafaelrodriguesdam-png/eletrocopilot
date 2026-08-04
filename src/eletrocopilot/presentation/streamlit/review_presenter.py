"""Read-only presenter models for the residential normative review."""

from __future__ import annotations

from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass

from eletrocopilot.engineering.review import (
    BlockingDependency,
    NormativeAssumption,
    NormativeEvidence,
    NormativeFinding,
    NormativeSourceReference,
    ResidentialProjectReview,
)

REVIEW_ALL_STATUSES = "todos"
REVIEW_ALL_SEVERITIES = "todas"
REVIEW_STATUS_FILTER_OPTIONS = (
    REVIEW_ALL_STATUSES,
    "atendido",
    "nao_atendido",
    "pendente",
    "bloqueado",
    "nao_aplicavel",
)
REVIEW_SEVERITY_FILTER_OPTIONS = (
    REVIEW_ALL_SEVERITIES,
    "informativa",
    "baixa",
    "media",
    "alta",
    "bloqueadora",
)

_STATUS_LABELS = {
    "atendido": "Atendido",
    "nao_atendido": "Não atendido",
    "pendente": "Pendente",
    "bloqueado": "Bloqueado",
    "nao_aplicavel": "Não aplicável",
}
_SEVERITY_LABELS = {
    "informativa": "Informativa",
    "baixa": "Baixa",
    "media": "Média",
    "alta": "Alta",
    "bloqueadora": "Bloqueadora",
}
_REVIEW_STATUS_LABELS = {
    "pending_human_review": "Pendente de revisão humana",
    "in_review": "Em revisão",
    "human_reviewed": "Revisado humanamente",
}
_TARGET_TYPE_LABELS = {
    "projeto": "Projeto",
    "ambiente": "Ambiente",
    "circuito": "Circuito",
    "carga": "Carga",
    "ruleset": "Ruleset",
    "relatorio": "Relatório",
    "sistema": "Sistema",
}
_SOURCE_STATUS_LABELS = {
    "adotada": "Adotada",
    "pendente_revisao": "Pendente de revisão",
    "historica": "Histórica",
    "futura": "Futura",
    "fora_escopo": "Fora do escopo",
}
_EVIDENCE_KIND_LABELS = {
    "entrada": "Entrada",
    "resultado_motor": "Resultado do motor",
    "ledger": "Calculation Ledger",
    "bloqueio": "Bloqueio",
    "ruleset": "Ruleset",
    "fingerprint": "Fingerprint",
    "relatorio": "Relatório",
}
_DEPENDENCY_KIND_LABELS = {
    "dado": "Dado",
    "fonte": "Fonte",
    "capacidade": "Capacidade",
    "parametrizacao": "Parametrização",
    "revisao_humana": "Revisão humana",
}
_RULESET_STATUS_LABELS = {
    "draft": "Rascunho (DRAFT)",
    "approved_for_use": "Aprovado para uso",
    "retired": "Retirado",
}


@dataclass(frozen=True, slots=True)
class StreamlitReviewSourceView:
    identificacao: str
    titulo: str
    edicao: str
    referencia_controlada: str
    status: str
    status_rotulo: str


@dataclass(frozen=True, slots=True)
class StreamlitReviewEvidenceView:
    identificacao: str
    tipo: str
    tipo_rotulo: str
    descricao: str
    referencia: str
    sha256_digest: str | None


@dataclass(frozen=True, slots=True)
class StreamlitReviewAssumptionView:
    identificacao: str
    descricao: str


@dataclass(frozen=True, slots=True)
class StreamlitReviewDependencyView:
    identificacao: str
    tipo: str
    tipo_rotulo: str
    descricao: str


@dataclass(frozen=True, slots=True)
class StreamlitReviewFindingView:
    identificacao: str
    capacidade_id: str
    titulo: str
    descricao: str
    status: str
    status_rotulo: str
    severidade: str
    severidade_rotulo: str
    estado_revisao: str
    estado_revisao_rotulo: str
    alvo_tipo: str
    alvo_tipo_rotulo: str
    alvo_identificacao: str
    alvo_rotulo: str | None
    fontes: tuple[StreamlitReviewSourceView, ...]
    evidencias: tuple[StreamlitReviewEvidenceView, ...]
    hipoteses: tuple[StreamlitReviewAssumptionView, ...]
    dependencias_bloqueantes: tuple[StreamlitReviewDependencyView, ...]


@dataclass(frozen=True, slots=True)
class StreamlitReviewSummary:
    total: int
    atendidos: int
    nao_atendidos: int
    pendentes: int
    bloqueados: int
    nao_aplicaveis: int


@dataclass(frozen=True, slots=True)
class StreamlitReviewView:
    review_schema_version: str
    identificacao_tecnica_projeto: str
    nome_projeto: str
    ruleset_id: str
    ruleset_version: str
    ruleset_status: str
    ruleset_status_rotulo: str
    ruleset_hash_algorithm: str
    ruleset_content_hash: str
    fingerprint_schema_version: str
    fingerprint_algorithm: str
    fingerprint_digest: str
    fontes: tuple[StreamlitReviewSourceView, ...]
    achados: tuple[StreamlitReviewFindingView, ...]
    resumo: StreamlitReviewSummary


def build_streamlit_review_view(
    review: ResidentialProjectReview,
) -> StreamlitReviewView:
    """Convert a deterministic review into presentation-only DTOs."""

    if not isinstance(review, ResidentialProjectReview):
        raise TypeError("review deve ser ResidentialProjectReview.")

    sources = tuple(_source_view(source) for source in review.fontes)
    findings = tuple(_finding_view(finding) for finding in review.achados)
    counts = Counter(finding.status for finding in findings)
    ruleset_status = review.ruleset.status.value

    return StreamlitReviewView(
        review_schema_version=review.review_schema_version,
        identificacao_tecnica_projeto=review.identificacao_tecnica_projeto,
        nome_projeto=review.nome_projeto,
        ruleset_id=review.ruleset.ruleset_id,
        ruleset_version=review.ruleset.ruleset_version,
        ruleset_status=ruleset_status,
        ruleset_status_rotulo=_label(ruleset_status, _RULESET_STATUS_LABELS),
        ruleset_hash_algorithm=review.ruleset.content_hash_algorithm,
        ruleset_content_hash=review.ruleset.content_hash,
        fingerprint_schema_version=review.fingerprint.fingerprint_schema_version,
        fingerprint_algorithm=review.fingerprint.fingerprint_algorithm,
        fingerprint_digest=review.fingerprint.fingerprint_digest,
        fontes=sources,
        achados=findings,
        resumo=StreamlitReviewSummary(
            total=len(findings),
            atendidos=counts["atendido"],
            nao_atendidos=counts["nao_atendido"],
            pendentes=counts["pendente"],
            bloqueados=counts["bloqueado"],
            nao_aplicaveis=counts["nao_aplicavel"],
        ),
    )


def filter_streamlit_review_findings(
    findings: Sequence[StreamlitReviewFindingView],
    *,
    status: str = REVIEW_ALL_STATUSES,
    severidade: str = REVIEW_ALL_SEVERITIES,
) -> tuple[StreamlitReviewFindingView, ...]:
    """Filter already-presented findings without executing engineering rules."""

    if status not in REVIEW_STATUS_FILTER_OPTIONS:
        raise ValueError("filtro de status inválido.")
    if severidade not in REVIEW_SEVERITY_FILTER_OPTIONS:
        raise ValueError("filtro de severidade inválido.")

    return tuple(
        finding
        for finding in findings
        if (status == REVIEW_ALL_STATUSES or finding.status == status)
        and (severidade == REVIEW_ALL_SEVERITIES or finding.severidade == severidade)
    )


def build_streamlit_review_table_rows(
    findings: Sequence[StreamlitReviewFindingView],
) -> list[dict[str, str]]:
    """Build the summarized table shown by Streamlit."""

    return [
        {
            "Achado": finding.titulo,
            "Estado": finding.status_rotulo,
            "Severidade": finding.severidade_rotulo,
            "Alvo": finding.alvo_rotulo or finding.alvo_identificacao,
            "Revisão humana": finding.estado_revisao_rotulo,
        }
        for finding in findings
    ]


def format_review_status_filter(value: str) -> str:
    if value == REVIEW_ALL_STATUSES:
        return "Todos os estados"
    return _label(value, _STATUS_LABELS)


def format_review_severity_filter(value: str) -> str:
    if value == REVIEW_ALL_SEVERITIES:
        return "Todas as severidades"
    return _label(value, _SEVERITY_LABELS)


def _finding_view(finding: NormativeFinding) -> StreamlitReviewFindingView:
    return StreamlitReviewFindingView(
        identificacao=finding.identificacao,
        capacidade_id=finding.capacidade_id,
        titulo=finding.titulo,
        descricao=finding.descricao,
        status=finding.status.value,
        status_rotulo=_label(finding.status.value, _STATUS_LABELS),
        severidade=finding.severidade.value,
        severidade_rotulo=_label(finding.severidade.value, _SEVERITY_LABELS),
        estado_revisao=finding.estado_revisao.value,
        estado_revisao_rotulo=_label(
            finding.estado_revisao.value,
            _REVIEW_STATUS_LABELS,
        ),
        alvo_tipo=finding.alvo.tipo.value,
        alvo_tipo_rotulo=_label(finding.alvo.tipo.value, _TARGET_TYPE_LABELS),
        alvo_identificacao=finding.alvo.identificacao,
        alvo_rotulo=finding.alvo.rotulo,
        fontes=tuple(_source_view(source) for source in finding.fontes),
        evidencias=tuple(_evidence_view(item) for item in finding.evidencias),
        hipoteses=tuple(_assumption_view(item) for item in finding.hipoteses),
        dependencias_bloqueantes=tuple(
            _dependency_view(item) for item in finding.dependencias_bloqueantes
        ),
    )


def _source_view(source: NormativeSourceReference) -> StreamlitReviewSourceView:
    return StreamlitReviewSourceView(
        identificacao=source.identificacao,
        titulo=source.titulo,
        edicao=source.edicao,
        referencia_controlada=source.referencia_controlada,
        status=source.status.value,
        status_rotulo=_label(source.status.value, _SOURCE_STATUS_LABELS),
    )


def _evidence_view(evidence: NormativeEvidence) -> StreamlitReviewEvidenceView:
    return StreamlitReviewEvidenceView(
        identificacao=evidence.identificacao,
        tipo=evidence.tipo.value,
        tipo_rotulo=_label(evidence.tipo.value, _EVIDENCE_KIND_LABELS),
        descricao=evidence.descricao,
        referencia=evidence.referencia,
        sha256_digest=evidence.sha256_digest,
    )


def _assumption_view(
    assumption: NormativeAssumption,
) -> StreamlitReviewAssumptionView:
    return StreamlitReviewAssumptionView(
        identificacao=assumption.identificacao,
        descricao=assumption.descricao,
    )


def _dependency_view(
    dependency: BlockingDependency,
) -> StreamlitReviewDependencyView:
    return StreamlitReviewDependencyView(
        identificacao=dependency.identificacao,
        tipo=dependency.tipo.value,
        tipo_rotulo=_label(dependency.tipo.value, _DEPENDENCY_KIND_LABELS),
        descricao=dependency.descricao,
    )


def _label(value: str, labels: dict[str, str]) -> str:
    return labels.get(value, value.replace("_", " ").capitalize())


__all__ = [
    "REVIEW_ALL_SEVERITIES",
    "REVIEW_ALL_STATUSES",
    "REVIEW_SEVERITY_FILTER_OPTIONS",
    "REVIEW_STATUS_FILTER_OPTIONS",
    "StreamlitReviewAssumptionView",
    "StreamlitReviewDependencyView",
    "StreamlitReviewEvidenceView",
    "StreamlitReviewFindingView",
    "StreamlitReviewSourceView",
    "StreamlitReviewSummary",
    "StreamlitReviewView",
    "build_streamlit_review_table_rows",
    "build_streamlit_review_view",
    "filter_streamlit_review_findings",
    "format_review_severity_filter",
    "format_review_status_filter",
]
