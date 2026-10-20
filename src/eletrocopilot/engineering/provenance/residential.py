"""Residential project adapter for calculation fingerprints."""

from __future__ import annotations

from collections.abc import Mapping
from decimal import Decimal

from eletrocopilot.domain.entities import Projeto
from eletrocopilot.engineering.provenance.engine import CURRENT_ENGINE_PROVENANCE
from eletrocopilot.engineering.provenance.fingerprint import (
    create_calculation_fingerprint,
)
from eletrocopilot.engineering.provenance.models import CalculationFingerprint
from eletrocopilot.standards.nbr5410.ruleset_manifest import (
    RESIDENTIAL_RULESET_MANIFEST,
)

RESIDENTIAL_CALCULATION_SCOPE = "residential_load_forecast_circuits_apparent_current"


def build_residential_project_technical_inputs(
    projeto: Projeto,
) -> dict[str, object]:
    """Extract only current calculation inputs, preserving technical order."""

    if not isinstance(projeto, Projeto):
        raise TypeError("projeto deve ser uma instancia de Projeto.")

    technical_inputs: dict[str, object] = {
        "project_type": projeto.tipo.value,
        "default_voltage_v": _decimal_or_none(projeto.tensao_padrao_v),
        "environments": [
            {
                "name": ambiente.nome,
                "type": ambiente.tipo.value,
                "area_m2": ambiente.area_m2.valor,
                "perimeter_m": _decimal_or_none(ambiente.perimetro_m),
                "declared_outlet_points": ambiente.quantidade_pontos_tug_prevista,
                "analogy_justification": ambiente.justificativa_analogia,
                "loads": [
                    {
                        "name": carga.nome,
                        "type": carga.tipo.value,
                        "unit_power_va": carga.potencia_va.valor,
                        "quantity": carga.quantidade,
                        "voltage_v": _decimal_or_none(carga.tensao_v),
                    }
                    for carga in ambiente.cargas
                ],
            }
            for ambiente in projeto.ambientes
        ],
    }

    if projeto.sistema_alimentacao is not None:
        supply = projeto.sistema_alimentacao
        technical_inputs["supply_system"] = {
            "available_phases": [phase.value for phase in supply.fases_disponiveis],
            "neutral_available": supply.neutro_disponivel,
            "phase_neutral_voltage_v": _decimal_or_none(supply.tensao_fase_neutro_v),
            "phase_phase_voltage_v": _decimal_or_none(supply.tensao_fase_fase_v),
            "data_origin": supply.origem_dados.value,
        }

    return technical_inputs


def create_residential_project_fingerprint(
    projeto: Projeto,
    *,
    project_schema_version: str,
    explicit_parameters: Mapping[str, object] | None = None,
) -> CalculationFingerprint:
    """Fingerprint current residential calculations without UI metadata."""

    parameters = explicit_parameters if explicit_parameters is not None else {}
    return create_calculation_fingerprint(
        project_schema_version=project_schema_version,
        calculation_scope=RESIDENTIAL_CALCULATION_SCOPE,
        technical_inputs=build_residential_project_technical_inputs(projeto),
        ruleset=RESIDENTIAL_RULESET_MANIFEST,
        engine=CURRENT_ENGINE_PROVENANCE,
        explicit_parameters=parameters,
    )


def _decimal_or_none(value: object) -> Decimal | None:
    if value is None:
        return None
    numeric_value = getattr(value, "valor", None)
    if not isinstance(numeric_value, Decimal):
        raise TypeError("grandeza deve expor valor Decimal.")
    return numeric_value


__all__ = [
    "RESIDENTIAL_CALCULATION_SCOPE",
    "build_residential_project_technical_inputs",
    "create_residential_project_fingerprint",
]
