from collections.abc import Callable
from dataclasses import FrozenInstanceError, replace
from decimal import Decimal, localcontext
from typing import Any, cast

import pytest

from eletrocopilot.domain.entities import (
    Ambiente,
    LigacaoCircuito,
    Projeto,
    SistemaAlimentacao,
)
from eletrocopilot.domain.enums import (
    FaseAlimentacao,
    OrigemDadosAlimentacao,
    TipoAmbiente,
    TipoCircuito,
)
from eletrocopilot.domain.value_objects import (
    AreaM2,
    CorrenteA,
    PerimetroM,
    PotenciaVA,
    TensaoV,
)
from eletrocopilot.engineering.balancing import (
    PhaseCurrent,
    PhaseCurrentAggregationResult,
    agregar_correntes_por_fase,
)
from eletrocopilot.engineering.circuits import (
    AssociacaoLigacaoCircuito,
    criar_plano_ligacoes_circuitos,
    dividir_circuitos_residenciais,
    plano_ligacoes_esta_atualizado,
)
from eletrocopilot.engineering.currents import (
    CircuitConnectionPlanCurrentResult,
    CircuitCurrentResult,
    calcular_correntes_plano_ligacoes_circuitos,
)
from eletrocopilot.engineering.exceptions import EngineeringCalculationError
from eletrocopilot.engineering.memorial import CalculationLedger


def _project() -> Projeto:
    return Projeto(
        nome="Casa",
        tensao_padrao_v=TensaoV(Decimal("127")),
        ambientes=[
            Ambiente(
                nome="Sala",
                tipo=TipoAmbiente.SALA,
                area_m2=AreaM2(Decimal("12")),
                perimetro_m=PerimetroM(Decimal("14")),
            ),
        ],
    )


def _system(
    phases: tuple[FaseAlimentacao, ...] = (
        FaseAlimentacao.FASE_1,
        FaseAlimentacao.FASE_2,
    ),
) -> SistemaAlimentacao:
    return SistemaAlimentacao(
        fases_disponiveis=phases,
        neutro_disponivel=True,
        tensao_fase_neutro_v=TensaoV(Decimal("127")),
        tensao_fase_fase_v=TensaoV(Decimal("220")) if len(phases) > 1 else None,
        origem_dados=OrigemDadosAlimentacao.DECLARADA_USUARIO,
    )


def _plan_and_result(
    phases: tuple[FaseAlimentacao, ...],
    connections: tuple[LigacaoCircuito, ...],
) -> tuple[Any, Any, Any, Any]:
    system = _system(phases)
    division = dividir_circuitos_residenciais(_project())
    circuits = division.circuitos[: len(connections)]
    associations = tuple(
        AssociacaoLigacaoCircuito(c.identificacao, connection)
        for c, connection in zip(circuits, connections, strict=True)
    )
    plan = criar_plano_ligacoes_circuitos(
        divisao=division, sistema=system, associacoes=associations
    )
    result = calcular_correntes_plano_ligacoes_circuitos(
        division, plano=plan, sistema=system
    )
    return division, system, plan, result


def _one_phase(fase: FaseAlimentacao = FaseAlimentacao.FASE_1) -> LigacaoCircuito:
    return LigacaoCircuito((fase,), True)


def _two_phase() -> LigacaoCircuito:
    return LigacaoCircuito((FaseAlimentacao.FASE_1, FaseAlimentacao.FASE_2), False)


def test_monofasico_1fn() -> None:
    division, system, plan, result = _plan_and_result(
        (FaseAlimentacao.FASE_1,), (_one_phase(),)
    )
    aggregated = agregar_correntes_por_fase(
        division, plano=plan, sistema=system, resultado_correntes=result
    )
    assert aggregated.fases == (
        replace(
            aggregated.fases[0], corrente=CorrenteA(result.circuitos[0].corrente.valor)
        ),
    )


