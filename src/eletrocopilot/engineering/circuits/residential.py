"""Residential deterministic logical circuit division."""

from __future__ import annotations

from dataclasses import dataclass

from eletrocopilot.domain.entities import Ambiente, Carga, Projeto
from eletrocopilot.domain.enums import TipoCarga, TipoCircuito
from eletrocopilot.domain.value_objects import PotenciaVA, TensaoV
from eletrocopilot.engineering._ledger import applied_rule_from_reference
from eletrocopilot.engineering.exceptions import EngineeringCalculationError
from eletrocopilot.engineering.load_forecast import (
    EnvironmentLoadForecastResult,
    calcular_previsao_carga_projeto,
)
from eletrocopilot.engineering.memorial import (
    CalculationLedger,
    CalculationStep,
    Formula,
    LedgerValue,
)
from eletrocopilot.standards.nbr5410.residential import (
    RESIDENTIAL_CIRCUIT_DIVISION_POLICY,
    TUG_QUANTITY_POLICY,
    ResidentialCircuitDivisionPolicy,
)


@dataclass(frozen=True, slots=True)
class CircuitLoad:
    """Load item associated with a suggested logical circuit."""

    nome: str
    tipo: TipoCarga
    ambiente: Ambiente
    potencia_total: PotenciaVA
    quantidade: int
    origem: str
    carga_declarada: Carga | None = None


@dataclass(frozen=True, slots=True)
class SuggestedCircuit:
    """Suggested logical circuit without cable or protection sizing."""

    identificacao: str
    tipo: TipoCircuito
    ambientes: tuple[Ambiente, ...]
    cargas: tuple[CircuitLoad, ...]
    potencia_total: PotenciaVA
    justificativa_tecnica: str
    ledger: CalculationLedger
    tensao_v: TensaoV | None = None


@dataclass(frozen=True, slots=True)
class CircuitDivisionResult:
    """Result of residential logical circuit division."""

    projeto: Projeto
    previsoes_ambientes: tuple[EnvironmentLoadForecastResult, ...]
    circuitos: tuple[SuggestedCircuit, ...]
    ledger: CalculationLedger


def dividir_circuitos_residenciais(
    projeto: Projeto,
    *,
    policy: ResidentialCircuitDivisionPolicy = RESIDENTIAL_CIRCUIT_DIVISION_POLICY,
) -> CircuitDivisionResult:
    """Suggest logical residential circuits from forecast and declared loads."""

    _validate_project(projeto)
    _validate_supported_policy(policy)
    _validate_declared_loads(projeto)

    previsoes = calcular_previsao_carga_projeto(projeto).ambientes
    circuitos = (
        _build_lighting_circuit(previsoes, policy),
        *_build_tug_circuits(previsoes, policy),
        *_build_specific_load_circuits(projeto.ambientes, policy),
    )
    ledger = CalculationLedger(contexto=f"Divisao logica de circuitos - {projeto.nome}")
    for circuito in circuitos:
        ledger = ledger.with_step(_build_circuit_step(circuito, policy))

    ledger = ledger.with_step(_build_summary_step(circuitos, policy))

    return CircuitDivisionResult(
        projeto=projeto,
        previsoes_ambientes=previsoes,
        circuitos=circuitos,
        ledger=ledger,
    )


def _validate_project(projeto: Projeto) -> None:
    if not isinstance(projeto, Projeto):
        msg = "projeto deve ser uma instancia de Projeto."
        raise EngineeringCalculationError(msg)

    if not projeto.ambientes:
        msg = "projeto deve possuir ao menos um ambiente para divisao de circuitos."
        raise EngineeringCalculationError(msg)


