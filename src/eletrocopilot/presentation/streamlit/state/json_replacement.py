"""Transient JSON replacement decisions; never part of persisted project data."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from eletrocopilot.engineering.circuits import PlanoLigacoesCircuitos
from eletrocopilot.presentation.streamlit.flow import (
    StreamlitFlowResult,
    StreamlitProjectInput,
    StreamlitProjectInputSignature,
)
from eletrocopilot.presentation.streamlit.json_local import (
    StreamlitProjectJsonImportResult,
)

CANDIDATE_STATE_KEY = "eletrocopilot_streamlit_json_replacement_candidate"


@dataclass(frozen=True, slots=True)
class ReplacementContext:
    """Loss-prevention identity, separate from electrical calculation signatures."""

    project: StreamlitProjectInput
    plan: PlanoLigacoesCircuitos | None
    result: StreamlitFlowResult | None
    signature: StreamlitProjectInputSignature | None

    @property
    def has_work(self) -> bool:
        initial = StreamlitProjectInput(
            nome="Projeto residencial", tensao_padrao_v=Decimal("127"), ambientes=()
        )
        return (
            self.project != initial
            or self.plan is not None
            or self.result is not None
            or self.signature is not None
        )


@dataclass(frozen=True, slots=True)
class JsonReplacementCandidate:
    """Validated bundle bound to one upload, one context and unique UI controls."""

    bundle: StreamlitProjectJsonImportResult
    upload_identity: tuple[str, str]
    context: ReplacementContext
    token: str