def test_dois_circuitos_na_mesma_fase_somam() -> None:
    division, system, plan, result = _plan_and_result(
        (FaseAlimentacao.FASE_1, FaseAlimentacao.FASE_2), (_one_phase(), _one_phase())
    )
    aggregated = agregar_correntes_por_fase(
        division, plano=plan, sistema=system, resultado_correntes=result
    )
    assert aggregated.fases[0].corrente.valor == sum(
        (item.corrente.valor for item in result.circuitos), Decimal()
    )


def test_fases_distintas_ficam_separadas() -> None:
    division, system, plan, result = _plan_and_result(
        (FaseAlimentacao.FASE_1, FaseAlimentacao.FASE_2),
        (_one_phase(), _one_phase(FaseAlimentacao.FASE_2)),
    )
    aggregated = agregar_correntes_por_fase(
        division, plano=plan, sistema=system, resultado_correntes=result
    )
    assert tuple(item.corrente.valor for item in aggregated.fases) == tuple(
        item.corrente.valor for item in result.circuitos
    )


def test_2f_contribui_integralmente_para_as_duas_fases() -> None:
    division, system, plan, result = _plan_and_result(
        (FaseAlimentacao.FASE_1, FaseAlimentacao.FASE_2), (_two_phase(),)
    )
    aggregated = agregar_correntes_por_fase(
        division, plano=plan, sistema=system, resultado_correntes=result
    )
    current = result.circuitos[0].corrente.valor
    assert aggregated.fases[0].corrente.valor == current
    assert aggregated.fases[1].corrente.valor == current


def test_fase_sem_carga_e_zero_e_ordem_canonica() -> None:
    division, system, plan, result = _plan_and_result(
        (FaseAlimentacao.FASE_1, FaseAlimentacao.FASE_2, FaseAlimentacao.FASE_3),
        (_one_phase(FaseAlimentacao.FASE_2),),
    )
    aggregated = agregar_correntes_por_fase(
        division, plano=plan, sistema=system, resultado_correntes=result
    )
    assert tuple(item.fase for item in aggregated.fases) == (
        FaseAlimentacao.FASE_1,
        FaseAlimentacao.FASE_2,
        FaseAlimentacao.FASE_3,
    )
    assert aggregated.fases[0].corrente.valor == Decimal("0")
    assert isinstance(aggregated.fases[0].corrente, CorrenteA)


def test_plano_parcial_preserva_pendentes() -> None:
    division, system, plan, result = _plan_and_result(
        (FaseAlimentacao.FASE_1,), (_one_phase(),)
    )
    aggregated = agregar_correntes_por_fase(
        division, plano=plan, sistema=system, resultado_correntes=result
    )
    assert aggregated.circuitos_pendentes == result.circuitos_pendentes
    assert len(aggregated.circuitos_pendentes) == len(division.circuitos) - 1


def test_ordem_das_associacoes_nao_muda_resultado() -> None:
    division, system, plan, result = _plan_and_result(
        (FaseAlimentacao.FASE_1, FaseAlimentacao.FASE_2), (_one_phase(), _two_phase())
    )
    reversed_plan = criar_plano_ligacoes_circuitos(
        divisao=division,
        sistema=system,
        associacoes=tuple(reversed(plan.associacoes)),
    )
    reversed_result = calcular_correntes_plano_ligacoes_circuitos(
        division, plano=reversed_plan, sistema=system
    )
    first = agregar_correntes_por_fase(
        division, plano=plan, sistema=system, resultado_correntes=result
    )
    second = agregar_correntes_por_fase(
        division,
        plano=reversed_plan,
        sistema=system,
        resultado_correntes=reversed_result,
    )
    assert first.fases == second.fases


