"""Versioned manifest for the effective residential MVP ruleset.

The payload covers only implemented calculations through apparent current.
Conductor selection is intentionally excluded because its default policy
remains blocked without authorized parameter data.
"""

from __future__ import annotations

from hashlib import sha256

from eletrocopilot.domain.enums import TipoCarga
from eletrocopilot.domain.numeric_safety import (
    MAX_LOAD_QUANTITY,
    SAFE_DECIMAL_MAX_ADJUSTED_EXPONENT,
    SAFE_DECIMAL_MAX_EXPONENT,
    SAFE_DECIMAL_MAX_FIXED_CHARACTERS,
    SAFE_DECIMAL_MAX_SIGNIFICANT_DIGITS,
    SAFE_DECIMAL_MIN_ADJUSTED_EXPONENT,
    SAFE_DECIMAL_MIN_EXPONENT,
)
from eletrocopilot.engineering.provenance.canonical import canonical_json_bytes
from eletrocopilot.engineering.provenance.models import (
    SHA256_ALGORITHM,
    RulesetManifest,
    RulesetStatus,
)
from eletrocopilot.standards.nbr5410.references import (
    CIRCUIT_APPARENT_CURRENT,
    CIRCUIT_DIVISION_LOGICAL_GROUPING,
    LIGHTING_MINIMUM_POWER,
    LOAD_FORECAST_AGGREGATION,
    PROJECT_LOAD_FORECAST_AGGREGATION,
    SPECIFIC_LOAD_TOTAL,
    TUG_MINIMUM_POWER,
    TUG_MINIMUM_QUANTITY,
    StandardReference,
)
from eletrocopilot.standards.nbr5410.residential import (
    LIGHTING_MINIMUM_POWER_POLICY,
    RESIDENTIAL_CIRCUIT_DIVISION_POLICY,
    TUG_POWER_POLICY,
    TUG_QUANTITY_POLICY,
)
from eletrocopilot.standards.nbr5410.version import (
    FULL_STANDARD_IMPLEMENTED,
    POLICY_VERSION,
)

RULESET_MANIFEST_SCHEMA_VERSION = "1.0"
RULESET_PAYLOAD_SCHEMA_VERSION = "1.0"
RULESET_ID = "eletrocopilot.nbr5410.residential.load-through-apparent-current"
RULESET_SOURCE_REFERENCE = "Politica residencial interna versionada do EletroCopilot"
RULESET_SOURCE_REVISION = POLICY_VERSION

RESIDENTIAL_RULESET_CAPABILITIES: frozenset[str] = frozenset(
    {
        "corrente_aparente_circuito",
        "divisao_logica_circuitos",
        "potencia_minima_iluminacao",
        "potencia_minima_tug",
        "potencia_total_cargas_especificas",
        "previsao_carga_ambiente",
        "previsao_carga_projeto",
        "quantidade_minima_tug",
    }
)


