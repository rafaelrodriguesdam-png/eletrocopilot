"""Read model técnico pós-24C, não normativo e sem alegação de conformidade.

Este módulo expõe somente um estado técnico de leitura atual do projeto
residencial após a Fase 24C. Ele não substitui a revisão normativa, não
seleciona condutores, não calcula corrente nova e não produz alegação de
conformidade com NBR 5410 ou qualquer outra regra oficial.
"""

from __future__ import annotations

from dataclasses import dataclass

from eletrocopilot.domain.entities import SistemaAlimentacao
from eletrocopilot.engineering.circuits.connections import PlanoLigacoesCircuitos
from eletrocopilot.engineering.circuits.residential import CircuitDivisionResult
from eletrocopilot.engineering.currents.connection_reproducible import (
    ResidentialConnectionPlanCurrentReproducibleResult,
)
from eletrocopilot.engineering.provenance.models import CalculationFingerprint
from eletrocopilot.engineering.provenance.residential import (
    create_residential_project_fingerprint,
)
from eletrocopilot.engineering.provenance.residential_connections import (
    ResidentialConnectionPlanFreshness,
    ResidentialReproducibleFreshness,
    ResidentialReproducibleState,
    create_residential_reproducible_state,
    determine_residential_connection_plan_freshness,
    determine_residential_reproducible_freshness,
)

POST_24C_TECHNICAL_STATE_SCHEMA_VERSION = "1.0"


class ResidentialPost24CTechnicalStateValidationError(ValueError):
    """Raised when the post-24C technical read model cannot be built."""