def test_decimal_magnitudes_extremas_preservam_exatidao() -> None:
    division, system, plan, result = _plan_and_result(
        (FaseAlimentacao.FASE_1, FaseAlimentacao.FASE_2), (_one_phase(), _one_phase())
    )
    currents = tuple(
        replace(item, corrente=CorrenteA(value))
        for item, value in zip(
            result.circuitos,
            (Decimal("1E+100"), Decimal("1E-12")),
            strict=True,
        )
    )
    changed = replace(result, circuitos=currents)
    aggregated = agregar_correntes_por_fase(
        division, plano=plan, sistema=system, resultado_correntes=changed
    )
    with localcontext() as ctx:
        ctx.prec = 120
        expected_sum = Decimal("1E+100") + Decimal("1E-12")
    expected_literal = Decimal("1" + "0" * 100 + ".000000000001")
    assert aggregated.fases[0].corrente.valor == expected_sum
    assert aggregated.fases[0].corrente.valor == expected_literal


def test_decimal_inversao_ordem_magnitudes_invariante() -> None:
    division, system, plan, result = _plan_and_result(
        (FaseAlimentacao.FASE_1, FaseAlimentacao.FASE_2), (_one_phase(), _one_phase())
    )
    order_a = (Decimal("1E+100"), Decimal("1E-12"))
    order_b = (Decimal("1E-12"), Decimal("1E+100"))

    res_a = replace(
        result,
        circuitos=tuple(
            replace(item, corrente=CorrenteA(val))
            for item, val in zip(result.circuitos, order_a, strict=True)
        ),
    )
    res_b = replace(
        result,
        circuitos=tuple(
            replace(item, corrente=CorrenteA(val))
            for item, val in zip(result.circuitos, order_b, strict=True)
        ),
    )

    agg_a = agregar_correntes_por_fase(
        division, plano=plan, sistema=system, resultado_correntes=res_a
    )
    agg_b = agregar_correntes_por_fase(
        division, plano=plan, sistema=system, resultado_correntes=res_b
    )
    with localcontext() as ctx:
        ctx.prec = 120
        expected_sum = Decimal("1E+100") + Decimal("1E-12")
    assert agg_a.fases[0].corrente.valor == agg_b.fases[0].corrente.valor
    assert agg_a.fases[0].corrente.valor == expected_sum


def test_decimal_associacao_mesmas_magnitudes_circuitos_diferentes_mesma_fase() -> None:
    division, system, plan, result = _plan_and_result(
        (FaseAlimentacao.FASE_1, FaseAlimentacao.FASE_2), (_one_phase(), _one_phase())
    )
    # Circuito 1 com 1E+100, Circuito 2 com 1E-12
    res_1 = replace(
        result,
        circuitos=(
            replace(result.circuitos[0], corrente=CorrenteA(Decimal("1E+100"))),
            replace(result.circuitos[1], corrente=CorrenteA(Decimal("1E-12"))),
        ),
    )
    # Circuito 1 com 1E-12, Circuito 2 com 1E+100
    res_2 = replace(
        result,
        circuitos=(
            replace(result.circuitos[0], corrente=CorrenteA(Decimal("1E-12"))),
            replace(result.circuitos[1], corrente=CorrenteA(Decimal("1E+100"))),
        ),
    )
    agg_1 = agregar_correntes_por_fase(
        division, plano=plan, sistema=system, resultado_correntes=res_1
    )
    agg_2 = agregar_correntes_por_fase(
        division, plano=plan, sistema=system, resultado_correntes=res_2
    )
    assert agg_1.fases[0].corrente.valor == agg_2.fases[0].corrente.valor