def _validate_supported_policy(policy: ResidentialCircuitDivisionPolicy) -> None:
    if not isinstance(policy, ResidentialCircuitDivisionPolicy):
        msg = "policy deve ser uma instancia de ResidentialCircuitDivisionPolicy."
        raise EngineeringCalculationError(msg)

    if (
        not policy.group_lighting_in_single_circuit
        or not policy.separate_cooking_service_tug
        or not policy.one_specific_load_per_circuit
    ):
        msg = (
            "a politica suporta apenas iluminacao agrupada, TUG separadas entre "
            "ambientes gerais e o grupo cozinha/servico, e uma carga especifica "
            "por circuito."
        )
        raise EngineeringCalculationError(msg)


def _validate_declared_loads(projeto: Projeto) -> None:
    supported = {
        TipoCarga.ILUMINACAO,
        TipoCarga.TUG,
        TipoCarga.TUE,
        TipoCarga.EQUIPAMENTO_ESPECIFICO,
    }
    for ambiente in projeto.ambientes:
        for carga in ambiente.cargas:
            if carga.tipo not in supported:
                msg = (
                    "carga declarada possui tipo sem politica de circuito nesta "
                    f"fase: {carga.tipo.value}."
                )
                raise EngineeringCalculationError(msg)


def _build_lighting_circuit(
    previsoes: tuple[EnvironmentLoadForecastResult, ...],
    policy: ResidentialCircuitDivisionPolicy,
) -> SuggestedCircuit:
    cargas = [
        CircuitLoad(
            nome=f"Iluminacao minima - {previsao.ambiente.nome}",
            tipo=TipoCarga.ILUMINACAO,
            ambiente=previsao.ambiente,
            potencia_total=previsao.potencia_iluminacao,
            quantidade=1,
            origem="previsao_minima",
        )
        for previsao in previsoes
    ]
    cargas.extend(_declared_load_items(previsoes, target_type=TipoCarga.ILUMINACAO))

    return _build_circuit(
        identificacao="CIR-ILU-01",
        tipo=policy.lighting_circuit_type,
        cargas=tuple(cargas),
        justificativa_tecnica=(
            "Circuito lógico de iluminação separado dos circuitos de tomadas. "
            "Nesta fase, todos os ambientes ficam agrupados em um circuito "
            "inicial sem dimensionamento de corrente, cabo ou proteção."
        ),
        policy=policy,
    )


def _build_tug_circuits(
    previsoes: tuple[EnvironmentLoadForecastResult, ...],
    policy: ResidentialCircuitDivisionPolicy,
) -> tuple[SuggestedCircuit, ...]:
    cooking_service_types = TUG_QUANTITY_POLICY.cooking_service_types
    general_forecasts = tuple(
        previsao
        for previsao in previsoes
        if previsao.ambiente.tipo not in cooking_service_types
    )
    cooking_service_forecasts = tuple(
        previsao
        for previsao in previsoes
        if previsao.ambiente.tipo in cooking_service_types
    )

    circuits: list[SuggestedCircuit] = []
    if general_forecasts:
        circuits.append(
            _build_tug_circuit_for_group(
                general_forecasts,
                policy,
                identificacao="CIR-TUG-GER-01",
                justificativa_tecnica=(
                    "Circuito lógico preliminar de tomadas dos ambientes gerais, "
                    "separado do grupo funcional de cozinha e serviço. Ainda não "
                    "há verificação de corrente, "
                    "proteção, condutor ou queda de tensão."
                ),
            )
        )

    if cooking_service_forecasts:
        circuits.append(
            _build_tug_circuit_for_group(
                cooking_service_forecasts,
                policy,
                identificacao="CIR-TUG-CS-01",
                justificativa_tecnica=(
                    "Circuito lógico preliminar exclusivo para tomadas do grupo "
                    "funcional de cozinha e serviço, sem mistura com ambientes "
                    "gerais. Ainda não há verificação de corrente, "
                    "proteção, condutor, DR ou queda de tensão."
                ),
            )
        )

    return tuple(circuits)


