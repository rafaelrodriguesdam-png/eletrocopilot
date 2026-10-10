"""Residential environment load forecast orchestration."""

from __future__ import annotations

from dataclasses import dataclass

from eletrocopilot.domain.entities import Ambiente, Projeto
from eletrocopilot.domain.value_objects import PotenciaVA
from eletrocopilot.engineering._ledger import applied_rule_from_reference
from eletrocopilot.engineering.exceptions import EngineeringCalculationError
from eletrocopilot.engineering.lighting import calcular_potencia_minima_iluminacao
from eletrocopilot.engineering.memorial import (
    CalculationLedger,
    CalculationStep,
    Formula,
    LedgerValue,
)
from eletrocopilot.engineering.outlets import (
    calcular_potencia_minima_tug,
    calcular_quantidade_minima_tug,
)
from eletrocopilot.engineering.specific_loads import (
    SPECIFIC_LOAD_TYPES,
    calcular_potencia_total_cargas_especificas,
)
from eletrocopilot.standards.nbr5410.residential import TUG_POWER_POLICY
from eletrocopilot.standards.nbr5410.references import (
    LOAD_FORECAST_AGGREGATION,
    PROJECT_LOAD_FORECAST_AGGREGATION,
)


@dataclass(frozen=True, slots=True)
class EnvironmentLoadForecastResult:
    """Minimum load forecast for one residential environment."""

    ambiente: Ambiente
    potencia_iluminacao: PotenciaVA
    quantidade_tug: int
    potencia_tug: PotenciaVA
    potencia_cargas_especificas: PotenciaVA | None
    potencia_total: PotenciaVA
    ledger: CalculationLedger


@dataclass(frozen=True, slots=True)
class ProjectLoadForecastResult:
    """Aggregated load forecast for a residential project."""

    projeto: Projeto
    ambientes: tuple[EnvironmentLoadForecastResult, ...]
    potencia_total: PotenciaVA
    ledger: CalculationLedger


def calcular_previsao_carga_ambiente(
    ambiente: Ambiente,
    *,
    higher_power_first_points: int | None = None,
    covered_environment_points_total: int | None = None,
) -> EnvironmentLoadForecastResult:
    """Calculate lighting, TUG, and declared specific loads for an environment."""

    ledger = CalculationLedger(contexto=f"Previsao de carga - {ambiente.nome}")

    lighting_result = calcular_potencia_minima_iluminacao(
        ambiente.area_m2,
        ledger=ledger,
    )
    tug_quantity_result = calcular_quantidade_minima_tug(
        tipo_ambiente=ambiente.tipo,
        area=ambiente.area_m2,
        perimetro=ambiente.perimetro_m,
        ledger=lighting_result.ledger,
    )
    tug_power_result = calcular_potencia_minima_tug(
        tipo_ambiente=ambiente.tipo,
        quantidade_tug=tug_quantity_result.quantidade,
        ledger=tug_quantity_result.ledger,
        higher_power_first_points=higher_power_first_points,
        covered_environment_points_total=covered_environment_points_total,
    )
    specific_loads = tuple(
        carga for carga in ambiente.cargas if carga.tipo in SPECIFIC_LOAD_TYPES
    )
    specific_power: PotenciaVA | None = None
    ledger_before_total = tug_power_result.ledger
    if specific_loads:
        specific_result = calcular_potencia_total_cargas_especificas(
            specific_loads,
            ledger=tug_power_result.ledger,
        )
        specific_power = specific_result.potencia_total
        ledger_before_total = specific_result.ledger

    total_value = lighting_result.potencia.valor + tug_power_result.potencia.valor
    if specific_power is not None:
        total_value += specific_power.valor
    potencia_total = PotenciaVA(total_value)
    ledger_final = ledger_before_total.with_step(
        CalculationStep(
            titulo="Potencia minima total do ambiente",
            entradas=_build_environment_total_inputs(
                lighting_result.potencia,
                tug_power_result.potencia,
                specific_power,
            ),
            formula=_build_environment_total_formula(specific_power),
            regras_aplicadas=(applied_rule_from_reference(LOAD_FORECAST_AGGREGATION),),
            resultado=LedgerValue.from_quantity(
                "potencia minima total",
                potencia_total,
            ),
            justificativa_tecnica=(
                "A potencia total minima do ambiente soma as parcelas de "
                "iluminacao, tomadas de uso geral e cargas especificas "
                "declaradas quando existirem."
            ),
        )
    )

    return EnvironmentLoadForecastResult(
        ambiente=ambiente,
        potencia_iluminacao=lighting_result.potencia,
        quantidade_tug=tug_quantity_result.quantidade,
        potencia_tug=tug_power_result.potencia,
        potencia_cargas_especificas=specific_power,
        potencia_total=potencia_total,
        ledger=ledger_final,
    )