def test_sistema_muda_tensao_mas_mantem_topologia_rejeita_resultado_antigo() -> None:
    division, _system_value, plan, result = _plan_and_result(
        (FaseAlimentacao.FASE_1,), (_one_phase(),)
    )
    changed_system = SistemaAlimentacao(
        fases_disponiveis=(FaseAlimentacao.FASE_1,),
        neutro_disponivel=True,
        tensao_fase_neutro_v=TensaoV(Decimal("120")),
        tensao_fase_fase_v=None,
        origem_dados=OrigemDadosAlimentacao.DECLARADA_USUARIO,
    )
    # Como a topologia (fases e neutro) permaneceu a mesma, o plano continua atualizado
    assert (
        plano_ligacoes_esta_atualizado(
            plan,
            divisao=division,
            sistema=changed_system,
        )
        is True
    )

    # Mas o resultado original foi calculado para 127 V e deve ser rejeitado por tensao
    with pytest.raises(
        EngineeringCalculationError,
        match="tensao no resultado incompativel",
    ):
        agregar_correntes_por_fase(
            division,
            plano=plan,
            sistema=changed_system,
            resultado_correntes=result,
        )


def test_resultado_com_tensao_incompativel_e_rejeitado() -> None:
    division, system, plan, result = _plan_and_result(
        (FaseAlimentacao.FASE_1,), (_one_phase(),)
    )
    # Tensão alterada para 220V quando a ligação 1F+N resolve para 127V
    forged_currents = (replace(result.circuitos[0], tensao=TensaoV(Decimal("220"))),)
    forged_result = replace(result, circuitos=forged_currents)
    with pytest.raises(
        EngineeringCalculationError,
        match="tensao no resultado incompativel",
    ):
        agregar_correntes_por_fase(
            division, plano=plan, sistema=system, resultado_correntes=forged_result
        )


def test_resultado_com_potencia_incompativel_e_rejeitado() -> None:
    division, system, plan, result = _plan_and_result(
        (FaseAlimentacao.FASE_1,), (_one_phase(),)
    )
    forged_currents = (
        replace(result.circuitos[0], potencia_total=PotenciaVA(Decimal("9999"))),
    )
    forged_result = replace(result, circuitos=forged_currents)
    with pytest.raises(
        EngineeringCalculationError,
        match="potencia do circuito incompativel",
    ):
        agregar_correntes_por_fase(
            division, plano=plan, sistema=system, resultado_correntes=forged_result
        )


def test_resultado_com_tipo_incompativel_e_rejeitado() -> None:
    division, system, plan, result = _plan_and_result(
        (FaseAlimentacao.FASE_1,), (_one_phase(),)
    )
    forged_currents = (replace(result.circuitos[0], tipo=TipoCircuito.USO_ESPECIFICO),)
    forged_result = replace(result, circuitos=forged_currents)
    with pytest.raises(
        EngineeringCalculationError,
        match="tipo do circuito incompativel",
    ):
        agregar_correntes_por_fase(
            division, plano=plan, sistema=system, resultado_correntes=forged_result
        )


def test_resultado_com_origem_tensao_invalida_e_rejeitado() -> None:
    division, system, plan, result = _plan_and_result(
        (FaseAlimentacao.FASE_1,), (_one_phase(),)
    )
    forged_currents = (replace(result.circuitos[0], origem_tensao="padrao_projeto"),)
    forged_result = replace(result, circuitos=forged_currents)
    with pytest.raises(
        EngineeringCalculationError,
        match="origem de tensao invalida",
    ):
        agregar_correntes_por_fase(
            division, plano=plan, sistema=system, resultado_correntes=forged_result
        )


