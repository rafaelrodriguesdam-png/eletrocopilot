"""Tests for Fase 24C-3: integration of connection currents with connection plans."""

from decimal import Decimal
from typing import cast

import pytest

from eletrocopilot.domain.entities import (
    Ambiente,
    Carga,
    LigacaoCircuito,
    Projeto,
    SistemaAlimentacao,
)
from eletrocopilot.domain.enums import (
    FaseAlimentacao,
    OrigemDadosAlimentacao,
    TipoAmbiente,
    TipoCarga,
)
from eletrocopilot.domain.value_objects import AreaM2, PerimetroM, PotenciaVA, TensaoV
from eletrocopilot.engineering.circuits import (
    AssociacaoLigacaoCircuito,
    PlanoLigacoesCircuitos,
    criar_plano_ligacoes_circuitos,
    dividir_circuitos_residenciais,
)
from eletrocopilot.engineering.circuits.residential import (
    CircuitDivisionResult,
    SuggestedCircuit,
)
from eletrocopilot.engineering.currents import (
    CircuitConnectionPlanCurrentResult,
    calcular_correntes_plano_ligacoes_circuitos,
)
from eletrocopilot.engineering.exceptions import EngineeringCalculationError


def _load(name: str, *, voltage: str = "220") -> Carga:
    return Carga(
        nome=name,
        tipo=TipoCarga.TUE,
        potencia_va=PotenciaVA(Decimal("2200")),
        quantidade=1,
        tensao_v=TensaoV(Decimal(voltage)),
    )


def _project(loads: list[Carga]) -> Projeto:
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
            Ambiente(
                nome="Cozinha",
                tipo=TipoAmbiente.COZINHA,
                area_m2=AreaM2(Decimal("9")),
                perimetro_m=PerimetroM(Decimal("12")),
                cargas=loads,
            ),
        ],
    )


def _supply(*, phase_phase_voltage: str = "220") -> SistemaAlimentacao:
    return SistemaAlimentacao(
        fases_disponiveis=(FaseAlimentacao.FASE_1, FaseAlimentacao.FASE_2),
        neutro_disponivel=True,
        tensao_fase_neutro_v=TensaoV(Decimal("127")),
        tensao_fase_fase_v=TensaoV(Decimal(phase_phase_voltage)),
        origem_dados=OrigemDadosAlimentacao.DECLARADA_USUARIO,
    )


def _single_phase_connection() -> LigacaoCircuito:
    return LigacaoCircuito(
        fases_utilizadas=(FaseAlimentacao.FASE_1,), neutro_utilizado=True
    )


def _phase_phase_connection() -> LigacaoCircuito:
    return LigacaoCircuito(
        fases_utilizadas=(FaseAlimentacao.FASE_1, FaseAlimentacao.FASE_2),
        neutro_utilizado=False,
    )


def _build_plan_for_division(
    divisao: CircuitDivisionResult,
    sistema: SistemaAlimentacao,
    *,
    partial: bool = False,
) -> PlanoLigacoesCircuitos:
    assocs: list[AssociacaoLigacaoCircuito] = []
    for i, circuito in enumerate(divisao.circuitos):
        # choose phase-phase for loads declaring 220, else single-phase
        has_220 = any(
            carga.carga_declarada is not None
            and carga.carga_declarada.tensao_v is not None
            and carga.carga_declarada.tensao_v.valor == Decimal("220")
            for carga in circuito.cargas
        )
        lig = _phase_phase_connection() if has_220 else _single_phase_connection()
        assocs.append(
            AssociacaoLigacaoCircuito(
                identificacao_circuito=circuito.identificacao, ligacao=lig
            )
        )
        if partial and i == 0:
            break

    return criar_plano_ligacoes_circuitos(
        divisao=divisao, sistema=sistema, associacoes=tuple(assocs)
    )


