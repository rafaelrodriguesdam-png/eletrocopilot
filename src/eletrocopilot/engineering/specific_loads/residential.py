"""Residential specific-load deterministic aggregation."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from decimal import Decimal, localcontext

from eletrocopilot.domain.entities import Carga
from eletrocopilot.domain.enums import TipoCarga
from eletrocopilot.domain.value_objects import PotenciaVA
from eletrocopilot.engineering._ledger import applied_rule_from_reference
from eletrocopilot.engineering.exceptions import EngineeringCalculationError
from eletrocopilot.engineering.memorial import (
    CalculationLedger,
    CalculationStep,
    Formula,
    LedgerValue,
)
from eletrocopilot.standards.nbr5410.references import SPECIFIC_LOAD_TOTAL

SPECIFIC_LOAD_TYPES: frozenset[TipoCarga] = frozenset(
    {TipoCarga.TUE, TipoCarga.EQUIPAMENTO_ESPECIFICO}
)


@dataclass(frozen=True, slots=True)
class SpecificLoadPowerResult:
    """Declared total apparent power for residential specific loads."""

    cargas: tuple[Carga, ...]
    potencia_total: PotenciaVA
    ledger: CalculationLedger


def calcular_potencia_total_cargas_especificas(
    cargas: Iterable[Carga],
    *,
    ledger: CalculationLedger | None = None,
) -> SpecificLoadPowerResult:
    """Aggregate declared unit apparent powers for TUE/specific equipment."""

    cargas_especificas = _validate_specific_loads(cargas)
    calculation_ledger = ledger or CalculationLedger(
        contexto="Previsao de cargas especificas residenciais"
    )

    potencias_por_carga: list[tuple[Carga, PotenciaVA]] = []
    current_ledger = calculation_ledger
    for carga in cargas_especificas:
        potencia_carga = carga.potencia_total_va()
        potencias_por_carga.append((carga, potencia_carga))
        current_ledger = current_ledger.with_step(
            _build_specific_load_step(carga, potencia_carga)
        )

    potencia_total = _sum_power_values(tuple(power for _, power in potencias_por_carga))
    current_ledger = current_ledger.with_step(
        _build_total_specific_load_step(potencias_por_carga, potencia_total)
    )

    return SpecificLoadPowerResult(
        cargas=cargas_especificas,
        potencia_total=potencia_total,
        ledger=current_ledger,
    )


def _validate_specific_loads(cargas: Iterable[Carga]) -> tuple[Carga, ...]:
    try:
        carga_items = tuple(cargas)
    except TypeError as exc:
        msg = "cargas deve ser uma sequencia de Carga."
        raise EngineeringCalculationError(msg) from exc

    if not carga_items:
        msg = "ao menos uma carga especifica deve ser informada."
        raise EngineeringCalculationError(msg)

    for carga in carga_items:
        if not isinstance(carga, Carga):
            msg = "cargas deve conter apenas instancias de Carga."
            raise EngineeringCalculationError(msg)

        if carga.tipo not in SPECIFIC_LOAD_TYPES:
            msg = "cargas especificas devem usar tipo TUE ou " "EQUIPAMENTO_ESPECIFICO."
            raise EngineeringCalculationError(msg)

    return carga_items


def _sum_power_values(potencias: tuple[PotenciaVA, ...]) -> PotenciaVA:
    values = tuple(potencia.valor for potencia in potencias)
    minimum_exponent = min(_finite_decimal_exponent(value) for value in values)
    maximum_adjusted = max(value.adjusted() for value in values)
    carry_digits = len(str(len(values)))
    exact_precision = maximum_adjusted - minimum_exponent + carry_digits + 1

    with localcontext() as context:
        context.prec = max(context.prec, exact_precision)
        total = sum(values, Decimal(0))

    return PotenciaVA(total)


def _finite_decimal_exponent(value: Decimal) -> int:
    exponent = value.as_tuple().exponent
    if not isinstance(exponent, int):
        raise EngineeringCalculationError("potencia deve possuir valor decimal finito.")
    return exponent


def _build_specific_load_step(
    carga: Carga,
    potencia_carga: PotenciaVA,
) -> CalculationStep:
    entradas = (
        LedgerValue(nome="nome da carga", valor=carga.nome),
        LedgerValue(nome="tipo da carga", valor=carga.tipo.value),
        LedgerValue.from_quantity(
            "potencia aparente unitaria declarada",
            carga.potencia_va,
        ),
        LedgerValue.from_integer("quantidade", carga.quantidade),
        _voltage_input(carga),
    )

    return CalculationStep(
        titulo=f"Potencia total da carga especifica - {carga.nome}",
        entradas=entradas,
        formula=Formula(
            expressao="P_carga_total = P_unitaria * quantidade",
            variaveis=("P_unitaria", "quantidade"),
        ),
        regras_aplicadas=(
            applied_rule_from_reference(
                SPECIFIC_LOAD_TOTAL,
                justificativa=(
                    "Potencia total calculada a partir da potencia aparente "
                    "unitaria declarada e da quantidade informada."
                ),
            ),
        ),
        resultado=LedgerValue.from_quantity(
            "potencia total declarada da carga",
            potencia_carga,
        ),
        justificativa_tecnica=(
            "A carga especifica foi tratada como dado declarado pelo "
            "projetista; nao houve conversao automatica de W para VA."
        ),
    )


def _build_total_specific_load_step(
    potencias_por_carga: list[tuple[Carga, PotenciaVA]],
    potencia_total: PotenciaVA,
) -> CalculationStep:
    entradas = tuple(
        LedgerValue.from_quantity(
            f"potencia total declarada - {carga.nome}",
            potencia,
        )
        for carga, potencia in potencias_por_carga
    )

    return CalculationStep(
        titulo="Potencia total de cargas especificas",
        entradas=entradas,
        formula=Formula(
            expressao="P_especificas = soma(P_carga_total_i)",
            variaveis=("P_carga_total_i",),
        ),
        regras_aplicadas=(
            applied_rule_from_reference(
                SPECIFIC_LOAD_TOTAL,
                justificativa=(
                    "Agregacao deterministica das cargas especificas "
                    "declaradas no ambiente."
                ),
            ),
        ),
        resultado=LedgerValue.from_quantity(
            "potencia total de cargas especificas",
            potencia_total,
        ),
        justificativa_tecnica=(
            "A potencia total de cargas especificas soma as potencias totais "
            "de cada carga TUE ou equipamento especifico informado."
        ),
    )


def _voltage_input(carga: Carga) -> LedgerValue:
    if carga.tensao_v is None:
        return LedgerValue(
            nome="tensao nominal declarada",
            valor="nao informada",
            descricao="Tensao opcional nesta fase; nao usada no calculo.",
        )

    return LedgerValue.from_quantity(
        "tensao nominal declarada",
        carga.tensao_v,
        descricao="Tensao opcional nesta fase; nao usada no calculo.",
    )
