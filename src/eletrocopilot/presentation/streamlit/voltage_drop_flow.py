"""Adapt saved inputs to engineering; never reuse historical current results."""

from __future__ import annotations

from dataclasses import dataclass, replace

from eletrocopilot.engineering.circuits import PlanoLigacoesCircuitos
from eletrocopilot.engineering.circuits.connections import (
    criar_assinatura_composicao_circuito,
)
from eletrocopilot.engineering.provenance.residential import (
    create_residential_project_fingerprint,
)
from eletrocopilot.engineering.voltage_drop.connections import (
    CircuitVoltageDropDeclaration,
    CircuitVoltageDropOutcome,
    CircuitVoltageDropPlanResult,
    CircuitVoltageDropState,
    avaliar_queda_tensao_circuitos,
)
from eletrocopilot.presentation.streamlit.flow import (
    StreamlitCircuitLengthInput,
    StreamlitFlowResult,
)
from eletrocopilot.presentation.streamlit.voltage_drop_inputs import (
    StreamlitVoltageDropParametersInput,
)


@dataclass(frozen=True, slots=True)
class StreamlitVoltageDropEvaluation:
    """Ephemeral evaluation, including records requiring input review."""

    motor: CircuitVoltageDropPlanResult
    circuitos: tuple[CircuitVoltageDropOutcome, ...]
    parametros_orfaos: tuple[str, ...]


def evaluate_streamlit_voltage_drop(
    result: StreamlitFlowResult,
    plan: PlanoLigacoesCircuitos | None,
    lengths: tuple[StreamlitCircuitLengthInput, ...],
    settings: tuple[StreamlitVoltageDropParametersInput, ...],
) -> StreamlitVoltageDropEvaluation:
    """Reevaluate on every render; results are neither cached nor persisted.

    Both independently persisted composition signatures must match before
    combining route and settings. Missing/stale records never become defaults.
    The caller must first guard the freshness of the residential flow result.
    """
    routes = {item.identificacao_circuito: item for item in lengths}
    parameters = {item.identificacao_circuito: item for item in settings}
    if len(routes) != len(lengths) or len(parameters) != len(settings):
        raise ValueError("Entradas duplicadas para um circuito.")
    declarations = []
    blocked: dict[str, tuple[CircuitVoltageDropState, str]] = {}
    for circuit in result.divisao_circuitos.circuitos:
        identifier = circuit.identificacao
        signature = criar_assinatura_composicao_circuito(circuit)
        route, item = routes.get(identifier), parameters.get(identifier)
        if (route is not None and route.assinatura_composicao != signature) or (
            item is not None and item.assinatura_composicao != signature
        ):
            blocked[identifier] = (
                CircuitVoltageDropState.REVISAR,
                "percurso_ou_parametros_desatualizados",
            )
        elif route is None:
            blocked[identifier] = (
                CircuitVoltageDropState.PENDENTE,
                "percurso_nao_declarado",
            )
        elif item is None:
            blocked[identifier] = (
                CircuitVoltageDropState.PENDENTE,
                "parametros_nao_declarados",
            )
        else:
            declarations.append(
                CircuitVoltageDropDeclaration(
                    identifier,
                    signature,
                    route.comprimento_m,
                    item.parametros,
                    item.cos_phi,
                    item.hipotese,
                    item.justificativa_modelo,
                    item.limite,
                )
            )
    motor = avaliar_queda_tensao_circuitos(
        result.divisao_circuitos,
        plano=plan,
        calculation_fingerprint=create_residential_project_fingerprint(
            result.projeto, project_schema_version="1.0"
        ),
        declaracoes=tuple(declarations),
    )
    outcomes = []
    for outcome in motor.circuitos:
        # Preserve more fundamental engine blocks, e.g. an obsolete plan.
        if (
            outcome.motivo == "parametros_nao_declarados"
            and outcome.identificacao_circuito in blocked
        ):
            state, reason = blocked[outcome.identificacao_circuito]
            outcome = replace(outcome, estado=state, motivo=reason)
        outcomes.append(outcome)
    identifiers = {item.identificacao for item in result.divisao_circuitos.circuitos}
    return StreamlitVoltageDropEvaluation(
        motor, tuple(outcomes), tuple(sorted(parameters.keys() - identifiers))
    )
