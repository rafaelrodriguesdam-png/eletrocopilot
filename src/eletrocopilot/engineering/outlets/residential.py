"""Residential general-purpose outlet load forecast algorithms."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import ROUND_CEILING
from enum import StrEnum

from eletrocopilot.domain.enums import TipoAmbiente
from eletrocopilot.domain.value_objects import AreaM2, PerimetroM, PotenciaVA
from eletrocopilot.engineering._ledger import applied_rule_from_reference
from eletrocopilot.engineering.exceptions import EngineeringCalculationError
from eletrocopilot.engineering.memorial import (
    CalculationLedger,
    CalculationStep,
    Formula,
    LedgerValue,
)
from eletrocopilot.standards.nbr5410.residential import (
    TUG_POWER_POLICY,
    TUG_QUANTITY_POLICY,
    TugPowerPolicy,
    TugQuantityPolicy,
)


@dataclass(frozen=True, slots=True)
class TugQuantityResult:
    """Minimum number of general-purpose outlet points."""

    quantidade: int
    ledger: CalculationLedger


@dataclass(frozen=True, slots=True)
class TugPowerResult:
    """Minimum apparent power assigned to general-purpose outlets."""

    potencia: PotenciaVA
    ledger: CalculationLedger


class _TugQuantityCriterion(StrEnum):
    FIXED_MINIMUM = "minimo_fixo"
    COOKING_SERVICE_PERIMETER = "perimetro_cozinha_servico"
    GENERAL_SMALL_AREA = "area_geral_ate_limite"
    GENERAL_PERIMETER = "perimetro_geral"


@dataclass(frozen=True, slots=True)
class _TugQuantityCalculation:
    quantidade: int
    criterion: _TugQuantityCriterion


@dataclass(frozen=True, slots=True)
class _TugPowerCalculation:
    potencia: PotenciaVA
    higher_power_points: int
    standard_power_points: int
    higher_power_first_points: int
    covered_environment_points_total: int | None
    uses_higher_power: bool


def calcular_quantidade_minima_tug(
    *,
    tipo_ambiente: TipoAmbiente,
    area: AreaM2,
    perimetro: PerimetroM | None,
    ledger: CalculationLedger | None = None,
    policy: TugQuantityPolicy = TUG_QUANTITY_POLICY,
) -> TugQuantityResult:
    """Calculate minimum TUG quantity for a residential environment."""

    calculation_ledger = ledger or CalculationLedger(
        contexto="Previsao de quantidade minima de TUG residencial"
    )
    calculation = _minimum_tug_quantity(
        tipo_ambiente=tipo_ambiente,
        area=area,
        perimetro=perimetro,
        policy=policy,
    )
    step = CalculationStep(
        titulo="Quantidade minima de TUG",
        entradas=_quantity_inputs(
            tipo_ambiente=tipo_ambiente,
            area=area,
            perimetro=perimetro,
            calculation=calculation,
            policy=policy,
        ),
        formula=_quantity_formula(calculation.criterion),
        regras_aplicadas=(
            applied_rule_from_reference(
                policy.reference,
                justificativa=(
                    "Aplicada quantidade minima de pontos de TUG conforme "
                    "classificacao do ambiente no MVP."
                ),
            ),
        ),
        resultado=LedgerValue.from_integer(
            "quantidade minima de TUG",
            calculation.quantidade,
            unidade="pontos",
        ),
        justificativa_tecnica=(
            "A quantidade minima de TUG foi calculada pelo criterio "
            f"{calculation.criterion.value}, selecionado pela classificacao "
            "funcional do ambiente."
        ),
    )

    return TugQuantityResult(
        quantidade=calculation.quantidade,
        ledger=calculation_ledger.with_step(step),
    )


def calcular_potencia_minima_tug(
    *,
    tipo_ambiente: TipoAmbiente,
    quantidade_tug: int,
    ledger: CalculationLedger | None = None,
    policy: TugPowerPolicy = TUG_POWER_POLICY,
    covered_environment_points_total: int | None = None,
) -> TugPowerResult:
    """Calculate minimum apparent power assigned to TUG points."""

    if quantidade_tug < 1:
        msg = "quantidade_tug deve ser maior que zero."
        raise EngineeringCalculationError(msg)
    if covered_environment_points_total is not None and (
        isinstance(covered_environment_points_total, bool)
        or not isinstance(covered_environment_points_total, int)
        or covered_environment_points_total < 1
    ):
        msg = "covered_environment_points_total deve ser um inteiro positivo."
        raise EngineeringCalculationError(msg)

    calculation_ledger = ledger or CalculationLedger(
        contexto="Previsao de potencia minima de TUG residencial"
    )
    calculation = _minimum_tug_power(
        tipo_ambiente=tipo_ambiente,
        quantidade_tug=quantidade_tug,
        policy=policy,
        covered_environment_points_total=covered_environment_points_total,
    )
    step = CalculationStep(
        titulo="Potencia minima de TUG",
        entradas=_power_inputs(
            tipo_ambiente=tipo_ambiente,
            quantidade_tug=quantidade_tug,
            calculation=calculation,
            policy=policy,
        ),
        formula=_power_formula(calculation.uses_higher_power),
        regras_aplicadas=(
            applied_rule_from_reference(
                policy.reference,
                justificativa=(
                    "Aplicada potencia minima por ponto de TUG conforme "
                    "classificacao do ambiente no MVP."
                ),
            ),
        ),
        resultado=LedgerValue.from_quantity(
            "potencia minima de TUG",
            calculation.potencia,
        ),
        justificativa_tecnica=(
            "A potencia minima de TUG foi calculada a partir da quantidade "
            "minima de pontos e da classificacao do ambiente."
        ),
    )

    return TugPowerResult(
        potencia=calculation.potencia,
        ledger=calculation_ledger.with_step(step),
    )


def _minimum_tug_quantity(
    *,
    tipo_ambiente: TipoAmbiente,
    area: AreaM2,
    perimetro: PerimetroM | None,
    policy: TugQuantityPolicy,
) -> _TugQuantityCalculation:
    if tipo_ambiente in policy.fixed_one_point_types:
        return _TugQuantityCalculation(
            quantidade=policy.minimum_points,
            criterion=_TugQuantityCriterion.FIXED_MINIMUM,
        )

    if tipo_ambiente in policy.cooking_service_types:
        perimeter_points = _ceil_points_by_perimeter(
            perimetro=perimetro,
            step=policy.cooking_service_perimeter_step,
            field_name=tipo_ambiente.value,
        )
        return _TugQuantityCalculation(
            quantidade=perimeter_points,
            criterion=_TugQuantityCriterion.COOKING_SERVICE_PERIMETER,
        )

    if tipo_ambiente in policy.general_perimeter_types:
        if area.valor <= policy.general_area_limit.valor:
            return _TugQuantityCalculation(
                quantidade=policy.minimum_points,
                criterion=_TugQuantityCriterion.GENERAL_SMALL_AREA,
            )

        return _TugQuantityCalculation(
            quantidade=_ceil_points_by_perimeter(
                perimetro=perimetro,
                step=policy.general_perimeter_step,
                field_name=tipo_ambiente.value,
            ),
            criterion=_TugQuantityCriterion.GENERAL_PERIMETER,
        )

    msg = f"tipo de ambiente sem criterio de quantidade de TUG: {tipo_ambiente.value}."
    raise EngineeringCalculationError(msg)


def _minimum_tug_power(
    *,
    tipo_ambiente: TipoAmbiente,
    quantidade_tug: int,
    policy: TugPowerPolicy,
    covered_environment_points_total: int | None,
) -> _TugPowerCalculation:
    if tipo_ambiente in policy.higher_power_types:
        use_alternative_criterion = (
            covered_environment_points_total is not None
            and covered_environment_points_total
            > policy.alternative_total_points_threshold
        )
        point_limit = (
            policy.alternative_higher_power_first_points
            if use_alternative_criterion
            else policy.higher_power_first_points
        )
        higher_power_points = min(
            quantidade_tug,
            point_limit,
        )
        standard_points = max(
            quantidade_tug - point_limit,
            0,
        )
        return _TugPowerCalculation(
            potencia=PotenciaVA(
                policy.higher_power_va.valor * higher_power_points
                + policy.standard_power_va.valor * standard_points
            ),
            higher_power_points=higher_power_points,
            standard_power_points=standard_points,
            higher_power_first_points=point_limit,
            covered_environment_points_total=covered_environment_points_total,
            uses_higher_power=True,
        )

    if tipo_ambiente in policy.standard_power_types:
        return _TugPowerCalculation(
            potencia=PotenciaVA(policy.standard_power_va.valor * quantidade_tug),
            higher_power_points=0,
            standard_power_points=quantidade_tug,
            higher_power_first_points=0,
            covered_environment_points_total=None,
            uses_higher_power=False,
        )

    msg = f"tipo de ambiente sem criterio de potencia de TUG: {tipo_ambiente.value}."
    raise EngineeringCalculationError(msg)


def _ceil_points_by_perimeter(
    *,
    perimetro: PerimetroM | None,
    step: PerimetroM,
    field_name: str,
) -> int:
    if perimetro is None:
        msg = f"perimetro e obrigatorio para calcular TUG em {field_name}."
        raise EngineeringCalculationError(msg)

    return int((perimetro.valor / step.valor).to_integral_value(rounding=ROUND_CEILING))


def _quantity_inputs(
    *,
    tipo_ambiente: TipoAmbiente,
    area: AreaM2,
    perimetro: PerimetroM | None,
    calculation: _TugQuantityCalculation,
    policy: TugQuantityPolicy,
) -> tuple[LedgerValue, ...]:
    inputs = [
        LedgerValue(nome="tipo do ambiente", valor=tipo_ambiente.value),
        LedgerValue(
            nome="criterio de quantidade",
            valor=calculation.criterion.value,
        ),
    ]

    if calculation.criterion is _TugQuantityCriterion.FIXED_MINIMUM:
        inputs.append(
            LedgerValue.from_integer("quantidade minima", policy.minimum_points)
        )
    elif calculation.criterion is _TugQuantityCriterion.COOKING_SERVICE_PERIMETER:
        if perimetro is not None:
            inputs.append(LedgerValue.from_quantity("perimetro do ambiente", perimetro))
        inputs.append(
            LedgerValue.from_quantity(
                "passo de perimetro para cozinha e servico",
                policy.cooking_service_perimeter_step,
            )
        )
    elif calculation.criterion is _TugQuantityCriterion.GENERAL_SMALL_AREA:
        inputs.extend(
            (
                LedgerValue.from_quantity("area do ambiente", area),
                LedgerValue.from_quantity(
                    "limite de area geral",
                    policy.general_area_limit,
                ),
                LedgerValue.from_integer(
                    "quantidade minima",
                    policy.minimum_points,
                ),
            )
        )
    else:
        inputs.extend(
            (
                LedgerValue.from_quantity("area do ambiente", area),
                LedgerValue.from_quantity(
                    "limite de area geral",
                    policy.general_area_limit,
                ),
            )
        )
        if perimetro is not None:
            inputs.append(LedgerValue.from_quantity("perimetro do ambiente", perimetro))
        inputs.append(
            LedgerValue.from_quantity(
                "passo de perimetro geral",
                policy.general_perimeter_step,
            )
        )

    return tuple(inputs)


def _quantity_formula(criterion: _TugQuantityCriterion) -> Formula:
    if criterion is _TugQuantityCriterion.FIXED_MINIMUM:
        return Formula(
            expressao="Q_tug = Q_min",
            variaveis=("Q_min",),
        )

    if criterion is _TugQuantityCriterion.COOKING_SERVICE_PERIMETER:
        return Formula(
            expressao="Q_tug = ceil(perimetro / passo_cozinha_servico)",
            variaveis=("perimetro", "passo_cozinha_servico"),
        )

    if criterion is _TugQuantityCriterion.GENERAL_SMALL_AREA:
        return Formula(
            expressao="Q_tug = Q_min, se area <= limite_area",
            variaveis=("Q_min", "area", "limite_area"),
        )

    return Formula(
        expressao="Q_tug = ceil(perimetro / passo_geral)",
        variaveis=("perimetro", "passo_geral"),
    )


def _power_inputs(
    *,
    tipo_ambiente: TipoAmbiente,
    quantidade_tug: int,
    calculation: _TugPowerCalculation,
    policy: TugPowerPolicy,
) -> tuple[LedgerValue, ...]:
    inputs = [
        LedgerValue(nome="tipo do ambiente", valor=tipo_ambiente.value),
        LedgerValue.from_integer(
            "quantidade de TUG",
            quantidade_tug,
            unidade="pontos",
        ),
    ]

    if calculation.uses_higher_power:
        inputs.extend(
            (
                LedgerValue.from_integer(
                    "limite de primeiros pontos de maior potencia",
                    calculation.higher_power_first_points,
                    unidade="pontos",
                ),
                LedgerValue.from_integer(
                    "pontos de maior potencia",
                    calculation.higher_power_points,
                    unidade="pontos",
                ),
                LedgerValue.from_integer(
                    "pontos de potencia padrao",
                    calculation.standard_power_points,
                    unidade="pontos",
                ),
                LedgerValue.from_quantity(
                    "potencia maior por ponto",
                    policy.higher_power_va,
                ),
                LedgerValue.from_quantity(
                    "potencia padrao por ponto",
                    policy.standard_power_va,
                ),
            )
        )
        if calculation.covered_environment_points_total is not None:
            inputs.extend(
                (
                    LedgerValue.from_integer(
                        "total de pontos nos ambientes abrangidos",
                        calculation.covered_environment_points_total,
                        unidade="pontos",
                    ),
                    LedgerValue.from_integer(
                        "limite para criterio alternativo de potencia",
                        policy.alternative_total_points_threshold,
                        unidade="pontos",
                    ),
                    LedgerValue(
                        nome="criterio alternativo de potencia aplicado",
                        valor=(
                            "sim"
                            if calculation.covered_environment_points_total
                            > policy.alternative_total_points_threshold
                            else "nao"
                        ),
                    ),
                )
            )
    else:
        inputs.extend(
            (
                LedgerValue.from_integer(
                    "pontos de potencia padrao",
                    calculation.standard_power_points,
                    unidade="pontos",
                ),
                LedgerValue.from_quantity(
                    "potencia padrao por ponto",
                    policy.standard_power_va,
                ),
            )
        )

    return tuple(inputs)


def _power_formula(uses_higher_power: bool) -> Formula:
    if uses_higher_power:
        return Formula(
            expressao=(
                "P_tug = Q_maior * P_maior + Q_padrao * P_padrao; "
                "Q_maior = min(Q_tug, limite_maior)"
            ),
            variaveis=(
                "Q_tug",
                "limite_maior",
                "Q_maior",
                "P_maior",
                "Q_padrao",
                "P_padrao",
            ),
        )

    return Formula(
        expressao="P_tug = Q_tug * P_padrao",
        variaveis=("Q_tug", "P_padrao"),
    )