def calcular_previsao_carga_projeto(projeto: Projeto) -> ProjectLoadForecastResult:
    """Aggregate environment load forecasts for a residential project."""

    if not isinstance(projeto, Projeto):
        msg = "projeto deve ser uma instancia de Projeto."
        raise EngineeringCalculationError(msg)

    if not projeto.ambientes:
        msg = "projeto deve possuir ao menos um ambiente para previsao de carga."
        raise EngineeringCalculationError(msg)

    higher_power_point_total = sum(
        calcular_quantidade_minima_tug(
            tipo_ambiente=ambiente.tipo,
            area=ambiente.area_m2,
            perimetro=ambiente.perimetro_m,
        ).quantidade
        for ambiente in projeto.ambientes
        if ambiente.tipo in TUG_POWER_POLICY.higher_power_types
    )
    use_alternative_power_criterion = (
        higher_power_point_total
        > TUG_POWER_POLICY.alternative_total_points_threshold
    )
    environment_results = tuple(
        calcular_previsao_carga_ambiente(
            ambiente,
            higher_power_first_points=(
                TUG_POWER_POLICY.alternative_higher_power_first_points
                if (
                    use_alternative_power_criterion
                    and ambiente.tipo in TUG_POWER_POLICY.higher_power_types
                )
                else None
            ),
            covered_environment_points_total=(
                higher_power_point_total
                if ambiente.tipo in TUG_POWER_POLICY.higher_power_types
                else None
            ),
        )
        for ambiente in projeto.ambientes
    )
    potencia_total = _sum_environment_powers(environment_results)
    ledger = CalculationLedger(contexto=f"Previsao de carga - {projeto.nome}")
    ledger_final = ledger.with_step(
        CalculationStep(
            titulo="Potencia total prevista do projeto",
            entradas=tuple(
                LedgerValue.from_quantity(
                    f"potencia total do ambiente - {result.ambiente.nome}",
                    result.potencia_total,
                )
                for result in environment_results
            ),
            formula=Formula(
                expressao="P_projeto = soma(P_ambiente_i)",
                variaveis=("P_ambiente_i",),
            ),
            regras_aplicadas=(
                applied_rule_from_reference(PROJECT_LOAD_FORECAST_AGGREGATION),
            ),
            resultado=LedgerValue.from_quantity(
                "potencia total prevista do projeto",
                potencia_total,
            ),
            justificativa_tecnica=(
                "A previsao de carga do projeto soma as previsoes de cada "
                "ambiente; nao ha divisao de circuitos nesta fase."
            ),
        )
    )

    return ProjectLoadForecastResult(
        projeto=projeto,
        ambientes=environment_results,
        potencia_total=potencia_total,
        ledger=ledger_final,
    )


def _build_environment_total_inputs(
    lighting_power: PotenciaVA,
    tug_power: PotenciaVA,
    specific_power: PotenciaVA | None,
) -> tuple[LedgerValue, ...]:
    inputs = [
        LedgerValue.from_quantity(
            "potencia minima de iluminacao",
            lighting_power,
        ),
        LedgerValue.from_quantity(
            "potencia minima de TUG",
            tug_power,
        ),
    ]
    if specific_power is not None:
        inputs.append(
            LedgerValue.from_quantity(
                "potencia de cargas especificas declaradas",
                specific_power,
            )
        )
    return tuple(inputs)


def _build_environment_total_formula(specific_power: PotenciaVA | None) -> Formula:
    if specific_power is None:
        return Formula(
            expressao="P_total = P_iluminacao + P_tug",
            variaveis=("P_iluminacao", "P_tug"),
        )

    return Formula(
        expressao="P_total = P_iluminacao + P_tug + P_especificas",
        variaveis=("P_iluminacao", "P_tug", "P_especificas"),
    )


def _sum_environment_powers(
    environment_results: tuple[EnvironmentLoadForecastResult, ...],
) -> PotenciaVA:
    total = environment_results[0].potencia_total.valor
    for result in environment_results[1:]:
        total += result.potencia_total.valor
    return PotenciaVA(total)
