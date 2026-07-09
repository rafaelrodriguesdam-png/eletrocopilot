"""Residential apparent-current deterministic calculations."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from eletrocopilot.domain.enums import TipoCircuito
from eletrocopilot.domain.value_objects import CorrenteA, PotenciaVA, TensaoV
from eletrocopilot.engineering._ledger import applied_rule_from_reference
from eletrocopilot.engineering.circuits import CircuitDivisionResult, SuggestedCircuit
from eletrocopilot.engineering.exceptions import EngineeringCalculationError
from eletrocopilot.engineering.memorial import (
    CalculationLedger,
    CalculationStep,
    Formula,
    LedgerValue,
)
from eletrocopilot.standards.nbr5410.references import CIRCUIT_APPARENT_CURRENT


@dataclass(frozen=True, slots=True)
class CircuitVoltageResolution:
    """Voltage selected for a circuit current calculation."""

    tensao: TensaoV
    origem: str
    justificativa: str


@dataclass(frozen=True, slots=True)
class CircuitCurrentResult:
    """Apparent current result for one suggested logical circuit."""

    identificacao: str
    tipo: TipoCircuito
    potencia_total: PotenciaVA
    tensao: TensaoV
    corrente: CorrenteA
    origem_tensao: str
    ledger: CalculationLedger


@dataclass(frozen=True, slots=True)
class CircuitCurrentCalculationResult:
    """Apparent current results for a circuit division."""

    circuitos: tuple[CircuitCurrentResult, ...]
    ledger: CalculationLedger


def calcular_corrente_circuito(
    circuito: SuggestedCircuit,
    *,
    tensao_padrao_projeto: TensaoV | None = None,
) -> CircuitCurrentResult:
    """Calculate apparent current for one suggested logical circuit."""

    _validate_circuit(circuito)
    _validate_optional_voltage(tensao_padrao_projeto, "tensao_padrao_projeto")

    voltage = _resolve_circuit_voltage(
        circuito,
        tensao_padrao_projeto=tensao_padrao_projeto,
    )
    corrente = CorrenteA(circuito.potencia_total.valor / voltage.tensao.valor)
    ledger = CalculationLedger(contexto=f"Corrente aparente - {circuito.identificacao}")
    step = _build_current_step(circuito, voltage, corrente)

    return CircuitCurrentResult(
        identificacao=circuito.identificacao,
        tipo=circuito.tipo,
        potencia_total=circuito.potencia_total,
        tensao=voltage.tensao,
        corrente=corrente,
        origem_tensao=voltage.origem,
        ledger=ledger.with_step(step),
    )


def calcular_correntes_divisao_circuitos(
    divisao: CircuitDivisionResult,
) -> CircuitCurrentCalculationResult:
    """Calculate apparent current for every circuit in a division result."""

    if not isinstance(divisao, CircuitDivisionResult):
        msg = "divisao deve ser uma instancia de CircuitDivisionResult."
        raise EngineeringCalculationError(msg)

    if not divisao.circuitos:
        msg = "divisao deve possuir ao menos um circuito."
        raise EngineeringCalculationError(msg)

    results = tuple(
        calcular_corrente_circuito(
            circuito,
            tensao_padrao_projeto=divisao.projeto.tensao_padrao_v,
        )
        for circuito in divisao.circuitos
    )
    ledger = CalculationLedger(
        contexto=f"Correntes aparentes dos circuitos - {divisao.projeto.nome}"
    )
    for result in results:
        ledger = ledger.with_step(result.ledger.passos[0])

    return CircuitCurrentCalculationResult(circuitos=results, ledger=ledger)


def _validate_circuit(circuito: SuggestedCircuit) -> None:
    if not isinstance(circuito, SuggestedCircuit):
        msg = "circuito deve ser uma instancia de SuggestedCircuit."
        raise EngineeringCalculationError(msg)

    _validate_optional_voltage(circuito.tensao_v, "tensao do circuito")


def _validate_optional_voltage(value: object, field_name: str) -> None:
    if value is not None and not isinstance(value, TensaoV):
        msg = f"{field_name} deve ser uma instancia de TensaoV."
        raise EngineeringCalculationError(msg)


def _resolve_circuit_voltage(
    circuito: SuggestedCircuit,
    *,
    tensao_padrao_projeto: TensaoV | None,
) -> CircuitVoltageResolution:
    if circuito.tensao_v is not None:
        return CircuitVoltageResolution(
            tensao=circuito.tensao_v,
            origem="circuito",
            justificativa="Usada tensao informada diretamente no circuito.",
        )

    load_voltage = _resolve_voltage_from_loads(circuito)
    if load_voltage is not None:
        return CircuitVoltageResolution(
            tensao=load_voltage,
            origem="cargas_associadas",
            justificativa=("Usada tensao declarada nas cargas associadas ao circuito."),
        )

    if tensao_padrao_projeto is not None:
        return CircuitVoltageResolution(
            tensao=tensao_padrao_projeto,
            origem="projeto",
            justificativa="Usada tensao padrao declarada no projeto.",
        )

    msg = (
        "tensao insuficiente para calcular corrente do circuito "
        f"{circuito.identificacao}."
    )
    raise EngineeringCalculationError(msg)


def _resolve_voltage_from_loads(circuito: SuggestedCircuit) -> TensaoV | None:
    voltages = tuple(
        carga.carga_declarada.tensao_v
        for carga in circuito.cargas
        if carga.carga_declarada is not None
        and carga.carga_declarada.tensao_v is not None
    )
    if not voltages:
        return None

    voltage_values: set[Decimal] = {voltage.valor for voltage in voltages}
    if len(voltage_values) > 1:
        msg = (
            "circuito possui tensoes declaradas divergentes nas cargas "
            f"associadas: {circuito.identificacao}."
        )
        raise EngineeringCalculationError(msg)

    return voltages[0]


def _build_current_step(
    circuito: SuggestedCircuit,
    voltage: CircuitVoltageResolution,
    corrente: CorrenteA,
) -> CalculationStep:
    return CalculationStep(
        titulo=f"Corrente aparente do circuito {circuito.identificacao}",
        entradas=(
            LedgerValue(nome="identificacao do circuito", valor=circuito.identificacao),
            LedgerValue(nome="tipo do circuito", valor=circuito.tipo.value),
            LedgerValue.from_quantity(
                "potencia total do circuito",
                circuito.potencia_total,
            ),
            LedgerValue.from_quantity("tensao usada", voltage.tensao),
            LedgerValue(nome="origem da tensao", valor=voltage.origem),
            LedgerValue(
                nome="substituicao",
                valor=(
                    f"I = {circuito.potencia_total.valor} VA / "
                    f"{voltage.tensao.valor} V"
                ),
            ),
        ),
        formula=Formula(
            expressao="I = S / U",
            variaveis=("I", "S", "U"),
            descricao=(
                "Corrente aparente calculada pela divisao da potencia "
                "aparente pela tensao nominal."
            ),
        ),
        regras_aplicadas=(
            applied_rule_from_reference(
                CIRCUIT_APPARENT_CURRENT,
                justificativa=voltage.justificativa,
            ),
        ),
        resultado=LedgerValue.from_quantity("corrente aparente", corrente),
        justificativa_tecnica=(
            "A corrente aparente foi calculada a partir da potencia total do "
            "circuito e da tensao nominal disponivel. Esta etapa nao seleciona "
            "protecoes ou condutores."
        ),
    )