def _build_tug_circuit_for_group(
    previsoes: tuple[EnvironmentLoadForecastResult, ...],
    policy: ResidentialCircuitDivisionPolicy,
    *,
    identificacao: str,
    justificativa_tecnica: str,
) -> SuggestedCircuit:
    cargas = [
        CircuitLoad(
            nome=(
                f"TUG prevista - {previsao.ambiente.nome}"
                if previsao.origem_quantidade_tug == "declarada"
                else f"TUG minima - {previsao.ambiente.nome}"
            ),
            tipo=TipoCarga.TUG,
            ambiente=previsao.ambiente,
            potencia_total=previsao.potencia_tug,
            quantidade=previsao.quantidade_tug,
            origem=(
                "pontos_declarados"
                if previsao.origem_quantidade_tug == "declarada"
                else "previsao_minima"
            ),
        )
        for previsao in previsoes
    ]
    cargas.extend(_declared_load_items(previsoes, target_type=TipoCarga.TUG))

    return _build_circuit(
        identificacao=identificacao,
        tipo=policy.tug_circuit_type,
        cargas=tuple(cargas),
        justificativa_tecnica=justificativa_tecnica,
        policy=policy,
    )


def _declared_load_items(
    previsoes: tuple[EnvironmentLoadForecastResult, ...],
    *,
    target_type: TipoCarga,
) -> list[CircuitLoad]:
    items: list[CircuitLoad] = []
    for previsao in previsoes:
        for carga in previsao.ambiente.cargas:
            if carga.tipo == target_type:
                items.append(
                    CircuitLoad(
                        nome=f"{carga.nome} - {previsao.ambiente.nome}",
                        tipo=carga.tipo,
                        ambiente=previsao.ambiente,
                        potencia_total=carga.potencia_total_va(),
                        quantidade=carga.quantidade,
                        origem="declarada",
                        carga_declarada=carga,
                    )
                )
    return items


def _build_specific_load_circuits(
    ambientes: list[Ambiente],
    policy: ResidentialCircuitDivisionPolicy,
) -> tuple[SuggestedCircuit, ...]:
    circuits: list[SuggestedCircuit] = []
    index = 1
    for ambiente in ambientes:
        for carga in ambiente.cargas:
            if carga.tipo not in {
                TipoCarga.TUE,
                TipoCarga.EQUIPAMENTO_ESPECIFICO,
            }:
                continue

            circuit_load = CircuitLoad(
                nome=f"{carga.nome} - {ambiente.nome}",
                tipo=carga.tipo,
                ambiente=ambiente,
                potencia_total=carga.potencia_total_va(),
                quantidade=carga.quantidade,
                origem="declarada",
                carga_declarada=carga,
            )
            circuits.append(
                _build_circuit(
                    identificacao=f"CIR-ESP-{index:02d}",
                    tipo=policy.specific_load_circuit_type,
                    cargas=(circuit_load,),
                    justificativa_tecnica=(
                        "Circuito lógico próprio para carga de uso específico "
                        "ou equipamento específico declarado. A Fase 4 não "
                        "verifica corrente, cabo, proteção ou queda de tensão."
                    ),
                    policy=policy,
                )
            )
            index += 1

    return tuple(circuits)


def _build_circuit(
    *,
    identificacao: str,
    tipo: TipoCircuito,
    cargas: tuple[CircuitLoad, ...],
    justificativa_tecnica: str,
    policy: ResidentialCircuitDivisionPolicy,
) -> SuggestedCircuit:
    potencia_total = _sum_load_powers(cargas)
    circuito = SuggestedCircuit(
        identificacao=identificacao,
        tipo=tipo,
        ambientes=_unique_environments(cargas),
        cargas=cargas,
        potencia_total=potencia_total,
        justificativa_tecnica=justificativa_tecnica,
        ledger=CalculationLedger(contexto=f"Circuito sugerido - {identificacao}"),
        tensao_v=None,
    )
    return SuggestedCircuit(
        identificacao=circuito.identificacao,
        tipo=circuito.tipo,
        ambientes=circuito.ambientes,
        cargas=circuito.cargas,
        potencia_total=circuito.potencia_total,
        justificativa_tecnica=circuito.justificativa_tecnica,
        ledger=circuito.ledger.with_step(_build_circuit_step(circuito, policy)),
        tensao_v=circuito.tensao_v,
    )


