"""Read-only presenter for the residential governance gate."""

from __future__ import annotations

from dataclasses import dataclass

from eletrocopilot.engineering.review.governance import (
    GovernanceCheckStatus,
    GovernanceGateStatus,
    ResidentialGovernanceGate,
)

_GATE_STATUS_LABELS = {
    GovernanceGateStatus.LIBERADO.value: "Liberado",
    GovernanceGateStatus.REQUER_REVISAO_HUMANA.value: "Requer revisão humana",
    GovernanceGateStatus.BLOQUEADO.value: "Bloqueado",
}
_CHECK_STATUS_LABELS = {
    GovernanceCheckStatus.APROVADO.value: "Aprovado",
    GovernanceCheckStatus.PENDENTE.value: "Pendente",
    GovernanceCheckStatus.BLOQUEADO.value: "Bloqueado",
}


@dataclass(frozen=True, slots=True)
class StreamlitGovernanceCheckView:
    identificacao: str
    titulo: str
    descricao: str
    status: str
    status_rotulo: str
    referencias: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class StreamlitGovernanceGateView:
    gate_schema_version: str
    release_target: str
    status: str
    status_rotulo: str
    mensagem: str
    identificacao_tecnica_projeto: str
    ruleset_id: str
    ruleset_version: str
    ruleset_content_hash: str
    fingerprint_digest: str
    verificacoes: tuple[StreamlitGovernanceCheckView, ...]
    aprovadas: int
    pendentes: int
    bloqueadas: int


def build_streamlit_governance_gate_view(
    gate: ResidentialGovernanceGate,
) -> StreamlitGovernanceGateView:
    """Convert the gate to immutable presentation-only data."""

    if not isinstance(gate, ResidentialGovernanceGate):
        raise TypeError("gate deve ser ResidentialGovernanceGate.")

    checks = tuple(
        StreamlitGovernanceCheckView(
            identificacao=item.identificacao,
            titulo=item.titulo,
            descricao=item.descricao,
            status=item.status.value,
            status_rotulo=_CHECK_STATUS_LABELS[item.status.value],
            referencias=item.referencias,
        )
        for item in gate.verificacoes
    )
    status = gate.status.value

    return StreamlitGovernanceGateView(
        gate_schema_version=gate.gate_schema_version,
        release_target=gate.release_target,
        status=status,
        status_rotulo=_GATE_STATUS_LABELS[status],
        mensagem=_gate_message(gate.status),
        identificacao_tecnica_projeto=gate.identificacao_tecnica_projeto,
        ruleset_id=gate.ruleset_id,
        ruleset_version=gate.ruleset_version,
        ruleset_content_hash=gate.ruleset_content_hash,
        fingerprint_digest=gate.fingerprint_digest,
        verificacoes=checks,
        aprovadas=gate.aprovadas,
        pendentes=gate.pendentes,
        bloqueadas=gate.bloqueadas,
    )


def build_streamlit_governance_table_rows(
    checks: tuple[StreamlitGovernanceCheckView, ...],
) -> list[dict[str, str]]:
    """Build the concise governance table shown by Streamlit."""

    return [
        {
            "Verificação": item.titulo,
            "Estado": item.status_rotulo,
            "Descrição": item.descricao,
        }
        for item in checks
    ]


def _gate_message(status: GovernanceGateStatus) -> str:
    if status == GovernanceGateStatus.LIBERADO:
        return (
            "Neste checkpoint histórico, a fundação estava formalmente "
            "liberada para iniciar a Fase 24A, sem representar certificação "
            "normativa do projeto."
        )
    if status == GovernanceGateStatus.BLOQUEADO:
        return (
            "Neste checkpoint histórico, a Fase 24A não deveria começar "
            "enquanto existissem inconsistências bloqueantes no gate."
        )
    return (
        "Neste checkpoint histórico, a continuidade então planejada para a "
        "Fase 24A exigia revisão humana e acompanhamento do professor."
    )


__all__ = [
    "StreamlitGovernanceCheckView",
    "StreamlitGovernanceGateView",
    "build_streamlit_governance_gate_view",
    "build_streamlit_governance_table_rows",
]
