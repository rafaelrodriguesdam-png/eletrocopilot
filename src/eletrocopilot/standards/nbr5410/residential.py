"""Residential ABNT NBR 5410 policy parameters for the MVP.

The values here are parameters consumed by deterministic algorithms. The module
does not copy standard text and does not execute calculations.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from eletrocopilot.domain.enums import (
    TipoAmbiente,
    TipoCircuito,
)
from eletrocopilot.domain.exceptions import DomainValidationError
from eletrocopilot.domain.validation import validate_positive_int
from eletrocopilot.domain.value_objects import (
    AreaM2,
    PerimetroM,
    PotenciaVA,
)
from eletrocopilot.standards.nbr5410.conductors import (
    EMPTY_CONDUCTOR_SIZING_PARAMETER_SET,
    ConductorAmpacityRow,
    ConductorSizingParameterSet,
)
from eletrocopilot.standards.nbr5410.references import (
    CIRCUIT_DIVISION_LOGICAL_GROUPING,
    CONDUCTOR_PRELIMINARY_SIZING,
    LIGHTING_MINIMUM_POWER,
    TUG_MINIMUM_POWER,
    TUG_MINIMUM_QUANTITY,
    StandardReference,
)


@dataclass(frozen=True, slots=True)
class LightingMinimumPowerPolicy:
    """Parameters for minimum residential lighting load."""

    reference: StandardReference
    base_area: AreaM2
    base_power: PotenciaVA
    additional_area_block: AreaM2
    additional_power_per_block: PotenciaVA


@dataclass(frozen=True, slots=True)
class TugQuantityPolicy:
    """Parameters for minimum TUG quantity by environment type."""

    reference: StandardReference
    cooking_service_perimeter_step: PerimetroM
    general_perimeter_step: PerimetroM
    general_area_limit: AreaM2
    minimum_points: int
    cooking_service_types: frozenset[TipoAmbiente]
    general_perimeter_types: frozenset[TipoAmbiente]
    fixed_one_point_types: frozenset[TipoAmbiente]

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "minimum_points",
            validate_positive_int(self.minimum_points, "minimum_points"),
        )
        _validate_environment_partition(
            self.cooking_service_types,
            self.general_perimeter_types,
            self.fixed_one_point_types,
            policy_name=type(self).__name__,
        )


@dataclass(frozen=True, slots=True)
class TugPowerPolicy:
    """Parameters for minimum TUG apparent power."""

    reference: StandardReference
    higher_power_types: frozenset[TipoAmbiente]
    standard_power_types: frozenset[TipoAmbiente]
    higher_power_first_points: int
    alternative_total_points_threshold: int
    alternative_higher_power_first_points: int
    higher_power_va: PotenciaVA
    standard_power_va: PotenciaVA

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "higher_power_first_points",
            validate_positive_int(
                self.higher_power_first_points,
                "higher_power_first_points",
            ),
        )
        object.__setattr__(
            self,
            "alternative_total_points_threshold",
            validate_positive_int(
                self.alternative_total_points_threshold,
                "alternative_total_points_threshold",
            ),
        )
        object.__setattr__(
            self,
            "alternative_higher_power_first_points",
            validate_positive_int(
                self.alternative_higher_power_first_points,
                "alternative_higher_power_first_points",
            ),
        )
        _validate_environment_partition(
            self.higher_power_types,
            self.standard_power_types,
            policy_name=type(self).__name__,
        )


@dataclass(frozen=True, slots=True)
class ResidentialLoadForecastPolicy:
    """Grouped residential load forecast policies."""

    lighting: LightingMinimumPowerPolicy
    tug_quantity: TugQuantityPolicy
    tug_power: TugPowerPolicy


@dataclass(frozen=True, slots=True)
class ResidentialCircuitDivisionPolicy:
    """Parameters for initial residential logical circuit grouping."""

    reference: StandardReference
    lighting_circuit_type: TipoCircuito
    tug_circuit_type: TipoCircuito
    specific_load_circuit_type: TipoCircuito
    group_lighting_in_single_circuit: bool
    separate_cooking_service_tug: bool
    one_specific_load_per_circuit: bool


@dataclass(frozen=True, slots=True)
class ResidentialConductorPreliminarySizingPolicy:
    """Parameters for preliminary conductor section selection."""

    reference: StandardReference
    dados_oficiais_parametrizados: bool
    limitacoes: tuple[str, ...]
    parametros_condutor: ConductorSizingParameterSet = (
        EMPTY_CONDUCTOR_SIZING_PARAMETER_SET
    )

    def __post_init__(self) -> None:
        if not isinstance(self.reference, StandardReference):
            msg = "reference deve ser uma instancia de StandardReference."
            raise DomainValidationError(msg)

        if not isinstance(self.dados_oficiais_parametrizados, bool):
            msg = "dados_oficiais_parametrizados deve ser booleano."
            raise DomainValidationError(msg)

        if not isinstance(self.parametros_condutor, ConductorSizingParameterSet):
            msg = (
                "parametros_condutor deve ser uma instancia de "
                "ConductorSizingParameterSet."
            )
            raise DomainValidationError(msg)

        object.__setattr__(
            self,
            "limitacoes",
            _validate_limitations(self.limitacoes),
        )

        if (
            self.dados_oficiais_parametrizados
            and not self.parametros_condutor.allows_professional_use()
        ):
            msg = (
                "politica oficial de condutores possui parametrizacao "
                "incompleta ou dados sem validade profissional."
            )
            raise DomainValidationError(msg)

        if (
            not self.dados_oficiais_parametrizados
            and self.parametros_condutor.is_official_licensed()
        ):
            msg = (
                "politica com dados oficiais/licenciados deve declarar "
                "dados_oficiais_parametrizados."
            )
            raise DomainValidationError(msg)

    @property
    def linhas_capacidade(self) -> tuple[ConductorAmpacityRow, ...]:
        """Return parametrized ampacity rows for backward-compatible callers."""

        return self.parametros_condutor.tabela_capacidade


def _validate_environment_partition(
    *groups: frozenset[TipoAmbiente],
    policy_name: str,
) -> None:
    assigned: set[TipoAmbiente] = set()
    for group in groups:
        overlap = assigned.intersection(group)
        if overlap:
            names = ", ".join(sorted(item.value for item in overlap))
            msg = f"{policy_name} possui tipos em mais de um criterio: {names}."
            raise DomainValidationError(msg)
        assigned.update(group)

    expected = set(TipoAmbiente)
    if assigned != expected:
        missing = ", ".join(sorted(item.value for item in expected - assigned))
        unexpected = ", ".join(sorted(item.value for item in assigned - expected))
        details = "; ".join(
            item
            for item in (
                f"ausentes: {missing}" if missing else "",
                f"inesperados: {unexpected}" if unexpected else "",
            )
            if item
        )
        msg = f"{policy_name} nao cobre a taxonomia de ambientes ({details})."
        raise DomainValidationError(msg)


def _validate_limitations(value: object) -> tuple[str, ...]:
    if not isinstance(value, tuple):
        msg = "limitacoes deve ser uma tupla de textos."
        raise DomainValidationError(msg)

    if not value:
        msg = "limitacoes nao pode ser vazia."
        raise DomainValidationError(msg)

    limitations: list[str] = []
    for index, item in enumerate(value):
        if not isinstance(item, str):
            msg = f"limitacoes[{index}] deve ser texto."
            raise DomainValidationError(msg)
        normalized = item.strip()
        if not normalized:
            msg = f"limitacoes[{index}] nao pode ser vazio."
            raise DomainValidationError(msg)
        limitations.append(normalized)

    return tuple(limitations)


LIGHTING_MINIMUM_POWER_POLICY = LightingMinimumPowerPolicy(
    reference=LIGHTING_MINIMUM_POWER,
    base_area=AreaM2(Decimal("6")),
    base_power=PotenciaVA(Decimal("100")),
    additional_area_block=AreaM2(Decimal("4")),
    additional_power_per_block=PotenciaVA(Decimal("60")),
)

TUG_QUANTITY_POLICY = TugQuantityPolicy(
    reference=TUG_MINIMUM_QUANTITY,
    cooking_service_perimeter_step=PerimetroM(Decimal("3.5")),
    general_perimeter_step=PerimetroM(Decimal("5")),
    general_area_limit=AreaM2(Decimal("6")),
    minimum_points=1,
    cooking_service_types=frozenset(
        {
            TipoAmbiente.AREA_SERVICO,
            TipoAmbiente.COPA,
            TipoAmbiente.COPA_COZINHA,
            TipoAmbiente.COZINHA,
            TipoAmbiente.COZINHA_AREA_SERVICO,
            TipoAmbiente.ANALOGO_COZINHA_SERVICO,
            TipoAmbiente.LAVANDERIA,
        }
    ),
    general_perimeter_types=frozenset(
        {
            TipoAmbiente.DORMITORIO,
            TipoAmbiente.GARAGEM,
            TipoAmbiente.OUTRO,
            TipoAmbiente.SALA,
        }
    ),
    fixed_one_point_types=frozenset({TipoAmbiente.BANHEIRO, TipoAmbiente.VARANDA}),
)

TUG_POWER_POLICY = TugPowerPolicy(
    reference=TUG_MINIMUM_POWER,
    higher_power_types=frozenset(
        {
            TipoAmbiente.AREA_SERVICO,
            TipoAmbiente.BANHEIRO,
            TipoAmbiente.COPA,
            TipoAmbiente.COPA_COZINHA,
            TipoAmbiente.COZINHA,
            TipoAmbiente.COZINHA_AREA_SERVICO,
            TipoAmbiente.ANALOGO_COZINHA_SERVICO,
            TipoAmbiente.LAVANDERIA,
        }
    ),
    standard_power_types=frozenset(
        {
            TipoAmbiente.DORMITORIO,
            TipoAmbiente.GARAGEM,
            TipoAmbiente.OUTRO,
            TipoAmbiente.SALA,
            TipoAmbiente.VARANDA,
        }
    ),
    higher_power_first_points=3,
    alternative_total_points_threshold=6,
    alternative_higher_power_first_points=2,
    higher_power_va=PotenciaVA(Decimal("600")),
    standard_power_va=PotenciaVA(Decimal("100")),
)

RESIDENTIAL_LOAD_FORECAST_POLICY = ResidentialLoadForecastPolicy(
    lighting=LIGHTING_MINIMUM_POWER_POLICY,
    tug_quantity=TUG_QUANTITY_POLICY,
    tug_power=TUG_POWER_POLICY,
)

RESIDENTIAL_CIRCUIT_DIVISION_POLICY = ResidentialCircuitDivisionPolicy(
    reference=CIRCUIT_DIVISION_LOGICAL_GROUPING,
    lighting_circuit_type=TipoCircuito.ILUMINACAO,
    tug_circuit_type=TipoCircuito.TOMADAS_USO_GERAL,
    specific_load_circuit_type=TipoCircuito.USO_ESPECIFICO,
    group_lighting_in_single_circuit=True,
    separate_cooking_service_tug=True,
    one_specific_load_per_circuit=True,
)

RESIDENTIAL_CONDUCTOR_PRELIMINARY_SIZING_POLICY = (
    ResidentialConductorPreliminarySizingPolicy(
        reference=CONDUCTOR_PRELIMINARY_SIZING,
        dados_oficiais_parametrizados=False,
        limitacoes=(
            "Tabela oficial de capacidade de conducao nao parametrizada.",
            "Sem queda de tensao.",
            "Sem coordenacao com disjuntor.",
            "Sem verificacao de curto-circuito.",
            "Sem fatores completos de temperatura e agrupamento.",
        ),
        parametros_condutor=EMPTY_CONDUCTOR_SIZING_PARAMETER_SET,
    )
)
