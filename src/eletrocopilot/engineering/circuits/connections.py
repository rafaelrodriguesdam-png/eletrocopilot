"""Deterministic association of circuit connections to one circuit division."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from string import hexdigits

from eletrocopilot.domain.entities import (
    LigacaoCircuito,
    SistemaAlimentacao,
)
from eletrocopilot.domain.exceptions import DomainValidationError
from eletrocopilot.engineering.circuits.residential import (
    CircuitDivisionResult,
    CircuitLoad,
    SuggestedCircuit,
)
from eletrocopilot.engineering.exceptions import EngineeringCalculationError
from eletrocopilot.engineering.provenance.canonical import canonical_sha256

CIRCUIT_DIVISION_SIGNATURE_SCHEMA_VERSION = "1.0"
SUPPLY_SYSTEM_SIGNATURE_SCHEMA_VERSION = "1.0"


@dataclass(frozen=True, slots=True)
class AssociacaoLigacaoCircuito:
    """One explicit circuit identifier to structural connection association."""

    identificacao_circuito: str
    ligacao: LigacaoCircuito

    def __post_init__(self) -> None:
        if (
            not isinstance(self.identificacao_circuito, str)
            or not self.identificacao_circuito.strip()
        ):
            raise EngineeringCalculationError(
                "identificacao_circuito deve ser texto nao vazio."
            )

        if not isinstance(self.ligacao, LigacaoCircuito):
            raise EngineeringCalculationError(
                "ligacao deve ser uma instancia de LigacaoCircuito."
            )


@dataclass(frozen=True, slots=True)
class PlanoLigacoesCircuitos:
    """Connections bound to one exact division and supply-system state."""

    assinatura_divisao: str
    assinatura_alimentacao: str
    associacoes: tuple[AssociacaoLigacaoCircuito, ...]

    def __post_init__(self) -> None:
        _validate_sha256(
            self.assinatura_divisao,
            field="assinatura_divisao",
        )
        _validate_sha256(
            self.assinatura_alimentacao,
            field="assinatura_alimentacao",
        )

        if not isinstance(self.associacoes, tuple):
            raise EngineeringCalculationError("associacoes deve ser uma tupla.")

        if not self.associacoes:
            raise EngineeringCalculationError(
                "plano de ligacoes deve possuir ao menos uma associacao."
            )

        if any(
            not isinstance(item, AssociacaoLigacaoCircuito) for item in self.associacoes
        ):
            raise EngineeringCalculationError(
                "associacoes deve conter somente " "AssociacaoLigacaoCircuito."
            )

        identifiers = tuple(item.identificacao_circuito for item in self.associacoes)
        if len(set(identifiers)) != len(identifiers):
            raise EngineeringCalculationError(
                "um circuito nao pode possuir duas ligacoes no mesmo plano."
            )

        object.__setattr__(
            self,
            "associacoes",
            tuple(
                sorted(
                    self.associacoes,
                    key=lambda item: item.identificacao_circuito,
                )
            ),
        )


def criar_assinatura_divisao_circuitos(
    divisao: CircuitDivisionResult,
) -> str:
    """Hash the circuit identity and membership used by connection plans.

    Power, voltage, quantity and ledger data are deliberately excluded.
    Those values belong to calculation freshness, not to the identity of the
    circuit-to-connection association.
    """

    if not isinstance(divisao, CircuitDivisionResult):
        raise EngineeringCalculationError("divisao deve ser CircuitDivisionResult.")

    circuitos = sorted(
        divisao.circuitos,
        key=lambda circuito: circuito.identificacao,
    )

    payload: dict[str, object] = {
        "schema_version": (CIRCUIT_DIVISION_SIGNATURE_SCHEMA_VERSION),
        "circuits": [_circuit_payload(circuito) for circuito in circuitos],
    }
    return canonical_sha256(payload)


def criar_assinatura_composicao_circuito(circuito: SuggestedCircuit) -> str:
    """Identify a circuit and its members independently of other circuits."""
    return canonical_sha256(
        {
            "schema_version": 1,
            "circuit": _circuit_payload(circuito, include_quantity=True),
        }
    )


def criar_assinatura_sistema_alimentacao(
    sistema: SistemaAlimentacao,
) -> str:
    """Hash only supply topology relevant to circuit connections.

    Nominal voltages and data origin are intentionally excluded because they
    do not change which declared phases or neutral conductors a connection
    uses. Calculation freshness remains handled by the calculation
    fingerprint.
    """

    if not isinstance(sistema, SistemaAlimentacao):
        raise EngineeringCalculationError("sistema deve ser SistemaAlimentacao.")

    return canonical_sha256(
        {
            "schema_version": (SUPPLY_SYSTEM_SIGNATURE_SCHEMA_VERSION),
            "available_phases": [phase.value for phase in sistema.fases_disponiveis],
            "neutral_available": sistema.neutro_disponivel,
        }
    )


def criar_plano_ligacoes_circuitos(
    *,
    divisao: CircuitDivisionResult,
    sistema: SistemaAlimentacao,
    associacoes: Sequence[AssociacaoLigacaoCircuito],
) -> PlanoLigacoesCircuitos:
    """Build a partial or complete connection plan without selecting phases."""

    if not isinstance(divisao, CircuitDivisionResult):
        raise EngineeringCalculationError("divisao deve ser CircuitDivisionResult.")
    if not isinstance(sistema, SistemaAlimentacao):
        raise EngineeringCalculationError("sistema deve ser SistemaAlimentacao.")

    association_tuple = tuple(associacoes)

    division_ids = tuple(circuito.identificacao for circuito in divisao.circuitos)
    if len(set(division_ids)) != len(division_ids):
        raise EngineeringCalculationError(
            "divisao possui identificacoes de circuito duplicadas."
        )

    valid_ids = set(division_ids)

    for association in association_tuple:
        if not isinstance(
            association,
            AssociacaoLigacaoCircuito,
        ):
            raise EngineeringCalculationError(
                "associacoes deve conter somente " "AssociacaoLigacaoCircuito."
            )

        if association.identificacao_circuito not in valid_ids:
            raise EngineeringCalculationError(
                "ligacao referencia circuito inexistente na divisao: "
                f"{association.identificacao_circuito}."
            )

        try:
            association.ligacao.validar_no_sistema(sistema)
        except DomainValidationError as exc:
            raise EngineeringCalculationError(
                "ligacao incompativel com o sistema de alimentacao "
                f"para {association.identificacao_circuito}: {exc}"
            ) from exc

    return PlanoLigacoesCircuitos(
        assinatura_divisao=criar_assinatura_divisao_circuitos(divisao),
        assinatura_alimentacao=(criar_assinatura_sistema_alimentacao(sistema)),
        associacoes=association_tuple,
    )


def plano_ligacoes_esta_atualizado(
    plano: PlanoLigacoesCircuitos,
    *,
    divisao: CircuitDivisionResult,
    sistema: SistemaAlimentacao,
) -> bool:
    """Return whether a plan still belongs to the current division and supply.

    Matching persisted signatures are necessary but not sufficient. The
    associations are also revalidated against the current division and supply
    so externally persisted data cannot forge an apparently fresh plan.
    """

    if not isinstance(plano, PlanoLigacoesCircuitos):
        raise EngineeringCalculationError("plano deve ser PlanoLigacoesCircuitos.")

    current_division_signature = criar_assinatura_divisao_circuitos(divisao)
    current_supply_signature = criar_assinatura_sistema_alimentacao(sistema)

    if (
        plano.assinatura_divisao != current_division_signature
        or plano.assinatura_alimentacao != current_supply_signature
    ):
        return False

    try:
        criar_plano_ligacoes_circuitos(
            divisao=divisao,
            sistema=sistema,
            associacoes=plano.associacoes,
        )
    except EngineeringCalculationError:
        return False

    return True


def _circuit_payload(
    circuito: SuggestedCircuit,
    *,
    include_quantity: bool = False,
) -> dict[str, object]:
    loads = [
        _circuit_load_payload(load)
        | ({"quantity": load.quantidade} if include_quantity else {})
        for load in circuito.cargas
    ]

    loads.sort(
        key=canonical_sha256,
    )

    return {
        "identification": circuito.identificacao,
        "type": circuito.tipo.value,
        "loads": loads,
    }


def _circuit_load_payload(
    load: CircuitLoad,
) -> dict[str, object]:
    return {
        "name": load.nome,
        "type": load.tipo.value,
        "environment": {
            "name": load.ambiente.nome,
            "type": load.ambiente.tipo.value,
            "declared_outlet_points": load.ambiente.quantidade_pontos_tug_prevista,
            "analogy_justification": load.ambiente.justificativa_analogia,
        },
        "origin": load.origem,
    }


def _validate_sha256(
    value: str,
    *,
    field: str,
) -> None:
    if not isinstance(value, str):
        raise EngineeringCalculationError(f"{field} deve ser texto.")

    if len(value) != 64 or any(character not in hexdigits for character in value):
        raise EngineeringCalculationError(
            f"{field} deve ser um digest SHA-256 hexadecimal."
        )


__all__ = [
    "CIRCUIT_DIVISION_SIGNATURE_SCHEMA_VERSION",
    "SUPPLY_SYSTEM_SIGNATURE_SCHEMA_VERSION",
    "AssociacaoLigacaoCircuito",
    "PlanoLigacoesCircuitos",
    "criar_assinatura_divisao_circuitos",
    "criar_assinatura_sistema_alimentacao",
    "criar_plano_ligacoes_circuitos",
    "plano_ligacoes_esta_atualizado",
]
