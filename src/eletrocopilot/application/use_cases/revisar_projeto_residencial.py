"""Application use case for deterministic residential project review."""

from __future__ import annotations

from eletrocopilot.engineering.provenance import (
    CalculationFingerprint,
    RulesetManifest,
)
from eletrocopilot.engineering.reports import InitialReportPackage
from eletrocopilot.engineering.review import (
    NormativeSourceReference,
    ResidentialProjectReview,
    ResidentialReviewContext,
    construir_revisao_projeto_residencial,
)


class RevisarProjetoResidencial:
    """Coordinate the central review without executing electrical calculations."""

    def executar(
        self,
        *,
        pacote: InitialReportPackage,
        fingerprint: CalculationFingerprint,
        ruleset: RulesetManifest,
        fontes: tuple[NormativeSourceReference, ...],
    ) -> ResidentialProjectReview:
        """Return a deterministic, immutable residential review."""

        contexto = ResidentialReviewContext(
            pacote=pacote,
            fingerprint=fingerprint,
            ruleset=ruleset,
            fontes=fontes,
        )
        return construir_revisao_projeto_residencial(contexto)


__all__ = ["RevisarProjetoResidencial"]
