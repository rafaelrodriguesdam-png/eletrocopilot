"""Bind voltage-drop estimates to current circuits and an explicit manual plan."""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass
from decimal import ROUND_HALF_EVEN, Context, Decimal, localcontext
from enum import StrEnum

from eletrocopilot.domain.value_objects import ComprimentoM
from eletrocopilot.engineering.circuits import (
    CircuitDivisionResult,
    PlanoLigacoesCircuitos,
    dividir_circuitos_residenciais,
    plano_ligacoes_esta_atualizado,
)
from eletrocopilot.engineering.circuits.connections import (
    criar_assinatura_composicao_circuito,
)
from eletrocopilot.engineering.currents import (
    CircuitCurrentResult,
    calcular_corrente_circuito_por_ligacao,
)
from eletrocopilot.engineering.exceptions import EngineeringCalculationError
from eletrocopilot.engineering.provenance.canonical import canonical_sha256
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
from eletrocopilot.engineering.voltage_drop.residential import (
    FORMULA_SOURCE,
    MODEL_VERSION,
    DeclaredVoltageDropLimit,
    VoltageDropCableParameters,
    VoltageDropHypothesis,
    VoltageDropInput,
    VoltageDropResult,
    VoltageDropStatus,
    _decimal,
    _text,
    calcular_queda_tensao,
)

PLAN_IDENTITY_VERSION = "1.0"


@dataclass(frozen=True, slots=True)
class CircuitVoltageDropDeclaration:
    """Complete declared segment, bound to one circuit composition."""

    identificacao_circuito: str
    assinatura_composicao: str
    comprimento: ComprimentoM
    parametros: VoltageDropCableParameters
    cos_phi: Decimal
    hipotese: VoltageDropHypothesis
    justificativa_modelo: str
    limite: DeclaredVoltageDropLimit | None = None

    def __post_init__(self) -> None:
        for name in ("identificacao_circuito", "justificativa_modelo"):
            object.__setattr__(self, name, _text(getattr(self, name), name))
        if not isinstance(self.assinatura_composicao, str) or not re.fullmatch(
            r"[0-9a-f]{64}", self.assinatura_composicao
        ):
            raise EngineeringCalculationError("assinatura de composicao invalida.")
        if not isinstance(self.comprimento, ComprimentoM):
            raise EngineeringCalculationError("comprimento deve ser ComprimentoM.")
        _decimal(self.comprimento.valor, "comprimento", positive=True)
        if not isinstance(self.parametros, VoltageDropCableParameters):
            raise EngineeringCalculationError("parametros de cabo invalidos.")
        _decimal(self.cos_phi, "cos_phi", positive=True)
        if self.cos_phi > 1:
            raise EngineeringCalculationError("cos_phi deve ser menor ou igual a um.")
        if not isinstance(self.hipotese, VoltageDropHypothesis):
            raise EngineeringCalculationError("hipotese suportada obrigatoria.")
        if self.limite is not None and not isinstance(
            self.limite, DeclaredVoltageDropLimit
        ):
            raise EngineeringCalculationError("limite declarado invalido.")


class CircuitVoltageDropState(StrEnum):
    """Operational availability, distinct from comparison with a declared limit."""

    CALCULADO = "calculado"
    PENDENTE = "pendente_dados"
    REVISAR = "requer_revisao"
    FORA_APLICABILIDADE = "fora_da_aplicabilidade"


@dataclass(frozen=True, slots=True)
class CircuitVoltageDropOutcome:
    identificacao_circuito: str
    estado: CircuitVoltageDropState
    motivo: str
    corrente: CircuitCurrentResult | None = None
    resultado: VoltageDropResult | None = None


@dataclass(frozen=True, slots=True)
class CircuitVoltageDropPlanResult:
    identidade: str
    estado_base: ResidentialReproducibleState
    circuitos: tuple[CircuitVoltageDropOutcome, ...]
    declaracoes_orfas: tuple[str, ...]


