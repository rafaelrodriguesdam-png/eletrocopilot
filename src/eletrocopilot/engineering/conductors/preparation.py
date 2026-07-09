"""Preparation models for future conductor sizing."""

from __future__ import annotations

from dataclasses import dataclass

from eletrocopilot.domain.entities import CriteriosInstalacaoCondutor
from eletrocopilot.domain.value_objects import BitolaCondutorMM2
from eletrocopilot.engineering._ledger import applied_rule_from_reference
from eletrocopilot.engineering.currents import CircuitCurrentResult
from eletrocopilot.engineering.exceptions import EngineeringCalculationError
from eletrocopilot.engineering.memorial import (
    CalculationLedger,
    CalculationStep,
    Formula,
    LedgerValue,
)
from eletrocopilot.standards.nbr5410.references import (
    CONDUCTOR_SIZING_PREPARATION,
)


@dataclass(frozen=True, slots=True)
class ConductorSizingPreparationResult:
    """Circuit data prepared for a future conductor sizing phase."""

    corrente_circuito: CircuitCurrentResult
    criterios: CriteriosInstalacaoCondutor
    secao_condutor_selecionada_mm2: BitolaCondutorMM2 | None
    ledger: CalculationLedger


def preparar_dimensionamento_condutor(
    corrente_circuito: CircuitCurrentResult,
    criterios: CriteriosInstalacaoCondutor,
) -> ConductorSizingPreparationResult:
    """Associate installation criteria to a circuit current without sizing cable."""

    if not isinstance(corrente_circuito, CircuitCurrentResult):
        msg = "corrente_circuito deve ser uma instancia de CircuitCurrentResult."
        raise EngineeringCalculationError(msg)

    if not isinstance(criterios, CriteriosInstalacaoCondutor):
        msg = "criterios deve ser uma instancia de CriteriosInstalacaoCondutor."
        raise EngineeringCalculationError(msg)

    ledger = CalculationLedger(
        contexto=(
            "Preparacao para dimensionamento de condutor - "
            f"{corrente_circuito.identificacao}"
        )
    )
    step = _build_preparation_step(corrente_circuito, criterios)

    return ConductorSizingPreparationResult(
        corrente_circuito=corrente_circuito,
        criterios=criterios,
        secao_condutor_selecionada_mm2=None,
        ledger=ledger.with_step(step),
    )


def _build_preparation_step(
    corrente_circuito: CircuitCurrentResult,
    criterios: CriteriosInstalacaoCondutor,
) -> CalculationStep:
    return CalculationStep(
        titulo=(
            "Preparacao dos dados de instalacao para o circuito "
            f"{corrente_circuito.identificacao}"
        ),
        entradas=(
            LedgerValue(
                nome="identificacao do circuito", valor=corrente_circuito.identificacao
            ),
            LedgerValue(nome="tipo do circuito", valor=corrente_circuito.tipo.value),
            LedgerValue.from_quantity(
                "corrente aparente do circuito",
                corrente_circuito.corrente,
            ),
            LedgerValue.from_quantity(
                "potencia total do circuito",
                corrente_circuito.potencia_total,
            ),
            LedgerValue.from_quantity("tensao do circuito", corrente_circuito.tensao),
            LedgerValue(nome="material do condutor", valor=criterios.material.value),
            LedgerValue(nome="tipo de isolacao", valor=criterios.tipo_isolacao.value),
            LedgerValue(
                nome="metodo de instalacao",
                valor=criterios.metodo_instalacao.value,
            ),
            LedgerValue(
                nome="numero de condutores carregados",
                valor=criterios.numero_condutores_carregados.value,
            ),
            LedgerValue(
                nome="tipo de instalacao", valor=criterios.tipo_instalacao.value
            ),
            LedgerValue(
                nome="temperatura ambiente",
                valor=criterios.temperatura_ambiente_c,
                unidade="C",
            ),
            LedgerValue.from_integer(
                "agrupamento de circuitos",
                criterios.agrupamento_circuitos,
            ),
            *_optional_inputs(criterios),
        ),
        formula=Formula(
            expressao="sem selecao de secao nesta fase",
            variaveis=(),
            descricao=(
                "A Fase 6 apenas organiza entradas para a futura etapa de "
                "dimensionamento de condutores."
            ),
        ),
        regras_aplicadas=(applied_rule_from_reference(CONDUCTOR_SIZING_PREPARATION),),
        resultado=LedgerValue(
            nome="secao de condutor selecionada",
            valor="nao calculada nesta fase",
            unidade="mm2",
        ),
        justificativa_tecnica=(
            "Os criterios de instalacao foram associados ao circuito para "
            "permitir dimensionamento futuro. Nenhuma bitola foi selecionada."
        ),
    )


def _optional_inputs(
    criterios: CriteriosInstalacaoCondutor,
) -> tuple[LedgerValue, ...]:
    values: list[LedgerValue] = []
    if criterios.comprimento_m is not None:
        values.append(
            LedgerValue.from_quantity(
                "comprimento do circuito",
                criterios.comprimento_m,
            )
        )

    if criterios.criterios_normativos_aplicaveis:
        values.append(
            LedgerValue(
                nome="criterios normativos aplicaveis",
                valor=", ".join(criterios.criterios_normativos_aplicaveis),
            )
        )

    return tuple(values)