def build_residential_ruleset_payload() -> dict[str, object]:
    """Materialize the effective policy values and formula contracts."""

    lighting_policy = LIGHTING_MINIMUM_POWER_POLICY
    tug_quantity_policy = TUG_QUANTITY_POLICY
    tug_power_policy = TUG_POWER_POLICY
    circuit_policy = RESIDENTIAL_CIRCUIT_DIVISION_POLICY

    return {
        "ruleset_payload_schema_version": RULESET_PAYLOAD_SCHEMA_VERSION,
        "scope": {
            "project_type": "residencial",
            "implemented_capabilities": RESIDENTIAL_RULESET_CAPABILITIES,
            "full_standard_implemented": FULL_STANDARD_IMPLEMENTED,
            "ends_at": "corrente_aparente_circuito",
        },
        "lighting": {
            "formula": (
                "n_blocos = floor(max(A - A_base, 0) / A_bloco); "
                "P_iluminacao = P_base + n_blocos * P_adicional"
            ),
            "reference": _reference_payload(LIGHTING_MINIMUM_POWER),
            "parameters": {
                "base_area_m2": lighting_policy.base_area.valor,
                "base_power_va": lighting_policy.base_power.valor,
                "additional_area_block_m2": (
                    lighting_policy.additional_area_block.valor
                ),
                "additional_power_per_block_va": (
                    lighting_policy.additional_power_per_block.valor
                ),
                "additional_blocks_mode": "complete_blocks_floor",
            },
        },
        "tug": {
            "declared_points": {
                "quantity_input": "optional_total_physical_points_including_minimum",
                "effective_quantity": "declared_if_present_else_minimum_estimate",
                "reject_below_minimum": True,
                "reject_declared_total_with_legacy_tug_loads": True,
                "legacy_load_units_are_physical_points": False,
                "analogy_justification_required": True,
                "analogy_justification_max_characters": 500,
                "alternative_applied_automatically_by_policy": True,
                "covered_total_uses_effective_quantities": True,
            },
            "quantity": {
                "formulas": {
                    "fixed_minimum": "Q_tug = Q_min",
                    "cooking_service_perimeter": (
                        "Q_tug = ceil(perimetro / passo_cozinha_servico)"
                    ),
                    "general_small_area": ("Q_tug = Q_min, se area <= limite_area"),
                    "general_perimeter": ("Q_tug = ceil(perimetro / passo_geral)"),
                },
                "reference": _reference_payload(TUG_MINIMUM_QUANTITY),
                "parameters": {
                    "cooking_service_perimeter_step_m": (
                        tug_quantity_policy.cooking_service_perimeter_step.valor
                    ),
                    "general_perimeter_step_m": (
                        tug_quantity_policy.general_perimeter_step.valor
                    ),
                    "general_area_limit_m2": (
                        tug_quantity_policy.general_area_limit.valor
                    ),
                    "minimum_points": tug_quantity_policy.minimum_points,
                    "cooking_service_types": (
                        tug_quantity_policy.cooking_service_types
                    ),
                    "general_perimeter_types": (
                        tug_quantity_policy.general_perimeter_types
                    ),
                    "fixed_one_point_types": (
                        tug_quantity_policy.fixed_one_point_types
                    ),
                },
            },
            "power": {
                "formulas": {
                    "higher_power_types": (
                        "P_tug = Q_maior * P_maior + Q_padrao * P_padrao; "
                        "Q_maior = min(Q_tug, limite_maior); "
                        "limite_maior = 2 se total_pontos_ambientes_abrangidos > 6, "
                        "senao 3"
                    ),
                    "standard_power_types": "P_tug = Q_tug * P_padrao",
                },
                "reference": _reference_payload(TUG_MINIMUM_POWER),
                "parameters": {
                    "higher_power_types": tug_power_policy.higher_power_types,
                    "standard_power_types": tug_power_policy.standard_power_types,
                    "higher_power_first_points": (
                        tug_power_policy.higher_power_first_points
                    ),
                    "alternative_total_points_threshold": (
                        tug_power_policy.alternative_total_points_threshold
                    ),
                    "alternative_higher_power_first_points": (
                        tug_power_policy.alternative_higher_power_first_points
                    ),
                    "higher_power_va": tug_power_policy.higher_power_va.valor,
                    "standard_power_va": tug_power_policy.standard_power_va.valor,
                },
            },
        },
        "specific_loads": {
            "supported_types": frozenset(
                {TipoCarga.TUE, TipoCarga.EQUIPAMENTO_ESPECIFICO}
            ),
            "formulas": (
                "P_carga_total = P_unitaria * quantidade",
                "P_especificas = soma(P_carga_total_i)",
            ),
            "reference": _reference_payload(SPECIFIC_LOAD_TOTAL),
            "power_input": "apparent_unit_power_va",
            "automatic_w_to_va_conversion": False,
        },
        "load_forecast": {
            "formulas": {
                "environment_without_specific_loads": (
                    "P_total = P_iluminacao + P_tug"
                ),
                "environment_with_specific_loads": (
                    "P_total = P_iluminacao + P_tug + P_especificas"
                ),
                "project": "P_projeto = soma(P_ambiente_i)",
            },
            "references": (
                _reference_payload(LOAD_FORECAST_AGGREGATION),
                _reference_payload(PROJECT_LOAD_FORECAST_AGGREGATION),
            ),
        },
        "circuit_division": {
            "formulas": (
                "P_circuito = soma(P_carga_i)",
                "P_circuitos_total = soma(P_circuito_i)",
            ),
            "reference": _reference_payload(CIRCUIT_DIVISION_LOGICAL_GROUPING),
            "parameters": {
                "lighting_circuit_type": (circuit_policy.lighting_circuit_type.value),
                "tug_circuit_type": circuit_policy.tug_circuit_type.value,
                "specific_load_circuit_type": (
                    circuit_policy.specific_load_circuit_type.value
                ),
                "group_lighting_in_single_circuit": (
                    circuit_policy.group_lighting_in_single_circuit
                ),
                "separate_cooking_service_tug": (
                    circuit_policy.separate_cooking_service_tug
                ),
                "cooking_service_types": (tug_quantity_policy.cooking_service_types),
                "one_specific_load_per_circuit": (
                    circuit_policy.one_specific_load_per_circuit
                ),
                "supported_declared_load_types": frozenset(
                    {
                        TipoCarga.ILUMINACAO,
                        TipoCarga.TUG,
                        TipoCarga.TUE,
                        TipoCarga.EQUIPAMENTO_ESPECIFICO,
                    }
                ),
                "technical_order": "project_environment_and_load_order",
            },
            "identification": {
                "lighting": "CIR-ILU-01",
                "tug_general": "CIR-TUG-GER-01",
                "tug_cooking_service": "CIR-TUG-CS-01",
                "specific_prefix": "CIR-ESP-",
                "specific_index_width": 2,
            },
        },
        "apparent_current": {
            "formula": "I = S / U",
            "reference": _reference_payload(CIRCUIT_APPARENT_CURRENT),
            "voltage_resolution": {
                "precedence": (
                    "circuito",
                    "cargas_associadas_unanimes",
                    "projeto",
                ),
                "associated_loads_requirement": (
                    "tensoes_declaradas_devem_ser_unanimes"
                ),
                "errors": {
                    "unresolved": (
                        "tensao insuficiente para calcular corrente do circuito "
                        "{identificacao}."
                    ),
                    "divergent_associated_loads": (
                        "circuito possui tensoes declaradas divergentes nas cargas "
                        "associadas: {identificacao}."
                    ),
                },
            },
        },
        "operational_numeric_limits": {
            "maximum_significant_digits": SAFE_DECIMAL_MAX_SIGNIFICANT_DIGITS,
            "minimum_stored_exponent": SAFE_DECIMAL_MIN_EXPONENT,
            "maximum_stored_exponent": SAFE_DECIMAL_MAX_EXPONENT,
            "minimum_adjusted_exponent": SAFE_DECIMAL_MIN_ADJUSTED_EXPONENT,
            "maximum_adjusted_exponent": SAFE_DECIMAL_MAX_ADJUSTED_EXPONENT,
            "maximum_fixed_characters": SAFE_DECIMAL_MAX_FIXED_CHARACTERS,
            "maximum_load_quantity": MAX_LOAD_QUANTITY,
            "classification": "computational_safety_not_normative",
        },
    }