def test_plano_completo_calcula_todos() -> None:
    projeto = _project([_load("Forno")])
    sistema = _supply()
    divisao = dividir_circuitos_residenciais(projeto)

    plan = _build_plan_for_division(divisao, sistema)

    result = calcular_correntes_plano_ligacoes_circuitos(
        divisao, plano=plan, sistema=sistema
    )

    assert isinstance(result, CircuitConnectionPlanCurrentResult)
    assert len(result.circuitos) == len(plan.associacoes)
    assert result.circuitos_pendentes == tuple()
    assert len(result.ledger.passos) == sum(
        len(r.ledger.passos) for r in result.circuitos
    )


def test_plano_parcial_retorna_pendentes() -> None:
    projeto = _project([_load("Forno")])
    sistema = _supply()
    divisao = dividir_circuitos_residenciais(projeto)

    # build partial plan containing only the first circuit association
    plan = _build_plan_for_division(divisao, sistema, partial=True)

    result = calcular_correntes_plano_ligacoes_circuitos(
        divisao, plano=plan, sistema=sistema
    )

    assert len(result.circuitos) == 1
    assert len(result.circuitos_pendentes) == len(divisao.circuitos) - 1


def test_order_deterministica_dos_pendentes() -> None:
    projeto = _project([_load("Forno")])
    sistema = _supply()
    divisao = dividir_circuitos_residenciais(projeto)

    # associate only the last circuit, choose ligacao compatible with its loads
    last = divisao.circuitos[-1]
    has_220 = any(
        carga.carga_declarada is not None
        and carga.carga_declarada.tensao_v is not None
        and carga.carga_declarada.tensao_v.valor == Decimal("220")
        for carga in last.cargas
    )
    lig = _phase_phase_connection() if has_220 else _single_phase_connection()
    assoc = AssociacaoLigacaoCircuito(
        identificacao_circuito=last.identificacao, ligacao=lig
    )
    plan = criar_plano_ligacoes_circuitos(
        divisao=divisao, sistema=sistema, associacoes=(assoc,)
    )

    result = calcular_correntes_plano_ligacoes_circuitos(
        divisao, plano=plan, sistema=sistema
    )

    # pendentes must preserve divisao order, excluding the associated one
    expected = tuple(
        c.identificacao
        for c in divisao.circuitos
        if c.identificacao != last.identificacao
    )
    assert result.circuitos_pendentes == expected


def test_order_deterministica_dos_resultados() -> None:
    projeto = _project([_load("Forno")])
    sistema = _supply()
    divisao = dividir_circuitos_residenciais(projeto)
    # build at least two valid associations for circuits, choose ligacao
    # compatible with each circuit's declared loads, and pass them in
    # deliberately reversed order to ensure results follow division order.
    assocs: list[AssociacaoLigacaoCircuito] = []
    targets: list[SuggestedCircuit] = []
    for i, c in enumerate(divisao.circuitos):
        if i in (0, 1):
            targets.append(c)

    for c in targets:
        has_220 = any(
            carga.carga_declarada is not None
            and carga.carga_declarada.tensao_v is not None
            and carga.carga_declarada.tensao_v.valor == Decimal("220")
            for carga in c.cargas
        )
        lig = _phase_phase_connection() if has_220 else _single_phase_connection()
        assocs.append(
            AssociacaoLigacaoCircuito(
                identificacao_circuito=c.identificacao, ligacao=lig
            )
        )

    # provide associations in reversed order to the plan
    plan = criar_plano_ligacoes_circuitos(
        divisao=divisao, sistema=sistema, associacoes=tuple(reversed(assocs))
    )

    resultado = calcular_correntes_plano_ligacoes_circuitos(
        divisao, plano=plan, sistema=sistema
    )

    expected_ids = tuple(
        c.identificacao
        for c in divisao.circuitos
        if c.identificacao in {a.identificacao_circuito for a in assocs}
    )

    assert tuple(r.identificacao for r in resultado.circuitos) == expected_ids