@dataclass(frozen=True, slots=True)
class ResidentialPost24CTechnicalState:
    """Immutable technical read model for the current post-24C project state."""

    schema_version: str
    project_name: str
    current_fingerprint: CalculationFingerprint
    current_supply_system: SistemaAlimentacao | None
    current_circuit_ids: tuple[str, ...]
    current_plan: PlanoLigacoesCircuitos | None
    plan_freshness: ResidentialConnectionPlanFreshness | None
    associated_circuit_ids: tuple[str, ...]
    circuits_without_association: tuple[str, ...]
    has_current_result: bool
    calculated_current_circuit_ids: tuple[str, ...]
    pending_current_circuit_ids: tuple[str, ...]
    current_reproducible_state: ResidentialReproducibleState
    reproducible_freshness: ResidentialReproducibleFreshness | None

    def __post_init__(self) -> None:
        if self.schema_version != POST_24C_TECHNICAL_STATE_SCHEMA_VERSION:
            raise ResidentialPost24CTechnicalStateValidationError(
                "schema_version deve corresponder a versao atual."
            )
        if not isinstance(self.project_name, str) or not self.project_name.strip():
            raise ResidentialPost24CTechnicalStateValidationError(
                "project_name deve ser texto nao vazio."
            )
        if not isinstance(self.current_fingerprint, CalculationFingerprint):
            raise ResidentialPost24CTechnicalStateValidationError(
                "current_fingerprint deve ser CalculationFingerprint."
            )
        if self.current_supply_system is not None and not isinstance(
            self.current_supply_system,
            SistemaAlimentacao,
        ):
            raise ResidentialPost24CTechnicalStateValidationError(
                "current_supply_system deve ser SistemaAlimentacao ou None."
            )
        if self.current_plan is not None and not isinstance(
            self.current_plan,
            PlanoLigacoesCircuitos,
        ):
            raise ResidentialPost24CTechnicalStateValidationError(
                "current_plan deve ser PlanoLigacoesCircuitos ou None."
            )
        if self.plan_freshness is not None and not isinstance(
            self.plan_freshness,
            ResidentialConnectionPlanFreshness,
        ):
            raise ResidentialPost24CTechnicalStateValidationError(
                "plan_freshness deve ser ResidentialConnectionPlanFreshness ou None."
            )
        if not isinstance(self.current_circuit_ids, tuple):
            raise ResidentialPost24CTechnicalStateValidationError(
                "current_circuit_ids deve ser uma tupla."
            )
        for field_name in (
            "associated_circuit_ids",
            "circuits_without_association",
            "calculated_current_circuit_ids",
            "pending_current_circuit_ids",
        ):
            value = getattr(self, field_name)
            if not isinstance(value, tuple):
                raise ResidentialPost24CTechnicalStateValidationError(
                    f"{field_name} deve ser uma tupla."
                )
        if type(self.has_current_result) is not bool:
            raise ResidentialPost24CTechnicalStateValidationError(
                "has_current_result deve ser bool."
            )
        if not isinstance(
            self.current_reproducible_state,
            ResidentialReproducibleState,
        ):
            raise ResidentialPost24CTechnicalStateValidationError(
                "current_reproducible_state deve ser " "ResidentialReproducibleState."
            )
        if self.reproducible_freshness is not None and not isinstance(
            self.reproducible_freshness,
            ResidentialReproducibleFreshness,
        ):
            raise ResidentialPost24CTechnicalStateValidationError(
                "reproducible_freshness deve ser "
                "ResidentialReproducibleFreshness ou None."
            )

        object.__setattr__(
            self,
            "current_circuit_ids",
            _freeze_string_tuple(self.current_circuit_ids, "current_circuit_ids"),
        )
        object.__setattr__(
            self,
            "associated_circuit_ids",
            _freeze_string_tuple(
                self.associated_circuit_ids,
                "associated_circuit_ids",
            ),
        )
        object.__setattr__(
            self,
            "circuits_without_association",
            _freeze_string_tuple(
                self.circuits_without_association,
                "circuits_without_association",
            ),
        )
        object.__setattr__(
            self,
            "calculated_current_circuit_ids",
            _freeze_string_tuple(
                self.calculated_current_circuit_ids,
                "calculated_current_circuit_ids",
            ),
        )
        object.__setattr__(
            self,
            "pending_current_circuit_ids",
            _freeze_string_tuple(
                self.pending_current_circuit_ids,
                "pending_current_circuit_ids",
            ),
        )

        expected_associated_ids = (
            tuple(
                association.identificacao_circuito
                for association in self.current_plan.associacoes
            )
            if self.current_plan is not None
            else ()
        )
        if self.associated_circuit_ids != expected_associated_ids:
            raise ResidentialPost24CTechnicalStateValidationError(
                "associated_circuit_ids deve corresponder ao plano atual."
            )

        associated_id_set = set(expected_associated_ids)
        expected_without_association = tuple(
            circuit_id
            for circuit_id in self.current_circuit_ids
            if circuit_id not in associated_id_set
        )
        if self.circuits_without_association != expected_without_association:
            raise ResidentialPost24CTechnicalStateValidationError(
                "circuits_without_association deve corresponder aos "
                "circuitos atuais sem associacao."
            )

        if self.current_plan is None:
            if self.plan_freshness != ResidentialConnectionPlanFreshness.NAO_DEFINIDO:
                raise ResidentialPost24CTechnicalStateValidationError(
                    "plano ausente exige freshness nao_definido."
                )
        elif self.current_supply_system is None:
            if self.plan_freshness is not None:
                raise ResidentialPost24CTechnicalStateValidationError(
                    "plano sem alimentacao atual nao pode possuir freshness."
                )
        elif self.plan_freshness is None:
            raise ResidentialPost24CTechnicalStateValidationError(
                "plano com alimentacao atual exige freshness avaliado."
            )

        if (
            self.current_reproducible_state.calculation_fingerprint
            != self.current_fingerprint
            or self.current_reproducible_state.connection_plan != self.current_plan
        ):
            raise ResidentialPost24CTechnicalStateValidationError(
                "current_reproducible_state deve corresponder ao "
                "fingerprint e plano atuais."
            )

        if not self.has_current_result and (
            self.calculated_current_circuit_ids
            or self.pending_current_circuit_ids
            or self.reproducible_freshness is not None
        ):
            raise ResidentialPost24CTechnicalStateValidationError(
                "estado sem resultado de corrente nao pode expor dados "
                "derivados de resultado."
            )


