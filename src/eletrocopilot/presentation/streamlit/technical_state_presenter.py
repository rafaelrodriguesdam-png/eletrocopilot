"""Read-only, non-normative presentation of the post-24C technical state."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from eletrocopilot.engineering.provenance.residential_connections import (
    ResidentialConnectionPlanFreshness,
)
from eletrocopilot.engineering.review.technical_state import (
    ResidentialPost24CTechnicalState,
)

_FRESHNESS_LABELS = {
    ResidentialConnectionPlanFreshness.NAO_DEFINIDO.value: "Não definido",
    ResidentialConnectionPlanFreshness.ATUALIZADO.value: "Atualizado",
    ResidentialConnectionPlanFreshness.DESATUALIZADO.value: "Desatualizado",
}


@dataclass(frozen=True, slots=True)
class StreamlitPost24CTechnicalStateView:
    """Immutable non-normative view of current post-24C technical facts."""

    schema_version: str
    project_name: str
    has_supply_system: bool
    supply_status_label: str
    phases_label: str
    neutral_label: str
    phase_neutral_voltage_label: str
    phase_phase_voltage_label: str
    circuit_count: int
    associated_circuit_count: int
    without_association_count: int
    current_circuit_ids: tuple[str, ...]
    associated_circuit_ids: tuple[str, ...]
    circuits_without_association: tuple[str, ...]
    has_plan: bool
    plan_freshness: str | None
    plan_freshness_label: str
    has_current_result: bool
    current_result_status_label: str
    calculated_current_count: int
    pending_current_count: int
    calculated_current_circuit_ids: tuple[str, ...]
    pending_current_circuit_ids: tuple[str, ...]
    fingerprint_digest: str
    connection_plan_digest: str | None
    state_digest: str
    calculation_fingerprint_matches: bool | None
    connection_plan_digest_matches: bool | None
    state_digest_matches: bool | None


def build_streamlit_post_24c_technical_state_view(
    state: ResidentialPost24CTechnicalState,
) -> StreamlitPost24CTechnicalStateView:
    """Convert the technical read model without applying normative rules."""

    if not isinstance(state, ResidentialPost24CTechnicalState):
        raise TypeError("state deve ser ResidentialPost24CTechnicalState.")

    supply = state.current_supply_system
    freshness = state.reproducible_freshness
    return StreamlitPost24CTechnicalStateView(
        schema_version=state.schema_version,
        project_name=state.project_name,
        has_supply_system=supply is not None,
        supply_status_label="Declarado" if supply is not None else "Não declarado",
        phases_label=(
            ", ".join(_phase_label(phase.value) for phase in supply.fases_disponiveis)
            if supply is not None
            else "Não disponível"
        ),
        neutral_label=(
            "Disponível"
            if supply is not None and supply.neutro_disponivel
            else "Não disponível"
        ),
        phase_neutral_voltage_label=(
            _format_voltage(supply.tensao_fase_neutro_v)
            if supply is not None
            else "Não disponível"
        ),
        phase_phase_voltage_label=(
            _format_voltage(supply.tensao_fase_fase_v)
            if supply is not None
            else "Não disponível"
        ),
        circuit_count=len(state.current_circuit_ids),
        associated_circuit_count=len(state.associated_circuit_ids),
        without_association_count=len(state.circuits_without_association),
        current_circuit_ids=state.current_circuit_ids,
        associated_circuit_ids=state.associated_circuit_ids,
        circuits_without_association=state.circuits_without_association,
        has_plan=state.current_plan is not None,
        plan_freshness=(
            state.plan_freshness.value if state.plan_freshness is not None else None
        ),
        plan_freshness_label=_freshness_label(state.plan_freshness),
        has_current_result=state.has_current_result,
        current_result_status_label=_current_result_label(state),
        calculated_current_count=len(state.calculated_current_circuit_ids),
        pending_current_count=len(state.pending_current_circuit_ids),
        calculated_current_circuit_ids=state.calculated_current_circuit_ids,
        pending_current_circuit_ids=state.pending_current_circuit_ids,
        fingerprint_digest=state.current_fingerprint.fingerprint_digest,
        connection_plan_digest=state.current_reproducible_state.connection_plan_digest,
        state_digest=state.current_reproducible_state.state_digest,
        calculation_fingerprint_matches=(
            freshness.calculation_fingerprint_matches if freshness else None
        ),
        connection_plan_digest_matches=(
            freshness.connection_plan_digest_matches if freshness else None
        ),
        state_digest_matches=freshness.state_digest_matches if freshness else None,
    )


def _freshness_label(value: ResidentialConnectionPlanFreshness | None) -> str:
    return _FRESHNESS_LABELS[value.value] if value is not None else "Não avaliável"


def _current_result_label(state: ResidentialPost24CTechnicalState) -> str:
    if not state.has_current_result:
        return "Sem resultado conforme ligação"
    freshness = state.reproducible_freshness
    if freshness is None:
        return "Resultado disponível — frescor não avaliável"
    if freshness.state_digest_matches:
        return "Compatível com o estado atual"
    return "Resultado não corresponde integralmente ao estado atual"


def _phase_label(value: str) -> str:
    return value.replace("_", " ").capitalize()


def _format_voltage(value: object) -> str:
    if value is None:
        return "Não disponível"
    voltage = getattr(value, "valor", value)
    if isinstance(voltage, Decimal):
        return f"{voltage.normalize()} V"
    return f"{voltage} V"


__all__ = [
    "StreamlitPost24CTechnicalStateView",
    "build_streamlit_post_24c_technical_state_view",
]