def test_plan_stale_by_division_raises() -> None:
    sistema = _supply()
    # create two different divisions by varying load order in the project
    projeto_a = _project([_load("Forno"), _load("Chuveiro")])
    projeto_b = _project([_load("Chuveiro"), _load("Forno")])

    original = dividir_circuitos_residenciais(projeto_a)
    changed = dividir_circuitos_residenciais(projeto_b)

    # create plan for original division
    plan = _build_plan_for_division(original, sistema)

    with pytest.raises(EngineeringCalculationError):
        calcular_correntes_plano_ligacoes_circuitos(
            changed, plano=plan, sistema=sistema
        )


def test_plan_stale_by_topology_raises() -> None:
    projeto = _project([_load("Forno")])
    original_supply = _supply(phase_phase_voltage="220")
    division = dividir_circuitos_residenciais(projeto)
    plan = _build_plan_for_division(division, original_supply)

    # topology change: add a phase
    topology_changed = SistemaAlimentacao(
        fases_disponiveis=(
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_2,
            FaseAlimentacao.FASE_3,
        ),
        neutro_disponivel=True,
        tensao_fase_neutro_v=TensaoV(Decimal("127")),
        tensao_fase_fase_v=TensaoV(Decimal("220")),
        origem_dados=OrigemDadosAlimentacao.DECLARADA_USUARIO,
    )

    with pytest.raises(EngineeringCalculationError):
        calcular_correntes_plano_ligacoes_circuitos(
            division, plano=plan, sistema=topology_changed
        )


def test_change_only_voltage_recalculates_with_new_voltage() -> None:
    # use a project without declared 220 loads so only nominal voltages change
    projeto = _project([])
    supply_220 = _supply(phase_phase_voltage="220")
    supply_230 = _supply(phase_phase_voltage="230")
    division = dividir_circuitos_residenciais(projeto)

    # build a plan that uses phase-phase connections so fase-fase voltage matters
    assocs = tuple(
        AssociacaoLigacaoCircuito(
            identificacao_circuito=c.identificacao, ligacao=_phase_phase_connection()
        )
        for c in division.circuitos
    )
    plan = criar_plano_ligacoes_circuitos(
        divisao=division, sistema=supply_220, associacoes=assocs
    )

    res1 = calcular_correntes_plano_ligacoes_circuitos(
        division, plano=plan, sistema=supply_220
    )
    res2 = calcular_correntes_plano_ligacoes_circuitos(
        division, plano=plan, sistema=supply_230
    )

    # currents should differ when fase-fase nominal voltage changed
    vals1 = tuple(r.corrente.valor for r in res1.circuitos)
    vals2 = tuple(r.corrente.valor for r in res2.circuitos)
    assert vals1 != vals2


def test_trifasico_rejeitado() -> None:
    projeto = _project([_load("Forno")])
    sistema = SistemaAlimentacao(
        fases_disponiveis=(
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_2,
            FaseAlimentacao.FASE_3,
        ),
        neutro_disponivel=True,
        tensao_fase_neutro_v=TensaoV(Decimal("127")),
        tensao_fase_fase_v=TensaoV(Decimal("220")),
        origem_dados=OrigemDadosAlimentacao.DECLARADA_USUARIO,
    )
    division = dividir_circuitos_residenciais(projeto)

    # associate first circuit with a 3-phase connection
    three_phase = LigacaoCircuito(
        fases_utilizadas=(
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_2,
            FaseAlimentacao.FASE_3,
        ),
        neutro_utilizado=False,
    )
    assoc = AssociacaoLigacaoCircuito(
        identificacao_circuito=division.circuitos[0].identificacao,
        ligacao=three_phase,
    )
    plan = criar_plano_ligacoes_circuitos(
        divisao=division, sistema=sistema, associacoes=(assoc,)
    )

    with pytest.raises(EngineeringCalculationError):
        calcular_correntes_plano_ligacoes_circuitos(
            division, plano=plan, sistema=sistema
        )