def _reference_payload(reference: StandardReference) -> dict[str, object]:
    return {
        "code": reference.codigo,
        "source": reference.fonte,
        "title": reference.titulo,
        "version": reference.versao,
        "source_edition": reference.edicao_fonte,
        "note": reference.nota,
    }


_RESIDENTIAL_RULESET_CANONICAL_PAYLOAD = canonical_json_bytes(
    build_residential_ruleset_payload()
)
RESIDENTIAL_RULESET_CONTENT_HASH = sha256(
    _RESIDENTIAL_RULESET_CANONICAL_PAYLOAD
).hexdigest()
RESIDENTIAL_RULESET_MANIFEST = RulesetManifest(
    manifest_schema_version=RULESET_MANIFEST_SCHEMA_VERSION,
    ruleset_id=RULESET_ID,
    ruleset_version=POLICY_VERSION,
    source_reference=RULESET_SOURCE_REFERENCE,
    source_revision=RULESET_SOURCE_REVISION,
    ruleset_payload_schema_version=RULESET_PAYLOAD_SCHEMA_VERSION,
    content_hash_algorithm=SHA256_ALGORITHM,
    content_hash=RESIDENTIAL_RULESET_CONTENT_HASH,
    status=RulesetStatus.DRAFT,
)


__all__ = [
    "RESIDENTIAL_RULESET_CAPABILITIES",
    "RESIDENTIAL_RULESET_CONTENT_HASH",
    "RESIDENTIAL_RULESET_MANIFEST",
    "RULESET_ID",
    "RULESET_MANIFEST_SCHEMA_VERSION",
    "RULESET_PAYLOAD_SCHEMA_VERSION",
    "build_residential_ruleset_payload",
]
