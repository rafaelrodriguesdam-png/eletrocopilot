"""Focused tests for reproducible phase-metrics orchestration."""

from __future__ import annotations

from decimal import Decimal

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
from eletrocopilot.domain.value_objects import (
    AreaM2,
    PerimetroM,
    PotenciaVA,
    TensaoV,
)
from eletrocopilot.engineering.balancing import (
    ResidentialPhaseMetricsReproducibleResult,
    apply_phase_balance_suggestion,
    calcular_metricas_desequilibrio_fases_reproduziveis,
    suggest_reproducible_monophase_balance,
)
from eletrocopilot.engineering.circuits import (
    AssociacaoLigacaoCircuito,
    PlanoLigacoesCircuitos,
    criar_plano_ligacoes_circuitos,
    dividir_circuitos_residenciais,
)
from eletrocopilot.engineering.circuits.residential import CircuitDivisionResult
from eletrocopilot.engineering.exceptions import EngineeringCalculationError
from eletrocopilot.engineering.provenance import (
    CalculationFingerprint,
    ProvenanceValidationError,
)
from eletrocopilot.engineering.provenance.residential import (
    create_residential_project_fingerprint,
)


def _supply(*, three_phase: bool = False) -> SistemaAlimentacao:
    phases = (
        (
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_2,
            FaseAlimentacao.FASE_3,
        )
        if three_phase
        else (
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_2,
        )
    )
    return SistemaAlimentacao(
        fases_disponiveis=phases,
        neutro_disponivel=True,
        tensao_fase_neutro_v=TensaoV(Decimal("127")),
        tensao_fase_fase_v=TensaoV(Decimal("220")),
        origem_dados=OrigemDadosAlimentacao.DECLARADA_USUARIO,
    )


def _project(
    supply: SistemaAlimentacao,
    *,
    room_area: str = "12",
) -> Projeto:
    return Projeto(
        nome="Casa",
        tensao_padrao_v=TensaoV(Decimal("127")),
        sistema_alimentacao=supply,
        ambientes=[
            Ambiente(
                nome="Sala",
                tipo=TipoAmbiente.SALA,
                area_m2=AreaM2(Decimal(room_area)),
                perimetro_m=PerimetroM(Decimal("14")),
            ),
            Ambiente(
                nome="Cozinha",
                tipo=TipoAmbiente.COZINHA,
                area_m2=AreaM2(Decimal("9")),
                perimetro_m=PerimetroM(Decimal("12")),
            ),
        ],
    )


def _connection(phase: FaseAlimentacao) -> LigacaoCircuito:
    return LigacaoCircuito(
        fases_utilizadas=(phase,),
        neutro_utilizado=True,
    )


def _three_phase_connection() -> LigacaoCircuito:
    return LigacaoCircuito(
        fases_utilizadas=(
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_2,
            FaseAlimentacao.FASE_3,
        ),
        neutro_utilizado=False,
    )


def _plan(
    division: CircuitDivisionResult,
    supply: SistemaAlimentacao,
    *,
    phase: FaseAlimentacao = FaseAlimentacao.FASE_1,
    partial: bool = False,
) -> PlanoLigacoesCircuitos:
    circuits = division.circuitos[:1] if partial else division.circuitos
    return criar_plano_ligacoes_circuitos(
        divisao=division,
        sistema=supply,
        associacoes=tuple(
            AssociacaoLigacaoCircuito(
                identificacao_circuito=circuit.identificacao,
                ligacao=_connection(phase),
            )
            for circuit in circuits
        ),
    )


def _fingerprint(project: Projeto) -> CalculationFingerprint:
    return create_residential_project_fingerprint(
        project,
        project_schema_version="1.2",
    )


def test_resultado_encadeia_correntes_agregacao_metricas_e_estado() -> None:
    supply = _supply()
    project = _project(supply)
    division = dividir_circuitos_residenciais(project)
    plan = _plan(division, supply)
    fingerprint = _fingerprint(project)

    result = calcular_metricas_desequilibrio_fases_reproduziveis(
        division,
        plano=plan,
        calculation_fingerprint=fingerprint,
    )

    assert isinstance(result, ResidentialPhaseMetricsReproducibleResult)
    assert result.estado_reproduzivel.calculation_fingerprint is fingerprint
    assert result.estado_reproduzivel.connection_plan is plan
    assert result.correntes.circuitos_pendentes == ()
    assert result.correntes_por_fase.circuitos_pendentes == ()
    assert result.metricas.circuitos_pendentes == ()
    assert result.metricas.corrente_maxima.valor > Decimal("0")
    assert result.metricas.corrente_minima.valor == Decimal("0")
    assert result.metricas.fases_maximas == (FaseAlimentacao.FASE_1,)
    assert result.metricas.fases_minimas == (FaseAlimentacao.FASE_2,)


