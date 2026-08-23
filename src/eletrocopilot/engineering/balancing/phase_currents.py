"""Aggregate already calculated circuit currents by declared supply phase."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, localcontext

from eletrocopilot.domain.entities import LigacaoCircuito, SistemaAlimentacao
from eletrocopilot.domain.enums import FaseAlimentacao
from eletrocopilot.domain.exceptions import DomainValidationError
from eletrocopilot.domain.value_objects import CorrenteA
from eletrocopilot.engineering.circuits.connections import (
    PlanoLigacoesCircuitos,
    plano_ligacoes_esta_atualizado,
)
from eletrocopilot.engineering.circuits.residential import CircuitDivisionResult
from eletrocopilot.engineering.currents.connection_plan import (
    CircuitConnectionPlanCurrentResult,
)
from eletrocopilot.engineering.currents.connection_voltage import (
    resolver_tensao_ligacao_circuito,
)
from eletrocopilot.engineering.currents.residential import CircuitCurrentResult
from eletrocopilot.engineering.exceptions import EngineeringCalculationError
from eletrocopilot.engineering.memorial import CalculationLedger


@dataclass(frozen=True, slots=True)
class PhaseCurrent:
    """Current carried by one declared supply phase."""

    fase: FaseAlimentacao
    corrente: CorrenteA


@dataclass(frozen=True, slots=True)
class PhaseCurrentAggregationResult:
    """Descriptive phase currents and circuits still without a connection."""

    fases: tuple[PhaseCurrent, ...]
    circuitos_pendentes: tuple[str, ...]
    ledger: CalculationLedger


def agregar_correntes_por_fase(
    divisao: CircuitDivisionResult,
    *,
    plano: PlanoLigacoesCircuitos,
    sistema: SistemaAlimentacao,
    resultado_correntes: CircuitConnectionPlanCurrentResult,
) -> PhaseCurrentAggregationResult:
    """Aggregate current results according to an explicit connection plan."""

    _validate_types(divisao, plano, sistema, resultado_correntes)
    if not plano_ligacoes_esta_atualizado(
        plano,
        divisao=divisao,
        sistema=sistema,
    ):
        raise EngineeringCalculationError("plano de ligacoes desatualizado.")

    division_circuits_by_id = {
        circuito.identificacao: circuito for circuito in divisao.circuitos
    }
    division_ids = tuple(circuito.identificacao for circuito in divisao.circuitos)
    if len(set(division_ids)) != len(division_ids):
        raise EngineeringCalculationError(
            "divisao possui identificacoes de circuito duplicadas."
        )

    association_ids = tuple(
        associacao.identificacao_circuito for associacao in plano.associacoes
    )
    if len(set(association_ids)) != len(association_ids):
        raise EngineeringCalculationError(
            "plano possui identificacoes de circuito duplicadas."
        )
    valid_ids = set(division_ids)
    if not set(association_ids).issubset(valid_ids):
        raise EngineeringCalculationError(
            "plano referencia circuito inexistente na divisao."
        )

    for associacao in plano.associacoes:
        try:
            associacao.ligacao.validar_no_sistema(sistema)
        except DomainValidationError as exc:
            raise EngineeringCalculationError(
                "ligacao incompativel com o sistema de alimentacao "
                f"para {associacao.identificacao_circuito}: {exc}"
            ) from exc
        _validate_supported_connection(associacao.ligacao)

    calculated = resultado_correntes.circuitos
    pending = resultado_correntes.circuitos_pendentes
    if not isinstance(calculated, tuple) or not isinstance(pending, tuple):
        raise EngineeringCalculationError(
            "resultado de corrente deve conter tuplas de circuitos e pendentes."
        )

    calculated_ids = tuple(_result_identifier(item) for item in calculated)
    if any(not isinstance(identifier, str) or not identifier for identifier in pending):
        raise EngineeringCalculationError(
            "identificacoes pendentes devem ser textos nao vazios."
        )
    if len(set(calculated_ids)) != len(calculated_ids):
        raise EngineeringCalculationError(
            "resultado de corrente possui identificacoes calculadas duplicadas."
        )
    if len(set(pending)) != len(pending):
        raise EngineeringCalculationError(
            "resultado de corrente possui identificacoes pendentes duplicadas."
        )
    if set(calculated_ids) & set(pending):
        raise EngineeringCalculationError(
            "resultado de corrente possui circuito calculado e pendente."
        )

    association_id_set = set(association_ids)
    expected_calculated = tuple(
        identifier for identifier in division_ids if identifier in association_id_set
    )
    expected_pending = tuple(
        identifier
        for identifier in division_ids
        if identifier not in association_id_set
    )
    if calculated_ids != expected_calculated:
        raise EngineeringCalculationError(
            "circuitos calculados nao correspondem exatamente ao plano ou "
            "nao seguem a ordem da divisao."
        )
    if pending != expected_pending:
        raise EngineeringCalculationError(
            "circuitos pendentes nao correspondem exatamente a divisao."
        )

    result_by_id: dict[str, CircuitCurrentResult] = {}
    for item in calculated:
        if not isinstance(item, CircuitCurrentResult):
            raise EngineeringCalculationError(
                "itens calculados devem ser CircuitCurrentResult."
            )
        if not isinstance(item.corrente, CorrenteA):
            raise EngineeringCalculationError(
                f"corrente calculada invalida para {item.identificacao}."
            )
        result_by_id[item.identificacao] = item

    if set(result_by_id) != set(association_ids):
        raise EngineeringCalculationError(
            "alguma associacao do plano ficou sem resultado de corrente."
        )

    for associacao in plano.associacoes:
        circuit_result = result_by_id[associacao.identificacao_circuito]
        suggested_circuit = division_circuits_by_id[associacao.identificacao_circuito]

        if circuit_result.tipo != suggested_circuit.tipo:
            raise EngineeringCalculationError(
                "tipo do circuito incompativel no resultado para "
                f"{circuit_result.identificacao}."
            )
        if circuit_result.potencia_total != suggested_circuit.potencia_total:
            raise EngineeringCalculationError(
                "potencia do circuito incompativel no resultado para "
                f"{circuit_result.identificacao}."
            )
        if circuit_result.origem_tensao != "ligacao_sistema_alimentacao":
            raise EngineeringCalculationError(
                "origem de tensao invalida no resultado para "
                f"{circuit_result.identificacao}."
            )

        resolved_voltage = resolver_tensao_ligacao_circuito(
            ligacao=associacao.ligacao,
            sistema=sistema,
        )
        if circuit_result.tensao != resolved_voltage.tensao:
            raise EngineeringCalculationError(
                "tensao no resultado incompativel com a ligacao resolvida para "
                f"{circuit_result.identificacao}."
            )

    all_current_values = tuple(
        result_by_id[associacao.identificacao_circuito].corrente.valor
        for associacao in plano.associacoes
    )
    exact_prec = _calculate_aggregation_precision(all_current_values)

    totals = {fase: Decimal("0") for fase in sistema.fases_disponiveis}
    with localcontext() as context:
        context.prec = max(context.prec, exact_prec)
        for associacao in plano.associacoes:
            corrente = result_by_id[associacao.identificacao_circuito].corrente.valor
            for fase in associacao.ligacao.fases_utilizadas:
                totals[fase] += corrente

    fases = tuple(
        PhaseCurrent(fase=fase, corrente=CorrenteA(totals[fase]))
        for fase in _canonical_phases(sistema)
    )
    return PhaseCurrentAggregationResult(
        fases=fases,
        circuitos_pendentes=pending,
        ledger=CalculationLedger(contexto="Agregacao descritiva de correntes por fase"),
    )


def _validate_types(
    divisao: object,
    plano: object,
    sistema: object,
    resultado: object,
) -> None:
    expected = (
        (divisao, CircuitDivisionResult, "divisao"),
        (plano, PlanoLigacoesCircuitos, "plano"),
        (sistema, SistemaAlimentacao, "sistema"),
        (resultado, CircuitConnectionPlanCurrentResult, "resultado_correntes"),
    )
    for value, value_type, name in expected:
        if not isinstance(value, value_type):
            raise EngineeringCalculationError(f"{name} deve ser {value_type.__name__}.")


def _result_identifier(item: object) -> str:
    if not isinstance(item, CircuitCurrentResult):
        raise EngineeringCalculationError(
            "itens calculados devem ser CircuitCurrentResult."
        )
    if not isinstance(item.identificacao, str) or not item.identificacao:
        raise EngineeringCalculationError("identificacao de corrente invalida.")
    return item.identificacao


def _validate_supported_connection(ligacao: LigacaoCircuito) -> None:
    if len(ligacao.fases_utilizadas) == 3:
        raise EngineeringCalculationError(
            "agregacao de corrente trifasica ainda nao e suportada."
        )
    if len(ligacao.fases_utilizadas) > 1 and ligacao.neutro_utilizado:
        raise EngineeringCalculationError(
            "ligacao multifase com neutro nao e suportada nesta fase."
        )


def _canonical_phases(sistema: SistemaAlimentacao) -> tuple[FaseAlimentacao, ...]:
    return tuple(
        fase
        for fase in (
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_2,
            FaseAlimentacao.FASE_3,
        )
        if fase in sistema.fases_disponiveis
    )


def _finite_decimal_exponent(value: Decimal) -> int:
    exponent = value.as_tuple().exponent
    if not isinstance(exponent, int):
        raise EngineeringCalculationError("corrente deve possuir valor decimal finito.")
    return exponent


def _calculate_aggregation_precision(currents: tuple[Decimal, ...]) -> int:
    if not currents:
        return 28
    minimum_exponent = min(_finite_decimal_exponent(v) for v in currents)
    maximum_adjusted = max(v.adjusted() for v in currents)
    carry_digits = len(str(len(currents)))
    exact_precision = maximum_adjusted - minimum_exponent + carry_digits + 1
    return max(28, exact_precision)


__all__ = [
    "PhaseCurrent",
    "PhaseCurrentAggregationResult",
    "agregar_correntes_por_fase",
]
