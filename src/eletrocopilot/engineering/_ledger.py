"""Internal helpers for calculation ledger integration."""

from __future__ import annotations

from eletrocopilot.engineering.memorial import AppliedRule
from eletrocopilot.standards.nbr5410.references import StandardReference


def applied_rule_from_reference(
    reference: StandardReference,
    *,
    justificativa: str | None = None,
) -> AppliedRule:
    """Convert a standard reference to a ledger applied rule."""

    return AppliedRule(
        codigo=reference.codigo,
        fonte=reference.fonte,
        titulo=reference.titulo,
        versao=reference.versao,
        edicao_fonte=reference.edicao_fonte,
        justificativa=justificativa or reference.nota,
    )
