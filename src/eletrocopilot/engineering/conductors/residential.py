"""Residential preliminary conductor sizing."""

from __future__ import annotations

from dataclasses import dataclass

from eletrocopilot.domain.entities import CriteriosInstalacaoCondutor
from eletrocopilot.domain.value_objects import BitolaCondutorMM2, CorrenteA
from eletrocopilot.engineering._ledger import applied_rule_from_reference
from eletrocopilot.engineering.conductors.preparation import (
    ConductorSizingPreparationResult,
)
from eletrocopilot.engineering.exceptions import EngineeringCalculationError
from eletrocopilot.engineering.memorial import (
    CalculationLedger,
    CalculationStep,
    Formula,
    LedgerValue,
)
from eletrocopilot.standards.nbr5410.conductors import ConductorAmpacityRow
from eletrocopilot.standards.nbr5410.residential import (
    RESIDENTIAL_CONDUCTOR_PRELIMINARY_SIZING_POLICY,
    ResidentialConductorPreliminarySizingPolicy,
)


@dataclass(frozen=True, slots=True)
class PreliminaryConductorSizingResult:
    """Preliminary conductor section selected from a parametrized policy."""

    identificacao_circuito: str
    corrente_a: CorrenteA
    criterios: CriteriosInstalacaoCondutor
    secao_preliminar: BitolaCondutorMM2
    linha_capacidade: ConductorAmpacityRow
    limitacoes_aplicaveis: tuple[str, ...]
    ledger: CalculationLedger


def dimensionar_condutor_preliminar(
    preparacao: ConductorSizingPreparationResult,
    *,
    policy: ResidentialConductorPreliminarySizingPolicy = (
        RESIDENTIAL_CONDUCTOR_PRELIMINARY_SIZING_POLICY
    ),
    permitir_dados_demonstrativos: bool = False,
) -> PreliminaryConductorSizingResult:
    """Select a preliminary conductor section from a parametrized policy."""

    _validate_preparation(preparacao)
    _validate_policy(policy, permitir_dados_demonstrativos)

    compatible_rows = _find_compatible_rows(preparacao.criterios, policy)
    selected_row = _select_first_row_that_supports_current(
        compatible_rows,
        preparacao,
    )
    ledger = CalculationLedger(
        contexto=(
            "Dimensionamento preliminar de condutor - "
            f"{preparacao.corrente_circuito.identificacao}"
        )
    )
    step = _build_sizing_step(preparacao, policy, selected_row)

    return PreliminaryConductorSizingResult(
        identificacao_circuito=preparacao.corrente_circuito.identificacao,
        corrente_a=preparacao.corrente_circuito.corrente,
        criterios=preparacao.criterios,
        secao_preliminar=selected_row.secao,
        linha_capacidade=selected_row,
        limitacoes_aplicaveis=policy.limitacoes,
        ledger=ledger.with_step(step),
    )


def _validate_preparation(preparacao: ConductorSizingPreparationResult) -> None:
    if not isinstance(preparacao, ConductorSizingPreparationResult):
        msg = (
            "preparacao deve ser uma instancia de " "ConductorSizingPreparationResult."
        )
        raise EngineeringCalculationError(msg)

    if preparacao.secao_condutor_selecionada_mm2 is not None:
        msg = "preparacao nao deve conter secao de condutor ja selecionada."
        raise EngineeringCalculationError(msg)

    if not isinstance(preparacao.criterios, CriteriosInstalacaoCondutor):
        msg = (
            "preparacao deve conter uma instancia valida de "
            "CriteriosInstalacaoCondutor."
        )
        raise EngineeringCalculationError(msg)


def _validate_policy(
    policy: ResidentialConductorPreliminarySizingPolicy,
    permitir_dados_demonstrativos: bool,
) -> None:
    if not isinstance(policy, ResidentialConductorPreliminarySizingPolicy):
        msg = (
            "policy deve ser uma instancia de "
            "ResidentialConductorPreliminarySizingPolicy."
        )
        raise EngineeringCalculationError(msg)

    if not policy.linhas_capacidade:
        msg = (
            "politica de dimensionamento preliminar nao possui tabela de "
            "capacidade parametrizada."
        )
        raise EngineeringCalculationError(msg)

    missing_groups = policy.parametros_condutor.missing_required_parameter_groups()
    if missing_groups:
        msg = (
            "parametrizacao de condutores incompleta: " f"{', '.join(missing_groups)}."
        )
        raise EngineeringCalculationError(msg)

    allows_professional_use = policy.parametros_condutor.allows_professional_use()
    if policy.dados_oficiais_parametrizados and not allows_professional_use:
        msg = (
            "politica oficial de condutores possui parametrizacao incompleta "
            "ou dados sem validade profissional."
        )
        raise EngineeringCalculationError(msg)

    if (
        not policy.dados_oficiais_parametrizados or not allows_professional_use
    ) and not permitir_dados_demonstrativos:
        msg = (
            "politica contem dados demonstrativos ou nao oficiais; habilite "
            "permitir_dados_demonstrativos apenas para testes ou simulacoes."
        )
        raise EngineeringCalculationError(msg)


