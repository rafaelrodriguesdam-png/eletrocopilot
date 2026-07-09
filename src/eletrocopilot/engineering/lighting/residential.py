"""Residential lighting load forecast algorithms."""

from __future__ import annotations

from dataclasses import dataclass

from eletrocopilot.domain.value_objects import AreaM2, PotenciaVA
from eletrocopilot.engineering._ledger import applied_rule_from_reference
from eletrocopilot.engineering.memorial import (
    CalculationLedger,
    CalculationStep,
    Formula,
    LedgerValue,
)
from eletrocopilot.standards.nbr5410.residential import (
    LIGHTING_MINIMUM_POWER_POLICY,
    LightingMinimumPowerPolicy,
)


@dataclass(frozen=True, slots=True)
class LightingLoadResult:
    """Minimum lighting apparent power and its calculation ledger."""

    potencia: PotenciaVA
    ledger: CalculationLedger


def calcular_potencia_minima_iluminacao(
    area: AreaM2,
    *,
    ledger: CalculationLedger | None = None,
    policy: LightingMinimumPowerPolicy = LIGHTING_MINIMUM_POWER_POLICY,
) -> LightingLoadResult:
    """Calculate minimum lighting load for a residential environment."""

    calculation_ledger = ledger or CalculationLedger(
        contexto="Previsao de carga de iluminacao residencial"
    )
    additional_blocks = _count_complete_area_blocks(
        area=area,
        base_area=policy.base_area,
        block_size=policy.additional_area_block,
    )
    potencia = PotenciaVA(
        policy.base_power.valor
        + policy.additional_power_per_block.valor * additional_blocks
    )

    step = CalculationStep(
        titulo="Potencia minima de iluminacao",
        entradas=(
            LedgerValue.from_quantity("area do ambiente", area),
            LedgerValue.from_quantity("area base", policy.base_area),
            LedgerValue.from_quantity("potencia base", policy.base_power),
            LedgerValue.from_quantity(
                "bloco adicional de area",
                policy.additional_area_block,
            ),
            LedgerValue.from_quantity(
                "potencia adicional por bloco",
                policy.additional_power_per_block,
            ),
            LedgerValue.from_integer(
                nome="quantidade de blocos adicionais inteiros",
                value=additional_blocks,
            ),
        ),
        formula=Formula(
            expressao=(
                "n_blocos = floor(max(A - A_base, 0) / A_bloco); "
                "P_iluminacao = P_base + n_blocos * P_adicional"
            ),
            variaveis=(
                "A",
                "A_base",
                "A_bloco",
                "P_base",
                "n_blocos",
                "P_adicional",
            ),
        ),
        regras_aplicadas=(
            applied_rule_from_reference(
                policy.reference,
                justificativa=(
                    "Aplicada previsao minima de iluminacao residencial. "
                    "Blocos adicionais sao contados apenas quando completos."
                ),
            ),
        ),
        resultado=LedgerValue.from_quantity("potencia minima de iluminacao", potencia),
        justificativa_tecnica=(
            "A potencia minima de iluminacao foi calculada a partir da area "
            "do ambiente e dos parametros normativos configurados."
        ),
    )

    return LightingLoadResult(
        potencia=potencia,
        ledger=calculation_ledger.with_step(step),
    )


def _count_complete_area_blocks(
    *,
    area: AreaM2,
    base_area: AreaM2,
    block_size: AreaM2,
) -> int:
    if area.valor <= base_area.valor:
        return 0

    excess_area = area.valor - base_area.valor
    return int(excess_area // block_size.valor)
