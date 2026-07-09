"""Tests for calculation ledger models."""

from dataclasses import FrozenInstanceError
from datetime import datetime
from decimal import Decimal
from typing import cast

import pytest

from eletrocopilot.domain.exceptions import DomainValidationError
from eletrocopilot.domain.value_objects import AreaM2, PotenciaVA
from eletrocopilot.engineering._ledger import applied_rule_from_reference
from eletrocopilot.engineering.memorial import (
    AppliedRule,
    CalculationLedger,
    CalculationStep,
    Formula,
    LedgerValue,
)
from eletrocopilot.standards.nbr5410.references import StandardReference


def test_cria_valor_do_ledger_a_partir_de_grandeza() -> None:
    value = LedgerValue.from_quantity(
        "area do ambiente",
        AreaM2(Decimal("12.5")),
        descricao="Entrada declarada pelo usuario",
    )

    assert value.nome == "area do ambiente"
    assert value.valor == Decimal("12.5")
    assert value.unidade == "m2"
    assert value.descricao == "Entrada declarada pelo usuario"


def test_cria_valor_numerico_do_ledger_a_partir_de_inteiro() -> None:
    value = LedgerValue.from_integer(
        "quantidade de pontos",
        3,
        unidade="pontos",
    )

    assert value.valor == Decimal("3")
    assert value.unidade == "pontos"


@pytest.mark.parametrize("value", [True, Decimal("1"), "1"])
def test_from_integer_rejeita_valor_que_nao_seja_int(value: object) -> None:
    with pytest.raises(DomainValidationError):
        LedgerValue.from_integer(
            "quantidade",
            cast(int, value),
        )


def test_cria_passo_com_formula_regra_resultado_e_justificativa() -> None:
    entrada = LedgerValue.from_quantity("potencia", PotenciaVA(Decimal("100")))
    formula = Formula(
        expressao="resultado = entrada",
        variaveis=("entrada",),
        descricao="Formula placeholder sem calculo eletrico.",
    )
    regra = AppliedRule(
        codigo="POLICY-001",
        fonte="EletroCopilot",
        titulo="Politica interna de rastreabilidade",
        versao="0.1",
        edicao_fonte="Documento interno 2026-07",
    )
    resultado = LedgerValue(nome="resultado", valor=Decimal("100"), unidade="VA")

    step = CalculationStep(
        titulo="Registrar potencia declarada",
        entradas=(entrada,),
        formula=formula,
        regras_aplicadas=(regra,),
        resultado=resultado,
        justificativa_tecnica="Registrar valor informado sem executar calculo.",
    )

    assert step.titulo == "Registrar potencia declarada"
    assert step.entradas == (entrada,)
    assert step.formula == formula
    assert step.regras_aplicadas == (regra,)
    assert step.regras_aplicadas[0].edicao_fonte == "Documento interno 2026-07"
    assert step.resultado == resultado


def test_converte_referencia_e_preserva_edicao_da_fonte() -> None:
    reference = StandardReference(
        codigo="REF-001",
        fonte="Fonte tecnica",
        titulo="Regra de teste",
        versao="Politica 1.0",
        edicao_fonte="Edicao validada",
    )

    rule = applied_rule_from_reference(reference)

    assert rule.codigo == reference.codigo
    assert rule.versao == reference.versao
    assert rule.edicao_fonte == "Edicao validada"


def test_ledger_eh_imutavel_e_adiciona_passo_retornando_novo_ledger() -> None:
    ledger = CalculationLedger(contexto="Projeto residencial")
    step = CalculationStep(
        titulo="Entrada",
        entradas=(LedgerValue(nome="ambiente", valor="Sala"),),
        justificativa_tecnica="Registrar entrada textual.",
    )

    updated = ledger.with_step(step)

    assert ledger.passos == ()
    assert updated.passos == (step,)
    assert updated.id == ledger.id

    with pytest.raises(FrozenInstanceError):
        updated.contexto = "Outro"  # type: ignore[misc]


def test_ledger_rejeita_passo_duplicado() -> None:
    step = CalculationStep(
        titulo="Entrada",
        entradas=(LedgerValue(nome="ambiente", valor="Sala"),),
        justificativa_tecnica="Registrar entrada textual.",
    )

    with pytest.raises(DomainValidationError):
        CalculationLedger(contexto="Projeto", passos=(step, step))


def test_formula_rejeita_expressao_vazia() -> None:
    with pytest.raises(DomainValidationError):
        Formula(expressao=" ")


def test_passo_rejeita_data_sem_timezone() -> None:
    with pytest.raises(DomainValidationError):
        CalculationStep(
            titulo="Entrada",
            entradas=(LedgerValue(nome="ambiente", valor="Sala"),),
            justificativa_tecnica="Registrar entrada textual.",
            criado_em=datetime(2026, 7, 7),
        )


def test_step_rejeita_objeto_de_entrada_invalido() -> None:
    with pytest.raises(DomainValidationError):
        CalculationStep(
            titulo="Entrada",
            entradas=cast(tuple[LedgerValue, ...], ("valor bruto",)),
            justificativa_tecnica="Registrar entrada textual.",
        )


def test_step_rejeita_formula_invalida() -> None:
    with pytest.raises(DomainValidationError):
        CalculationStep(
            titulo="Entrada",
            entradas=(LedgerValue(nome="ambiente", valor="Sala"),),
            formula=cast(Formula, object()),
            justificativa_tecnica="Registrar entrada textual.",
        )


def test_step_rejeita_resultado_invalido() -> None:
    with pytest.raises(DomainValidationError):
        CalculationStep(
            titulo="Entrada",
            entradas=(LedgerValue(nome="ambiente", valor="Sala"),),
            resultado=cast(LedgerValue, object()),
            justificativa_tecnica="Registrar entrada textual.",
        )


def test_ledger_rejeita_with_step_invalido() -> None:
    ledger = CalculationLedger(contexto="Projeto residencial")

    with pytest.raises(DomainValidationError):
        ledger.with_step(cast(CalculationStep, object()))


def test_ledger_value_rejeita_valor_nao_finito() -> None:
    with pytest.raises(DomainValidationError):
        LedgerValue(nome="valor", valor=Decimal("NaN"))


def test_ledger_value_rejeita_booleano() -> None:
    with pytest.raises(DomainValidationError):
        LedgerValue(nome="valor", valor=cast(Decimal | str, True))


def test_ledger_value_rejeita_valor_nao_numerico() -> None:
    with pytest.raises(DomainValidationError):
        LedgerValue(nome="valor", valor=cast(Decimal | str, object()))


def test_formula_rejeita_variaveis_como_texto_solto() -> None:
    with pytest.raises(DomainValidationError):
        Formula(expressao="x = y", variaveis=cast(tuple[str, ...], "x"))


def test_ledger_rejeita_passos_como_texto_solto() -> None:
    with pytest.raises(DomainValidationError):
        CalculationLedger(
            contexto="Projeto",
            passos=cast(tuple[CalculationStep, ...], "passos"),
        )


def test_applied_rule_rejeita_codigo_vazio() -> None:
    with pytest.raises(DomainValidationError):
        AppliedRule(codigo=" ", fonte="EletroCopilot")