def test_sugestao_reutiliza_apenas_resultado_reproduzivel_atual() -> None:
    supply = _supply()
    project = _project(supply)
    division = dividir_circuitos_residenciais(project)
    result = calcular_metricas_desequilibrio_fases_reproduziveis(
        division,
        plano=_plan(division, supply),
        calculation_fingerprint=_fingerprint(project),
    )

    suggestion = suggest_reproducible_monophase_balance(result)

    assert suggestion.method == "exact"
    assert suggestion.is_optimal is True
    assert suggestion.baseline_key is not None
    assert all(item.fase_atual is not None for item in suggestion.assignments)


def test_sugestao_otimiza_o_plano_completo_com_circuito_fixo_2f() -> None:
    supply = _supply(three_phase=True)
    project = _project(supply)
    sala = project.ambientes[0]
    sala.adicionar_carga(
        Carga(
            nome="Base 2F",
            tipo=TipoCarga.TUE,
            potencia_va=PotenciaVA(Decimal("3300")),
            tensao_v=TensaoV(Decimal("220")),
        )
    )
    sala.adicionar_carga(
        Carga(
            nome="Carga 9 A",
            tipo=TipoCarga.TUE,
            potencia_va=PotenciaVA(Decimal("1143")),
            tensao_v=TensaoV(Decimal("127")),
        )
    )
    sala.adicionar_carga(
        Carga(
            nome="Carga 8 A",
            tipo=TipoCarga.TUE,
            potencia_va=PotenciaVA(Decimal("1016")),
            tensao_v=TensaoV(Decimal("127")),
        )
    )
    division = dividir_circuitos_residenciais(project)
    specific_circuits = tuple(
        circuit
        for circuit in division.circuitos
        if circuit.identificacao.startswith("CIR-ESP-")
    )
    assert len(specific_circuits) == 3
    fixed, load_9a, load_8a = specific_circuits
    plan = criar_plano_ligacoes_circuitos(
        divisao=division,
        sistema=supply,
        associacoes=(
            AssociacaoLigacaoCircuito(
                fixed.identificacao,
                LigacaoCircuito(
                    fases_utilizadas=(
                        FaseAlimentacao.FASE_1,
                        FaseAlimentacao.FASE_2,
                    ),
                    neutro_utilizado=False,
                ),
            ),
            AssociacaoLigacaoCircuito(
                load_9a.identificacao,
                _connection(FaseAlimentacao.FASE_1),
            ),
            AssociacaoLigacaoCircuito(
                load_8a.identificacao,
                _connection(FaseAlimentacao.FASE_1),
            ),
        ),
    )
    fingerprint = _fingerprint(project)
    result = calcular_metricas_desequilibrio_fases_reproduziveis(
        division,
        plano=plan,
        calculation_fingerprint=fingerprint,
    )

    suggestion = suggest_reproducible_monophase_balance(result)

    assert tuple(item.corrente.valor for item in result.correntes_por_fase.fases) == (
        Decimal("32"),
        Decimal("15"),
        Decimal("0"),
    )
    assert suggestion.baseline_key == (
        Decimal("32"),
        Decimal("32"),
        Decimal("64"),
    )
    assert suggestion.proposal_key == (
        Decimal("17"),
        Decimal("2"),
        Decimal("4"),
    )
    assert tuple(item.fase_sugerida for item in suggestion.assignments) == (
        FaseAlimentacao.FASE_3,
        FaseAlimentacao.FASE_3,
    )
    assert suggestion.phase_currents == (
        (FaseAlimentacao.FASE_1, Decimal("15")),
        (FaseAlimentacao.FASE_2, Decimal("15")),
        (FaseAlimentacao.FASE_3, Decimal("17")),
    )

    applied = apply_phase_balance_suggestion(
        suggestion,
        plan=plan,
        division=division,
        supply=supply,
        current_state_digest=result.estado_reproduzivel.state_digest,
    )
    updated_result = calcular_metricas_desequilibrio_fases_reproduziveis(
        division,
        plano=applied.plan,
        calculation_fingerprint=fingerprint,
    )
    assert tuple(
        item.corrente.valor for item in updated_result.correntes_por_fase.fases
    ) == tuple(current for _, current in suggestion.phase_currents)


def test_mesmo_estado_produz_resultado_deterministico() -> None:
    supply = _supply()
    project = _project(supply)
    division = dividir_circuitos_residenciais(project)
    plan = _plan(division, supply)
    fingerprint = _fingerprint(project)

    first = calcular_metricas_desequilibrio_fases_reproduziveis(
        division,
        plano=plan,
        calculation_fingerprint=fingerprint,
    )
    second = calcular_metricas_desequilibrio_fases_reproduziveis(
        division,
        plano=plan,
        calculation_fingerprint=fingerprint,
    )

    assert (
        first.estado_reproduzivel.state_digest
        == second.estado_reproduzivel.state_digest
    )
    assert tuple(
        (
            item.identificacao,
            item.tipo,
            item.potencia_total,
            item.tensao,
            item.corrente,
            item.origem_tensao,
        )
        for item in first.correntes.circuitos
    ) == tuple(
        (
            item.identificacao,
            item.tipo,
            item.potencia_total,
            item.tensao,
            item.corrente,
            item.origem_tensao,
        )
        for item in second.correntes.circuitos
    )
    assert first.correntes.circuitos_pendentes == second.correntes.circuitos_pendentes
    assert first.correntes_por_fase.fases == second.correntes_por_fase.fases
    assert first.metricas.corrente_minima == second.metricas.corrente_minima
    assert first.metricas.corrente_maxima == second.metricas.corrente_maxima
    assert first.metricas.amplitude == second.metricas.amplitude
    assert first.metricas.fases_minimas == second.metricas.fases_minimas
    assert first.metricas.fases_maximas == second.metricas.fases_maximas
    assert first.metricas.diferencas_pares == second.metricas.diferencas_pares