def _find_compatible_rows(
    criterios: CriteriosInstalacaoCondutor,
    policy: ResidentialConductorPreliminarySizingPolicy,
) -> tuple[ConductorAmpacityRow, ...]:
    rows = tuple(
        row
        for row in policy.linhas_capacidade
        if row.material == criterios.material
        and row.tipo_isolacao == criterios.tipo_isolacao
        and row.metodo_instalacao == criterios.metodo_instalacao
        and row.numero_condutores_carregados == criterios.numero_condutores_carregados
        and row.tipo_instalacao == criterios.tipo_instalacao
    )

    if not rows:
        msg = "nao ha linhas de capacidade compativeis com os criterios informados."
        raise EngineeringCalculationError(msg)

    return tuple(sorted(rows, key=lambda row: row.secao.valor))


def _select_first_row_that_supports_current(
    rows: tuple[ConductorAmpacityRow, ...],
    preparacao: ConductorSizingPreparationResult,
) -> ConductorAmpacityRow:
    corrente = preparacao.corrente_circuito.corrente
    for row in rows:
        if row.capacidade_corrente.valor >= corrente.valor:
            return row

    msg = (
        "corrente do circuito excede a maior capacidade parametrizada "
        f"compativel: {preparacao.corrente_circuito.identificacao}."
    )
    raise EngineeringCalculationError(msg)


def _build_sizing_step(
    preparacao: ConductorSizingPreparationResult,
    policy: ResidentialConductorPreliminarySizingPolicy,
    selected_row: ConductorAmpacityRow,
) -> CalculationStep:
    current = preparacao.corrente_circuito.corrente
    return CalculationStep(
        titulo=(
            "Selecao preliminar de condutor para o circuito "
            f"{preparacao.corrente_circuito.identificacao}"
        ),
        entradas=(
            LedgerValue(
                nome="identificacao do circuito",
                valor=preparacao.corrente_circuito.identificacao,
            ),
            LedgerValue.from_quantity("corrente do circuito", current),
            LedgerValue(
                nome="material do condutor", valor=preparacao.criterios.material.value
            ),
            LedgerValue(
                nome="tipo de isolacao", valor=preparacao.criterios.tipo_isolacao.value
            ),
            LedgerValue(
                nome="metodo de instalacao",
                valor=preparacao.criterios.metodo_instalacao.value,
            ),
            LedgerValue(
                nome="numero de condutores carregados",
                valor=preparacao.criterios.numero_condutores_carregados.value,
            ),
            LedgerValue(
                nome="tipo de instalacao",
                valor=preparacao.criterios.tipo_instalacao.value,
            ),
            LedgerValue.from_quantity(
                "capacidade da linha selecionada",
                selected_row.capacidade_corrente,
            ),
            LedgerValue.from_quantity(
                "secao preliminar selecionada", selected_row.secao
            ),
            LedgerValue(nome="fonte dos dados", valor=selected_row.fonte_dados),
            LedgerValue(
                nome="dados profissionais",
                valor="sim" if selected_row.dados_profissionais else "nao",
            ),
            LedgerValue(
                nome="limitacoes aplicaveis",
                valor=", ".join(policy.limitacoes),
            ),
        ),
        formula=Formula(
            expressao="selecionar menor secao com Iz >= Ib",
            variaveis=("Iz", "Ib"),
            descricao=(
                "Ib e a corrente do circuito; Iz e a capacidade parametrizada "
                "da linha de condutor."
            ),
        ),
        regras_aplicadas=(applied_rule_from_reference(policy.reference),),
        resultado=LedgerValue.from_quantity(
            "secao preliminar selecionada",
            selected_row.secao,
        ),
        justificativa_tecnica=(
            "A menor secao compativel cuja capacidade parametrizada atende a "
            "corrente do circuito foi selecionada de forma preliminar. Esta "
            "etapa nao verifica queda de tensao, disjuntor, curto-circuito, "
            "DR, DPS ou eletrodutos."
        ),
    )
