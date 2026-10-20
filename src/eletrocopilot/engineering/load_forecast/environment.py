"""Residential environment load forecast orchestration."""

from __future__ import annotations

from dataclasses import dataclass, replace

from eletrocopilot.domain.entities import Ambiente, Projeto
from eletrocopilot.domain.enums import TipoAmbiente, TipoCarga
from eletrocopilot.domain.value_objects import PotenciaVA
from eletrocopilot.engineering._ledger import applied_rule_from_reference
from eletrocopilot.engineering.exceptions import (
    EngineeringCalculationError,
    OutletPointReviewRequiredError,
)
from eletrocopilot.engineering.lighting import calcular_potencia_minima_iluminacao
from eletrocopilot.engineering.memorial import (
    CalculationLedger,
    CalculationStep,
    Formula,
    LedgerValue,
)
from eletrocopilot.engineering.outlets import (
    TugQuantityResult,
    calcular_potencia_minima_tug,
    calcular_quantidade_minima_tug,
)
from eletrocopilot.engineering.specific_loads import (
    SPECIFIC_LOAD_TYPES,
    calcular_potencia_total_cargas_especificas,
)
from eletrocopilot.standards.nbr5410.references import (
    LOAD_FORECAST_AGGREGATION,
    PROJECT_LOAD_FORECAST_AGGREGATION,
)
from eletrocopilot.standards.nbr5410.residential import TUG_POWER_POLICY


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
    quantidade_minima_tug: int
    origem_quantidade_tug: str
    total_abrangido_contem_estimativa: bool | None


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
    covered_environment_points_total: int | None = None,
) -> EnvironmentLoadForecastResult:
    """Calculate lighting, TUG, and declared specific loads for an environment."""

    resolved = _resolve_tug_points(ambiente)
    return _forecast_environment(
        ambiente,
        resolved,
        covered_environment_points_total=covered_environment_points_total,
        covered_total_has_estimate=None,
    )


@dataclass(frozen=True, slots=True)
class _ResolvedTugPoints:
    minimum: TugQuantityResult
    effective: int
    source: str


def _resolve_tug_points(ambiente: Ambiente) -> _ResolvedTugPoints:
    if ambiente.tipo == TipoAmbiente.ANALOGO_COZINHA_SERVICO and (
        not ambiente.justificativa_analogia
        or not ambiente.justificativa_analogia.strip()
    ):
        raise OutletPointReviewRequiredError(
            f"{ambiente.nome}: informe a justificativa de analogia antes de calcular."
        )
    minimum = calcular_quantidade_minima_tug(
        tipo_ambiente=ambiente.tipo,
        area=ambiente.area_m2,
        perimetro=ambiente.perimetro_m,
    )
    declared = ambiente.quantidade_pontos_tug_prevista
    if declared is not None:
        if any(carga.tipo == TipoCarga.TUG for carga in ambiente.cargas):
            raise OutletPointReviewRequiredError(
                f"{ambiente.nome}: reconcilie as cargas TUG declaradas com o total "
                "de pontos previsto; unidades de carga nao sao pontos fisicos."
            )
        if declared < minimum.quantidade:
            raise OutletPointReviewRequiredError(
                f"{ambiente.nome}: total previsto de {declared} pontos TUG inferior "
                f"ao minimo de {minimum.quantidade}."
            )
    return _ResolvedTugPoints(
        minimum,
        declared if declared is not None else minimum.quantidade,
        "declarada" if declared is not None else "minima_estimada",
    )