def test_plano_parcial_preserva_pendencias_em_todo_o_encadeamento() -> None:
    supply = _supply()
    project = _project(supply)
    division = dividir_circuitos_residenciais(project)
    plan = _plan(division, supply, partial=True)

    result = calcular_metricas_desequilibrio_fases_reproduziveis(
        division,
        plano=plan,
        calculation_fingerprint=_fingerprint(project),
    )

    expected_pending = tuple(
        circuit.identificacao for circuit in division.circuitos[1:]
    )

    assert result.correntes.circuitos_pendentes == expected_pending
    assert result.correntes_por_fase.circuitos_pendentes == expected_pending
    assert result.metricas.circuitos_pendentes == expected_pending


def test_mudanca_manual_de_fase_muda_estado_e_extremos_descritivos() -> None:
    supply = _supply()
    project = _project(supply)
    division = dividir_circuitos_residenciais(project)
    fingerprint = _fingerprint(project)

    plan_f1 = _plan(
        division,
        supply,
        phase=FaseAlimentacao.FASE_1,
    )
    plan_f2 = _plan(
        division,
        supply,
        phase=FaseAlimentacao.FASE_2,
    )

    result_f1 = calcular_metricas_desequilibrio_fases_reproduziveis(
        division,
        plano=plan_f1,
        calculation_fingerprint=fingerprint,
    )
    result_f2 = calcular_metricas_desequilibrio_fases_reproduziveis(
        division,
        plano=plan_f2,
        calculation_fingerprint=fingerprint,
    )

    assert (
        result_f1.estado_reproduzivel.connection_plan_digest
        != result_f2.estado_reproduzivel.connection_plan_digest
    )
    assert (
        result_f1.estado_reproduzivel.state_digest
        != result_f2.estado_reproduzivel.state_digest
    )
    assert result_f1.metricas.fases_maximas == (FaseAlimentacao.FASE_1,)
    assert result_f2.metricas.fases_maximas == (FaseAlimentacao.FASE_2,)
    assert result_f1.metricas.amplitude == result_f2.metricas.amplitude


def test_fingerprint_incompativel_falha_antes_da_agregacao(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    supply = _supply()
    project = _project(supply, room_area="12")
    other_project = _project(supply, room_area="13")
    division = dividir_circuitos_residenciais(project)
    plan = _plan(division, supply)

    def fail_if_called(*args: object, **kwargs: object) -> None:
        raise AssertionError("aggregation must not be called")

    monkeypatch.setattr(
        "eletrocopilot.engineering.balancing.phase_metrics_reproducible."
        "agregar_correntes_por_fase",
        fail_if_called,
    )

    with pytest.raises(
        ProvenanceValidationError,
        match="calculation_fingerprint nao corresponde ao projeto fornecido",
    ):
        calcular_metricas_desequilibrio_fases_reproduziveis(
            division,
            plano=plan,
            calculation_fingerprint=_fingerprint(other_project),
        )


def test_ligacao_trifasica_permanece_bloqueada() -> None:
    supply = _supply(three_phase=True)
    project = _project(supply)
    division = dividir_circuitos_residenciais(project)
    plan = criar_plano_ligacoes_circuitos(
        divisao=division,
        sistema=supply,
        associacoes=(
            AssociacaoLigacaoCircuito(
                identificacao_circuito=division.circuitos[0].identificacao,
                ligacao=_three_phase_connection(),
            ),
        ),
    )

    with pytest.raises(
        EngineeringCalculationError,
        match="trifasica",
    ):
        calcular_metricas_desequilibrio_fases_reproduziveis(
            division,
            plano=plan,
            calculation_fingerprint=_fingerprint(project),
        )


def test_estado_reproduzivel_nao_ganha_digest_de_resultado_derivado() -> None:
    supply = _supply()
    project = _project(supply)
    division = dividir_circuitos_residenciais(project)
    plan = _plan(division, supply)

    result = calcular_metricas_desequilibrio_fases_reproduziveis(
        division,
        plano=plan,
        calculation_fingerprint=_fingerprint(project),
    )

    payload = result.estado_reproduzivel.payload()

    assert set(payload) == {
        "state_schema_version",
        "calculation_fingerprint_digest",
        "connection_plan_digest",
    }