def construir_estado_tecnico_residencial_pos_24c(
    divisao: CircuitDivisionResult,
    *,
    calculation_fingerprint: CalculationFingerprint,
    plano: PlanoLigacoesCircuitos | None = None,
    resultado_correntes: (
        ResidentialConnectionPlanCurrentReproducibleResult | None
    ) = None,
) -> ResidentialPost24CTechnicalState:
    """Create the deterministic post-24C technical read model without recalculation."""

    if not isinstance(divisao, CircuitDivisionResult):
        raise ResidentialPost24CTechnicalStateValidationError(
            "divisao deve ser CircuitDivisionResult."
        )
    if not isinstance(calculation_fingerprint, CalculationFingerprint):
        raise ResidentialPost24CTechnicalStateValidationError(
            "calculation_fingerprint deve ser CalculationFingerprint."
        )
    if plano is not None and not isinstance(plano, PlanoLigacoesCircuitos):
        raise ResidentialPost24CTechnicalStateValidationError(
            "plano deve ser PlanoLigacoesCircuitos ou None."
        )
    if resultado_correntes is not None and not isinstance(
        resultado_correntes,
        ResidentialConnectionPlanCurrentReproducibleResult,
    ):
        raise ResidentialPost24CTechnicalStateValidationError(
            "resultado_correntes deve ser "
            "ResidentialConnectionPlanCurrentReproducibleResult ou None."
        )

    projeto = divisao.projeto
    rebuilt = create_residential_project_fingerprint(
        projeto,
        project_schema_version=calculation_fingerprint.project_schema_version,
        explicit_parameters=calculation_fingerprint.explicit_parameters,
    )
    if rebuilt.fingerprint_digest != calculation_fingerprint.fingerprint_digest:
        raise ResidentialPost24CTechnicalStateValidationError(
            "calculation_fingerprint nao corresponde ao projeto atual."
        )

    sistema = getattr(projeto, "sistema_alimentacao", None)
    if sistema is not None and not isinstance(sistema, SistemaAlimentacao):
        raise ResidentialPost24CTechnicalStateValidationError(
            "projeto.sistema_alimentacao deve ser SistemaAlimentacao ou None."
        )

    current_circuit_ids = tuple(
        circuito.identificacao for circuito in divisao.circuitos
    )
    if plano is None:
        plan_freshness: ResidentialConnectionPlanFreshness | None = (
            ResidentialConnectionPlanFreshness.NAO_DEFINIDO
        )
        associated_circuit_ids: tuple[str, ...] = ()
        circuits_without_association = current_circuit_ids
    else:
        associated_circuit_ids = tuple(
            association.identificacao_circuito for association in plano.associacoes
        )
        associated_id_set = set(associated_circuit_ids)
        circuits_without_association = tuple(
            circuit_id
            for circuit_id in current_circuit_ids
            if circuit_id not in associated_id_set
        )
        if sistema is None:
            plan_freshness = None
        else:
            plan_freshness = determine_residential_connection_plan_freshness(
                connection_plan=plano,
                division=divisao,
                supply_system=sistema,
            )

    current_reproducible_state = create_residential_reproducible_state(
        calculation_fingerprint=calculation_fingerprint,
        connection_plan=plano,
    )

    if resultado_correntes is None:
        has_current_result = False
        calculated_current_circuit_ids: tuple[str, ...] = ()
        pending_current_circuit_ids: tuple[str, ...] = ()
        reproducible_freshness = None
    else:
        has_current_result = True
        calculated_current_circuit_ids = tuple(
            item.identificacao for item in resultado_correntes.correntes.circuitos
        )
        pending_current_circuit_ids = tuple(
            resultado_correntes.correntes.circuitos_pendentes
        )
        reproducible_freshness = None
        if sistema is not None:
            reproducible_freshness = determine_residential_reproducible_freshness(
                generated_state=resultado_correntes.estado_reproduzivel,
                current_calculation_fingerprint=calculation_fingerprint,
                current_connection_plan=plano,
                current_division=divisao,
                current_supply_system=sistema,
            )

    return ResidentialPost24CTechnicalState(
        schema_version=POST_24C_TECHNICAL_STATE_SCHEMA_VERSION,
        project_name=projeto.nome,
        current_fingerprint=calculation_fingerprint,
        current_supply_system=sistema,
        current_circuit_ids=current_circuit_ids,
        current_plan=plano,
        plan_freshness=plan_freshness,
        associated_circuit_ids=associated_circuit_ids,
        circuits_without_association=circuits_without_association,
        has_current_result=has_current_result,
        calculated_current_circuit_ids=calculated_current_circuit_ids,
        pending_current_circuit_ids=pending_current_circuit_ids,
        current_reproducible_state=current_reproducible_state,
        reproducible_freshness=reproducible_freshness,
    )


def _freeze_string_tuple(value: object, field_name: str) -> tuple[str, ...]:
    if not isinstance(value, tuple):
        raise ResidentialPost24CTechnicalStateValidationError(
            f"{field_name} deve ser uma tupla de strings."
        )
    if any(not isinstance(item, str) for item in value):
        raise ResidentialPost24CTechnicalStateValidationError(
            f"{field_name} deve conter somente strings."
        )
    return tuple(value)


__all__ = [
    "POST_24C_TECHNICAL_STATE_SCHEMA_VERSION",
    "ResidentialPost24CTechnicalState",
    "ResidentialPost24CTechnicalStateValidationError",
    "construir_estado_tecnico_residencial_pos_24c",
]