def test_invalid_types_rejected() -> None:
    # invalid division
    projeto = _project([_load("Forno")])
    sistema = _supply()
    divisao = dividir_circuitos_residenciais(projeto)
    plan = _build_plan_for_division(divisao, sistema)

    with pytest.raises(EngineeringCalculationError):
        calcular_correntes_plano_ligacoes_circuitos(
            cast(CircuitDivisionResult, object()), plano=plan, sistema=sistema
        )

    # invalid plan
    with pytest.raises(EngineeringCalculationError):
        calcular_correntes_plano_ligacoes_circuitos(
            divisao, plano=cast(PlanoLigacoesCircuitos, object()), sistema=sistema
        )

    # invalid system
    with pytest.raises(EngineeringCalculationError):
        calcular_correntes_plano_ligacoes_circuitos(
            divisao, plano=plan, sistema=cast(SistemaAlimentacao, object())
        )


def test_voltage_incompatibility_propagates() -> None:
    # create a project with a declared 220V load
    projeto = _project([_load("Forno", voltage="220")])
    # system with 127/220 nominal (fase-neutro 127)
    sistema = _supply()
    divisao = dividir_circuitos_residenciais(projeto)

    # find the circuit that contains the declared load and associate it
    target = None
    for c in divisao.circuitos:
        if any(
            ld.carga_declarada is not None and ld.carga_declarada.nome == "Forno"
            for ld in c.cargas
        ):
            target = c
            break
    assert target is not None, "expected a circuit containing the declared load"
    assoc = AssociacaoLigacaoCircuito(
        identificacao_circuito=target.identificacao, ligacao=_single_phase_connection()
    )
    plan = criar_plano_ligacoes_circuitos(
        divisao=divisao, sistema=sistema, associacoes=(assoc,)
    )

    with pytest.raises(EngineeringCalculationError) as exc:
        calcular_correntes_plano_ligacoes_circuitos(
            divisao, plano=plan, sistema=sistema
        )

    assert "diverge de tensao declarada" in str(exc.value)


def test_fail_fast_plan_stale(monkeypatch: pytest.MonkeyPatch) -> None:
    projeto = _project([_load("Forno")])
    sistema = _supply()
    original = dividir_circuitos_residenciais(projeto)
    plan = _build_plan_for_division(original, sistema)

    # create a changed division (signature differs)
    projeto_changed = _project([_load("Chuveiro"), _load("Forno")])
    changed = dividir_circuitos_residenciais(projeto_changed)

    # ensure the per-ligacao calculator would fail if called
    monkeypatch.setattr(
        "eletrocopilot.engineering.currents.connection_plan.calcular_corrente_circuito_por_ligacao",
        lambda *a, **k: (_ for _ in ()).throw(AssertionError("should not be called")),
    )

    with pytest.raises(EngineeringCalculationError):
        calcular_correntes_plano_ligacoes_circuitos(
            changed, plano=plan, sistema=sistema
        )


def test_no_fallback_to_legacy(monkeypatch: pytest.MonkeyPatch) -> None:
    projeto = _project([_load("Forno")])
    sistema = _supply()
    division = dividir_circuitos_residenciais(projeto)

    # build partial plan
    plan = _build_plan_for_division(division, sistema, partial=True)

    # patch legacy calculators to fail if invoked
    monkeypatch.setattr(
        "eletrocopilot.engineering.currents.residential.calcular_corrente_circuito",
        lambda *a, **k: (_ for _ in ()).throw(AssertionError("fallback used")),
    )
    monkeypatch.setattr(
        "eletrocopilot.engineering.currents.residential.calcular_correntes_divisao_circuitos",
        lambda *a, **k: (_ for _ in ()).throw(AssertionError("fallback used")),
    )

    # should succeed without invoking legacy calculators
    res = calcular_correntes_plano_ligacoes_circuitos(
        division, plano=plan, sistema=sistema
    )
    assert isinstance(res, CircuitConnectionPlanCurrentResult)