def test_bloqueio_3f_real() -> None:
    system_3f = _system(
        (
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_2,
            FaseAlimentacao.FASE_3,
        )
    )
    division = dividir_circuitos_residenciais(_project())
    circuit_0 = division.circuitos[0]
    lig_3f = LigacaoCircuito(
        (
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_2,
            FaseAlimentacao.FASE_3,
        ),
        False,
    )
    plan_3f = criar_plano_ligacoes_circuitos(
        divisao=division,
        sistema=system_3f,
        associacoes=(AssociacaoLigacaoCircuito(circuit_0.identificacao, lig_3f),),
    )

    # Construir manualmente o CircuitCurrentResult compativel para alcancar
    # a validacao da agregacao
    current_result_3f = CircuitCurrentResult(
        identificacao=circuit_0.identificacao,
        tipo=circuit_0.tipo,
        potencia_total=circuit_0.potencia_total,
        tensao=TensaoV(Decimal("220")),
        corrente=CorrenteA(Decimal("10")),
        origem_tensao="ligacao_sistema_alimentacao",
        ledger=CalculationLedger(contexto="manual"),
    )
    pending_ids = tuple(c.identificacao for c in division.circuitos[1:])
    plan_result_3f = CircuitConnectionPlanCurrentResult(
        circuitos=(current_result_3f,),
        circuitos_pendentes=pending_ids,
        ledger=CalculationLedger(contexto="manual"),
    )

    with pytest.raises(
        EngineeringCalculationError,
        match="agregacao de corrente trifasica ainda nao e suportada",
    ):
        agregar_correntes_por_fase(
            division,
            plano=plan_3f,
            sistema=system_3f,
            resultado_correntes=plan_result_3f,
        )


def test_bloqueio_multifase_com_neutro() -> None:
    system_2f = _system(
        (
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_2,
        )
    )
    division = dividir_circuitos_residenciais(_project())
    circuit_0 = division.circuitos[0]
    lig_2fn = LigacaoCircuito(
        (
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_2,
        ),
        True,
    )
    # Criar plano com 2F+N (que e aceito na estrutura do plano mas rejeitado
    # na agregacao)
    plan_2fn = criar_plano_ligacoes_circuitos(
        divisao=division,
        sistema=system_2f,
        associacoes=(AssociacaoLigacaoCircuito(circuit_0.identificacao, lig_2fn),),
    )
    current_result_2fn = CircuitCurrentResult(
        identificacao=circuit_0.identificacao,
        tipo=circuit_0.tipo,
        potencia_total=circuit_0.potencia_total,
        tensao=TensaoV(Decimal("127")),
        corrente=CorrenteA(Decimal("10")),
        origem_tensao="ligacao_sistema_alimentacao",
        ledger=CalculationLedger(contexto="manual"),
    )
    pending_ids = tuple(c.identificacao for c in division.circuitos[1:])
    plan_result_2fn = CircuitConnectionPlanCurrentResult(
        circuitos=(current_result_2fn,),
        circuitos_pendentes=pending_ids,
        ledger=CalculationLedger(contexto="manual"),
    )
    with pytest.raises(
        EngineeringCalculationError,
        match="ligacao multifase com neutro nao e suportada",
    ):
        agregar_correntes_por_fase(
            division,
            plano=plan_2fn,
            sistema=system_2f,
            resultado_correntes=plan_result_2fn,
        )


@pytest.mark.parametrize(
    "changed",
    [
        lambda result: replace(
            result, circuitos=(result.circuitos[0], result.circuitos[0])
        ),
        lambda result: replace(
            result, circuitos_pendentes=(result.circuitos[0].identificacao,)
        ),
        lambda result: replace(result, circuitos_pendentes=("inexistente",)),
        lambda result: replace(result, circuitos=()),
        lambda result: replace(result, circuitos_pendentes=("C1", "C1")),
        lambda result: replace(result, circuitos_pendentes=("",)),
        lambda result: replace(result, circuitos=(cast(Any, "nao_e_circuit_result"),)),
    ],
)
def test_resultado_inconsistente_e_rejeitado(
    changed: Callable[[Any], Any],
) -> None:
    division, system, plan, result = _plan_and_result(
        (FaseAlimentacao.FASE_1,), (_one_phase(),)
    )
    with pytest.raises(EngineeringCalculationError):
        agregar_correntes_por_fase(
            division, plano=plan, sistema=system, resultado_correntes=changed(result)
        )