def _forecast_environment(
    ambiente: Ambiente,
    resolved: _ResolvedTugPoints,
    *,
    covered_environment_points_total: int | None,
    covered_total_has_estimate: bool | None,
) -> EnvironmentLoadForecastResult:
    ledger = CalculationLedger(contexto=f"Previsao de carga - {ambiente.nome}")
    lighting_result = calcular_potencia_minima_iluminacao(
        ambiente.area_m2, ledger=ledger
    )
    quantity_ledger = lighting_result.ledger.with_step(
        resolved.minimum.ledger.passos[0]
    )
    tug_power_result = calcular_potencia_minima_tug(
        tipo_ambiente=ambiente.tipo,
        quantidade_tug=resolved.effective,
        ledger=quantity_ledger,
        covered_environment_points_total=covered_environment_points_total,
    )
    point_inputs: tuple[LedgerValue, ...] = (
        LedgerValue.from_integer(
            "quantidade minima de pontos TUG", resolved.minimum.quantidade
        ),
        LedgerValue.from_integer(
            "quantidade efetiva de pontos TUG", resolved.effective
        ),
        LedgerValue(nome="origem da quantidade de pontos TUG", valor=resolved.source),
    )
    if covered_total_has_estimate is not None:
        point_inputs += (
            LedgerValue(
                nome="total abrangido contem estimativa",
                valor="sim" if covered_total_has_estimate else "nao",
            ),
        )
    if ambiente.justificativa_analogia:
        point_inputs += (
            LedgerValue(
                nome="justificativa de analogia",
                valor=ambiente.justificativa_analogia,
            ),
        )
    if any(carga.tipo == TipoCarga.TUG for carga in ambiente.cargas):
        point_inputs += (
            LedgerValue(
                nome="TUG legada declarada",
                valor="unidades de carga preservadas; total fisico nao informado",
            ),
        )
    power_ledger = replace(
        tug_power_result.ledger,
        passos=(
            *tug_power_result.ledger.passos[:-1],
            replace(
                tug_power_result.ledger.passos[-1],
                entradas=(*tug_power_result.ledger.passos[-1].entradas, *point_inputs),
            ),
        ),
    )
    specific_loads = tuple(
        carga for carga in ambiente.cargas if carga.tipo in SPECIFIC_LOAD_TYPES
    )
    specific_power: PotenciaVA | None = None
    ledger_before_total = power_ledger
    if specific_loads:
        specific_result = calcular_potencia_total_cargas_especificas(
            specific_loads,
            ledger=power_ledger,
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
        quantidade_tug=resolved.effective,
        potencia_tug=tug_power_result.potencia,
        potencia_cargas_especificas=specific_power,
        potencia_total=potencia_total,
        ledger=ledger_final,
        quantidade_minima_tug=resolved.minimum.quantidade,
        origem_quantidade_tug=resolved.source,
        total_abrangido_contem_estimativa=covered_total_has_estimate,
    )


def calcular_previsao_carga_projeto(projeto: Projeto) -> ProjectLoadForecastResult:
    """Aggregate environment load forecasts for a residential project."""

    if not isinstance(projeto, Projeto):
        msg = "projeto deve ser uma instancia de Projeto."
        raise EngineeringCalculationError(msg)

    if not projeto.ambientes:
        msg = "projeto deve possuir ao menos um ambiente para previsao de carga."
        raise EngineeringCalculationError(msg)

    resolved_points = tuple(
        _resolve_tug_points(ambiente) for ambiente in projeto.ambientes
    )
    covered = tuple(
        resolved
        for ambiente, resolved in zip(projeto.ambientes, resolved_points, strict=True)
        if ambiente.tipo in TUG_POWER_POLICY.higher_power_types
    )
    higher_power_point_total = sum(item.effective for item in covered)
    has_estimate = any(item.source == "minima_estimada" for item in covered)
    environment_results = tuple(
        _forecast_environment(
            ambiente,
            resolved,
            covered_environment_points_total=(
                higher_power_point_total
                if ambiente.tipo in TUG_POWER_POLICY.higher_power_types
                else None
            ),
            covered_total_has_estimate=(
                has_estimate
                if ambiente.tipo in TUG_POWER_POLICY.higher_power_types
                else None
            ),
        )
        for ambiente, resolved in zip(projeto.ambientes, resolved_points, strict=True)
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