def avaliar_queda_tensao_circuitos(
    divisao: CircuitDivisionResult,
    *,
    plano: PlanoLigacoesCircuitos | None,
    calculation_fingerprint: CalculationFingerprint,
    declaracoes: tuple[CircuitVoltageDropDeclaration, ...],
) -> CircuitVoltageDropPlanResult:
    """Derive currents and voltage drop under one isolated decimal context."""
    with localcontext(Context(prec=28, rounding=ROUND_HALF_EVEN)):
        return _evaluate(
            divisao,
            plano=plano,
            calculation_fingerprint=calculation_fingerprint,
            declaracoes=declaracoes,
        )


def _evaluate(
    divisao: CircuitDivisionResult,
    *,
    plano: PlanoLigacoesCircuitos | None,
    calculation_fingerprint: CalculationFingerprint,
    declaracoes: tuple[CircuitVoltageDropDeclaration, ...],
) -> CircuitVoltageDropPlanResult:
    """Calculate eligible circuits without accepting cached/historical currents."""
    base, identity = _context(divisao, plano, calculation_fingerprint, declaracoes)
    supply = divisao.projeto.sistema_alimentacao
    declaration_by_id = {item.identificacao_circuito: item for item in declaracoes}
    associations = (
        {item.identificacao_circuito: item.ligacao for item in plano.associacoes}
        if plano is not None
        else {}
    )
    plan_stale = plano is not None and (
        supply is None
        or not plano_ligacoes_esta_atualizado(plano, divisao=divisao, sistema=supply)
    )
    outcomes: list[CircuitVoltageDropOutcome] = []
    for circuit in sorted(divisao.circuitos, key=lambda item: item.identificacao):
        identifier = circuit.identificacao
        declaration = declaration_by_id.get(identifier)
        connection = associations.get(identifier)
        if plan_stale:
            state, reason = CircuitVoltageDropState.REVISAR, "plano_desatualizado"
        elif supply is None:
            state, reason = (
                CircuitVoltageDropState.PENDENTE,
                "alimentacao_nao_declarada",
            )
        elif connection is None:
            state, reason = CircuitVoltageDropState.PENDENTE, "ligacao_nao_declarada"
        elif declaration is None:
            state, reason = (
                CircuitVoltageDropState.PENDENTE,
                "parametros_nao_declarados",
            )
        elif declaration.assinatura_composicao != criar_assinatura_composicao_circuito(
            circuit
        ):
            state, reason = CircuitVoltageDropState.REVISAR, "composicao_alterada"
        elif not (
            (len(connection.fases_utilizadas) == 1 and connection.neutro_utilizado)
            or (
                len(connection.fases_utilizadas) == 2
                and not connection.neutro_utilizado
            )
        ):
            state, reason = (
                CircuitVoltageDropState.FORA_APLICABILIDADE,
                "ligacao_nao_suportada",
            )
        else:
            try:
                current = calcular_corrente_circuito_por_ligacao(
                    circuit, ligacao=connection, sistema=supply
                )
                result = calcular_queda_tensao(
                    VoltageDropInput(
                        identificacao_circuito=identifier,
                        ligacao=connection,
                        corrente=current.corrente,
                        tensao=current.tensao,
                        comprimento=declaration.comprimento,
                        parametros=declaration.parametros,
                        cos_phi=declaration.cos_phi,
                        hipotese=declaration.hipotese,
                        justificativa_modelo=declaration.justificativa_modelo,
                        limite=declaration.limite,
                    )
                )
            except EngineeringCalculationError as exc:
                state, reason = (
                    CircuitVoltageDropState.REVISAR,
                    f"dados_incompativeis: {exc}",
                )
            else:
                outside = result.estado is VoltageDropStatus.FORA_APLICABILIDADE
                outcomes.append(
                    CircuitVoltageDropOutcome(
                        identifier,
                        (
                            CircuitVoltageDropState.FORA_APLICABILIDADE
                            if outside
                            else CircuitVoltageDropState.CALCULADO
                        ),
                        (
                            "estimativa_fora_aplicabilidade"
                            if outside
                            else "calculado_do_plano_atual"
                        ),
                        current,
                        result,
                    )
                )
                continue
        outcomes.append(CircuitVoltageDropOutcome(identifier, state, reason))
    identifiers = {item.identificacao for item in divisao.circuitos}
    orphans = tuple(sorted(set(declaration_by_id) - identifiers))
    return CircuitVoltageDropPlanResult(identity, base, tuple(outcomes), orphans)