def test_resultado_com_corrente_invalida_e_rejeitado() -> None:
    division, system, plan, result = _plan_and_result(
        (FaseAlimentacao.FASE_1,), (_one_phase(),)
    )
    forged = replace(
        result,
        circuitos=(replace(result.circuitos[0], corrente=cast(Any, Decimal("10"))),),
    )
    with pytest.raises(
        EngineeringCalculationError,
        match="corrente calculada invalida",
    ):
        agregar_correntes_por_fase(
            division, plano=plan, sistema=system, resultado_correntes=forged
        )


def test_plano_desatualizado_e_rejeitado() -> None:
    division, _system_value, plan, result = _plan_and_result(
        (FaseAlimentacao.FASE_1,), (_one_phase(),)
    )
    changed_system = _system((FaseAlimentacao.FASE_1, FaseAlimentacao.FASE_2))
    with pytest.raises(EngineeringCalculationError):
        agregar_correntes_por_fase(
            division, plano=plan, sistema=changed_system, resultado_correntes=result
        )


def test_plano_com_fase_incompativel_com_sistema_rejeitado() -> None:
    division, _system_value, plan, result = _plan_and_result(
        (FaseAlimentacao.FASE_1, FaseAlimentacao.FASE_2),
        (_one_phase(FaseAlimentacao.FASE_2),),
    )
    # Sistema monofasico que possui apenas FASE_1 (ligacao FASE_2 incompativel)
    system_monofasico = _system((FaseAlimentacao.FASE_1,))

    assert (
        plano_ligacoes_esta_atualizado(
            plan,
            divisao=division,
            sistema=system_monofasico,
        )
        is False
    )

    with pytest.raises(
        EngineeringCalculationError,
        match="plano de ligacoes desatualizado",
    ):
        agregar_correntes_por_fase(
            division,
            plano=plan,
            sistema=system_monofasico,
            resultado_correntes=result,
        )


def test_criar_plano_com_fase_incompativel_com_sistema_rejeitado() -> None:
    division = dividir_circuitos_residenciais(_project())
    system_1f = _system((FaseAlimentacao.FASE_1,))
    lig_f2 = LigacaoCircuito((FaseAlimentacao.FASE_2,), True)

    with pytest.raises(
        EngineeringCalculationError,
        match="ligacao incompativel com o sistema de alimentacao",
    ):
        criar_plano_ligacoes_circuitos(
            divisao=division,
            sistema=system_1f,
            associacoes=(
                AssociacaoLigacaoCircuito(
                    division.circuitos[0].identificacao,
                    lig_f2,
                ),
            ),
        )


@pytest.mark.parametrize(
    ("bad_div", "bad_plan", "bad_sys", "bad_res"),
    [
        (object(), None, None, None),
        (None, object(), None, None),
        (None, None, object(), None),
        (None, None, None, object()),
    ],
)
def test_tipos_invalidos_rejeitados(
    bad_div: Any,
    bad_plan: Any,
    bad_sys: Any,
    bad_res: Any,
) -> None:
    division, system, plan, result = _plan_and_result(
        (FaseAlimentacao.FASE_1,), (_one_phase(),)
    )
    d = bad_div if bad_div is not None else division
    p = bad_plan if bad_plan is not None else plan
    s = bad_sys if bad_sys is not None else system
    r = bad_res if bad_res is not None else result
    with pytest.raises(EngineeringCalculationError):
        agregar_correntes_por_fase(d, plano=p, sistema=s, resultado_correntes=r)


def test_modelos_imutaveis() -> None:
    division, system, plan, result = _plan_and_result(
        (FaseAlimentacao.FASE_1,), (_one_phase(),)
    )
    output = agregar_correntes_por_fase(
        division, plano=plan, sistema=system, resultado_correntes=result
    )
    assert isinstance(output, PhaseCurrentAggregationResult)
    assert isinstance(output.fases[0], PhaseCurrent)
    with pytest.raises(FrozenInstanceError):
        output.fases = ()  # type: ignore[misc]

    with pytest.raises(FrozenInstanceError):
        output.fases[0].corrente = CorrenteA(Decimal("99"))  # type: ignore[misc]
