"""Create reproducible connection-plan-based current results.

This module integrates the deterministic current results produced by the
connection plan (24C-3) into the residential reproducible state machinery
without changing provenance schema versions.
"""

from __future__ import annotations

from dataclasses import dataclass

from eletrocopilot.domain.entities import SistemaAlimentacao
from eletrocopilot.engineering.circuits.connections import (
    PlanoLigacoesCircuitos,
)
from eletrocopilot.engineering.circuits.residential import CircuitDivisionResult
from eletrocopilot.engineering.currents.connection_plan import (
    CircuitConnectionPlanCurrentResult,
    calcular_correntes_plano_ligacoes_circuitos,
)
from eletrocopilot.engineering.provenance.models import (
    CalculationFingerprint,
    ProvenanceValidationError,
)
from eletrocopilot.engineering.provenance.residential import (
    create_residential_project_fingerprint,
)
from eletrocopilot.engineering.provenance.residential_connections import (
    ResidentialReproducibleState,
    create_residential_reproducible_state,
)


@dataclass(frozen=True, slots=True)
class ResidentialConnectionPlanCurrentReproducibleResult:
    correntes: CircuitConnectionPlanCurrentResult
    estado_reproduzivel: ResidentialReproducibleState


def calcular_correntes_plano_ligacoes_reproduziveis(
    divisao: CircuitDivisionResult,
    *,
    plano: PlanoLigacoesCircuitos,
    calculation_fingerprint: CalculationFingerprint,
) -> ResidentialConnectionPlanCurrentReproducibleResult:
    """Build reproducible current result for an explicit connection plan.

    The function validates that the provided `calculation_fingerprint`
    actually corresponds to the `divisao.projeto` by reconstructing the
    fingerprint with the preserved `project_schema_version` and
    `explicit_parameters`. It then delegates to
    `calcular_correntes_plano_ligacoes_circuitos` using the project's
    explicit `SistemaAlimentacao` and finally composes a
    `ResidentialReproducibleState` with the connection plan.
    """

    # basic type validations
    if not isinstance(divisao, CircuitDivisionResult):
        raise ProvenanceValidationError("divisao deve ser CircuitDivisionResult.")
    if not isinstance(plano, PlanoLigacoesCircuitos):
        raise ProvenanceValidationError("plano deve ser PlanoLigacoesCircuitos.")
    if not isinstance(calculation_fingerprint, CalculationFingerprint):
        raise ProvenanceValidationError(
            "calculation_fingerprint deve ser CalculationFingerprint."
        )

    projeto = divisao.projeto

    # require explicit supply system on the project (no fallback)
    if getattr(projeto, "sistema_alimentacao", None) is None:
        raise ProvenanceValidationError(
            "projeto deve expor sistema_alimentacao explicitamente."
        )
    sistema = projeto.sistema_alimentacao
    if not isinstance(sistema, SistemaAlimentacao):
        raise ProvenanceValidationError(
            "projeto.sistema_alimentacao deve ser SistemaAlimentacao."
        )

    # rebuild fingerprint preserving schema version and explicit parameters
    rebuilt = create_residential_project_fingerprint(
        projeto,
        project_schema_version=calculation_fingerprint.project_schema_version,
        explicit_parameters=calculation_fingerprint.explicit_parameters,
    )

    if rebuilt.fingerprint_digest != calculation_fingerprint.fingerprint_digest:
        raise ProvenanceValidationError(
            "calculation_fingerprint nao corresponde ao projeto fornecido."
        )

    # delegate calculation to the connection-plan calculator using the
    # project's explicit supply. Any EngineeringCalculationError will naturally
    # propagate to the caller.
    correntes = calcular_correntes_plano_ligacoes_circuitos(
        divisao,
        plano=plano,
        sistema=sistema,
    )

    estado = create_residential_reproducible_state(
        calculation_fingerprint=calculation_fingerprint,
        connection_plan=plano,
    )

    return ResidentialConnectionPlanCurrentReproducibleResult(
        correntes=correntes, estado_reproduzivel=estado
    )


__all__ = [
    "ResidentialConnectionPlanCurrentReproducibleResult",
    "calcular_correntes_plano_ligacoes_reproduziveis",
]