def queda_tensao_circuitos_esta_atualizada(
    resultado: CircuitVoltageDropPlanResult,
    divisao: CircuitDivisionResult,
    *,
    plano: PlanoLigacoesCircuitos | None,
    calculation_fingerprint: CalculationFingerprint,
    declaracoes: tuple[CircuitVoltageDropDeclaration, ...],
) -> bool:
    """Compare context identities, never rerunning current or voltage-drop math."""
    if not isinstance(resultado, CircuitVoltageDropPlanResult):
        raise EngineeringCalculationError(
            "resultado deve ser CircuitVoltageDropPlanResult."
        )
    try:
        with localcontext(Context(prec=28, rounding=ROUND_HALF_EVEN)):
            _, identity = _context(divisao, plano, calculation_fingerprint, declaracoes)
    except (EngineeringCalculationError, ProvenanceValidationError):
        return False
    return resultado.identidade == identity


def _context(
    division: CircuitDivisionResult,
    plan: PlanoLigacoesCircuitos | None,
    fingerprint: CalculationFingerprint,
    declarations: tuple[CircuitVoltageDropDeclaration, ...],
) -> tuple[ResidentialReproducibleState, str]:
    if not isinstance(division, CircuitDivisionResult):
        raise EngineeringCalculationError("divisao deve ser CircuitDivisionResult.")
    if plan is not None and not isinstance(plan, PlanoLigacoesCircuitos):
        raise EngineeringCalculationError("plano deve ser PlanoLigacoesCircuitos.")
    if not isinstance(fingerprint, CalculationFingerprint):
        raise ProvenanceValidationError("fingerprint deve ser CalculationFingerprint.")
    if not isinstance(declarations, tuple) or any(
        not isinstance(item, CircuitVoltageDropDeclaration) for item in declarations
    ):
        raise EngineeringCalculationError("declaracoes deve ser tupla de declaracoes.")
    ids = [item.identificacao_circuito for item in declarations]
    if len(set(ids)) != len(ids):
        raise EngineeringCalculationError("declaracoes duplicadas para um circuito.")
    rebuilt = create_residential_project_fingerprint(
        division.projeto,
        project_schema_version=fingerprint.project_schema_version,
        explicit_parameters=fingerprint.explicit_parameters,
    )
    if rebuilt.fingerprint_digest != fingerprint.fingerprint_digest:
        raise ProvenanceValidationError("fingerprint nao corresponde ao projeto atual.")
    actual_division = _division_payload(division)
    # Domain projects are mutable. Reject stale/tampered derived totals even when
    # a caller provides a newly generated fingerprint for an old division.
    expected = dividir_circuitos_residenciais(division.projeto)
    if actual_division != _division_payload(expected):
        raise EngineeringCalculationError("divisao nao corresponde ao projeto atual.")
    state = create_residential_reproducible_state(
        calculation_fingerprint=fingerprint, connection_plan=plan
    )
    payload = {
        "identity_version": PLAN_IDENTITY_VERSION,
        "model": MODEL_VERSION,
        "formula_source": FORMULA_SOURCE,
        "base_state": state.state_digest,
        "division": actual_division,
        "declarations": [
            _declaration_payload(item)
            for item in sorted(
                declarations, key=lambda item: item.identificacao_circuito
            )
        ],
    }
    return state, canonical_sha256(payload)


def _division_payload(division: CircuitDivisionResult) -> list[dict[str, object]]:
    return [
        {
            "circuit": item.identificacao,
            "composition": criar_assinatura_composicao_circuito(item),
            "power_va": item.potencia_total.valor,
            "voltage_v": item.tensao_v.valor if item.tensao_v is not None else None,
        }
        for item in sorted(division.circuitos, key=lambda item: item.identificacao)
    ]


def _declaration_payload(item: CircuitVoltageDropDeclaration) -> dict[str, object]:
    return {
        "circuit": item.identificacao_circuito,
        "composition": item.assinatura_composicao,
        "length_m": item.comprimento.valor,
        "cable": asdict(item.parametros),
        "cos_phi": item.cos_phi,
        "hypothesis": item.hipotese.value,
        "justification": item.justificativa_modelo,
        "limit": asdict(item.limite) if item.limite is not None else None,
    }