def _sum_load_powers(cargas: tuple[CircuitLoad, ...]) -> PotenciaVA:
    total = cargas[0].potencia_total.valor
    for carga in cargas[1:]:
        total += carga.potencia_total.valor
    return PotenciaVA(total)


def _unique_environments(cargas: tuple[CircuitLoad, ...]) -> tuple[Ambiente, ...]:
    environments: list[Ambiente] = []
    for carga in cargas:
        if not any(item.id == carga.ambiente.id for item in environments):
            environments.append(carga.ambiente)
    return tuple(environments)


def _build_circuit_step(
    circuito: SuggestedCircuit,
    policy: ResidentialCircuitDivisionPolicy,
) -> CalculationStep:
    return CalculationStep(
        titulo=f"Circuito sugerido {circuito.identificacao}",
        entradas=(
            LedgerValue(nome="identificacao do circuito", valor=circuito.identificacao),
            LedgerValue(nome="tipo do circuito", valor=circuito.tipo.value),
            LedgerValue(
                nome="ambientes atendidos",
                valor=", ".join(ambiente.nome for ambiente in circuito.ambientes),
            ),
            LedgerValue.from_integer("quantidade de cargas", len(circuito.cargas)),
            *_load_power_inputs(circuito.cargas),
        ),
        formula=Formula(
            expressao="P_circuito = soma(P_carga_i)",
            variaveis=("P_carga_i",),
        ),
        regras_aplicadas=(
            applied_rule_from_reference(
                policy.reference,
                justificativa=circuito.justificativa_tecnica,
            ),
        ),
        resultado=LedgerValue.from_quantity(
            "potencia total do circuito",
            circuito.potencia_total,
        ),
        justificativa_tecnica=circuito.justificativa_tecnica,
    )


def _load_power_inputs(cargas: tuple[CircuitLoad, ...]) -> tuple[LedgerValue, ...]:
    return tuple(
        LedgerValue.from_quantity(
            f"potencia total associada - {carga.nome}",
            carga.potencia_total,
            descricao=f"origem={carga.origem}; quantidade={carga.quantidade}",
        )
        for carga in cargas
    )


def _build_summary_step(
    circuitos: tuple[SuggestedCircuit, ...],
    policy: ResidentialCircuitDivisionPolicy,
) -> CalculationStep:
    return CalculationStep(
        titulo="Resumo da divisao logica de circuitos",
        entradas=(
            LedgerValue.from_integer("quantidade de circuitos", len(circuitos)),
            *_circuit_power_inputs(circuitos),
        ),
        formula=Formula(
            expressao="P_circuitos_total = soma(P_circuito_i)",
            variaveis=("P_circuito_i",),
        ),
        regras_aplicadas=(applied_rule_from_reference(policy.reference),),
        resultado=LedgerValue.from_quantity(
            "potencia total organizada em circuitos",
            _sum_circuit_powers(circuitos),
        ),
        justificativa_tecnica=(
            "Resumo da organização lógica dos circuitos sugeridos. Esta etapa "
            "não dimensiona condutores, dispositivos de proteção ou queda de "
            "tensão."
        ),
    )


def _circuit_power_inputs(
    circuitos: tuple[SuggestedCircuit, ...],
) -> tuple[LedgerValue, ...]:
    return tuple(
        LedgerValue.from_quantity(
            f"potencia total - {circuito.identificacao}",
            circuito.potencia_total,
        )
        for circuito in circuitos
    )


def _sum_circuit_powers(circuitos: tuple[SuggestedCircuit, ...]) -> PotenciaVA:
    total = circuitos[0].potencia_total.valor
    for circuito in circuitos[1:]:
        total += circuito.potencia_total.valor
    return PotenciaVA(total)
