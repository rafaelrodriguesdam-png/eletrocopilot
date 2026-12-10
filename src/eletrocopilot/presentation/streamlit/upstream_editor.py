"""Pure state transitions for the external upstream drop editor."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from eletrocopilot.domain.numeric_safety import coerce_safe_decimal
from eletrocopilot.engineering.circuits import (
    CircuitDivisionResult,
    PlanoLigacoesCircuitos,
)
from eletrocopilot.engineering.voltage_drop.upstream import (
    UpstreamVoltageDropDeclaration,
    UpstreamVoltageDropSource,
    construir_contexto_queda_montante,
    validar_salvamento_queda_montante,
)
from eletrocopilot.presentation.streamlit.upstream_inputs import (
    validate_upstream_inputs,
)


def save_upstream_input(
    values: tuple[UpstreamVoltageDropDeclaration, ...],
    division: CircuitDivisionResult,
    *,
    plan: PlanoLigacoesCircuitos | None,
    identifier: str,
    reviewed_signature: str,
    confirmed: bool,
    drop_text: str,
    origin: str,
    destination: str,
    source_type: UpstreamVoltageDropSource | None,
    source: str,
    revision: str,
    date_text: str,
    justification: str,
) -> tuple[UpstreamVoltageDropDeclaration, ...]:
    """Return a validated replacement without mutating previously saved values."""
    validate_upstream_inputs(values)
    if confirmed is not True:
        raise ValueError("Confirme explicitamente o contexto antes de salvar.")
    context = construir_contexto_queda_montante(
        division, plano=plan, identificacao_circuito=identifier
    )
    if reviewed_signature != context.assinatura_contexto:
        raise ValueError("Contexto alterado; revise e confirme novamente.")
    if source_type is None:
        raise ValueError("Selecione o tipo de informação.")
    if not isinstance(drop_text, str):
        raise ValueError("Informe a queda a montante em volts.")
    drop: Decimal = coerce_safe_decimal(drop_text.strip().replace(",", "."))
    reference_date = date.fromisoformat(date_text.strip())
    if reference_date.isoformat() != date_text.strip():
        raise ValueError("Use uma data de calendário no formato AAAA-MM-DD.")
    declaration = UpstreamVoltageDropDeclaration(
        context,
        drop,
        origin,
        destination,
        source_type,
        source,
        revision,
        reference_date,
        justification,
    )
    validated = validar_salvamento_queda_montante(
        declaration,
        division,
        plano=plan,
        contexto_revisado=confirmed,
        assinatura_revisada=reviewed_signature,
    )
    updated = tuple(
        sorted(
            (
                *(
                    item
                    for item in values
                    if item.contexto.identificacao_circuito != identifier
                ),
                validated,
            ),
            key=lambda item: item.contexto.identificacao_circuito,
        )
    )
    validate_upstream_inputs(updated)
    return updated


def remove_upstream_input(
    values: tuple[UpstreamVoltageDropDeclaration, ...], identifier: str
) -> tuple[UpstreamVoltageDropDeclaration, ...]:
    """Remove only the explicitly selected declaration, including an orphan."""
    validate_upstream_inputs(values)
    return tuple(
        item for item in values if item.contexto.identificacao_circuito != identifier
    )
