"Persistence codec for structural residential circuit connection plans."

from __future__ import annotations

from typing import Annotated

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
)
from pydantic import (
    ValidationError as PydanticValidationError,
)

from eletrocopilot.domain.entities import LigacaoCircuito
from eletrocopilot.domain.enums import FaseAlimentacao
from eletrocopilot.domain.exceptions import DomainValidationError
from eletrocopilot.engineering.circuits import (
    AssociacaoLigacaoCircuito,
    PlanoLigacoesCircuitos,
)
from eletrocopilot.engineering.exceptions import EngineeringCalculationError

_JSON_MODEL_CONFIG = ConfigDict(extra="forbid", frozen=True)

JsonSha256 = Annotated[
    str,
    StringConstraints(
        min_length=64,
        max_length=64,
        pattern=r"^[0-9a-f]{64}$",
    ),
]

JsonCircuitIdentifier = Annotated[
    str,
    StringConstraints(
        min_length=1,
        max_length=120,
        pattern=r"^\S+$",
    ),
]


class CircuitConnectionPlanJsonError(ValueError):
    """Controlled failure while rebuilding a persisted connection plan."""


class JsonCircuitConnectionModel(BaseModel):
    """JSON representation of one explicit structural circuit connection."""

    model_config = _JSON_MODEL_CONFIG

    fases_utilizadas: Annotated[
        tuple[FaseAlimentacao, ...],
        Field(min_length=1, max_length=3),
    ]
    neutro_utilizado: bool

    def to_domain(self) -> LigacaoCircuito:
        """Rebuild the validated domain connection."""

        return LigacaoCircuito(
            fases_utilizadas=self.fases_utilizadas,
            neutro_utilizado=self.neutro_utilizado,
        )


class JsonCircuitConnectionAssociationModel(BaseModel):
    """JSON representation of one circuit-to-connection association."""

    model_config = _JSON_MODEL_CONFIG

    identificacao_circuito: JsonCircuitIdentifier
    ligacao: JsonCircuitConnectionModel

    def to_domain(self) -> AssociacaoLigacaoCircuito:
        """Rebuild the validated engineering association."""

        return AssociacaoLigacaoCircuito(
            identificacao_circuito=self.identificacao_circuito,
            ligacao=self.ligacao.to_domain(),
        )


class JsonCircuitConnectionPlanModel(BaseModel):
    """JSON representation of one deterministic connection plan."""

    model_config = _JSON_MODEL_CONFIG

    assinatura_divisao: JsonSha256
    assinatura_alimentacao: JsonSha256
    associacoes: Annotated[
        tuple[JsonCircuitConnectionAssociationModel, ...],
        Field(min_length=1),
    ]

    def to_domain(self) -> PlanoLigacoesCircuitos:
        """Rebuild the structurally validated engineering plan."""

        return PlanoLigacoesCircuitos(
            assinatura_divisao=self.assinatura_divisao,
            assinatura_alimentacao=self.assinatura_alimentacao,
            associacoes=tuple(
                association.to_domain() for association in self.associacoes
            ),
        )


def build_circuit_connection_plan_json_data(
    plan: PlanoLigacoesCircuitos,
) -> dict[str, object]:
    """Serialize only the stable structural connection-plan contract."""

    if not isinstance(plan, PlanoLigacoesCircuitos):
        raise TypeError("plan deve ser PlanoLigacoesCircuitos.")

    return {
        "assinatura_divisao": plan.assinatura_divisao,
        "assinatura_alimentacao": plan.assinatura_alimentacao,
        "associacoes": [
            {
                "identificacao_circuito": association.identificacao_circuito,
                "ligacao": {
                    "fases_utilizadas": [
                        phase.value for phase in association.ligacao.fases_utilizadas
                    ],
                    "neutro_utilizado": association.ligacao.neutro_utilizado,
                },
            }
            for association in plan.associacoes
        ],
    }


def parse_circuit_connection_plan_json_data(
    data: object,
) -> PlanoLigacoesCircuitos:
    """Parse untrusted JSON-compatible data into a structural plan."""

    try:
        model = JsonCircuitConnectionPlanModel.model_validate(data)
    except PydanticValidationError as exc:
        raise CircuitConnectionPlanJsonError(
            "Plano de ligacoes persistido possui estrutura invalida."
        ) from exc

    try:
        return model.to_domain()
    except (DomainValidationError, EngineeringCalculationError) as exc:
        raise CircuitConnectionPlanJsonError(
            "Plano de ligacoes persistido viola o contrato estrutural."
        ) from exc


__all__ = [
    "CircuitConnectionPlanJsonError",
    "JsonCircuitConnectionAssociationModel",
    "JsonCircuitConnectionModel",
    "JsonCircuitConnectionPlanModel",
    "build_circuit_connection_plan_json_data",
    "parse_circuit_connection_plan_json_data",
]
