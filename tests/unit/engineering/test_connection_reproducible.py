"""Focused tests for Fase 24C-4 reproducible connection-plan current integration."""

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
from eletrocopilot.engineering.circuits import (
    AssociacaoLigacaoCircuito,
    PlanoLigacoesCircuitos,
    criar_plano_ligacoes_circuitos,
    dividir_circuitos_residenciais,
)
from eletrocopilot.engineering.circuits.residential import CircuitDivisionResult
from eletrocopilot.engineering.currents import (
    CircuitConnectionPlanCurrentResult,
    ResidentialConnectionPlanCurrentReproducibleResult,
    calcular_correntes_plano_ligacoes_reproduziveis,
)
from eletrocopilot.engineering.exceptions import EngineeringCalculationError
from eletrocopilot.engineering.provenance import (
    CalculationFingerprint,
    ProvenanceValidationError,
)
from eletrocopilot.engineering.provenance.residential import (
    create_residential_project_fingerprint,
)
from eletrocopilot.engineering.provenance.residential_connections import (
    ResidentialReproducibleState,
    create_residential_connection_plan_digest,
)


def _supply(
    *,
    phase_phase_voltage: str = "220",
    three_phase: bool = False,
) -> SistemaAlimentacao:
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
        tensao_fase_fase_v=TensaoV(Decimal(phase_phase_voltage)),
        origem_dados=OrigemDadosAlimentacao.DECLARADA_USUARIO,
    )


def _project(
    supply: SistemaAlimentacao | None,
    *,
    room_name: str = "Sala",
    room_area: str = "12",
    include_specific_load: bool = False,
    specific_power: str = "2200",
) -> Projeto:
    loads: list[Carga] = []
    if include_specific_load:
        loads.append(
            Carga(
                nome="Forno",
                tipo=TipoCarga.TUE,
                potencia_va=PotenciaVA(Decimal(specific_power)),
                quantidade=1,
                tensao_v=None,
            )
        )

    return Projeto(
        nome="Casa",
        tensao_padrao_v=TensaoV(Decimal("127")),
        sistema_alimentacao=supply,
        ambientes=[
            Ambiente(
                nome=room_name,
                tipo=TipoAmbiente.SALA,
                area_m2=AreaM2(Decimal(room_area)),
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


def _fingerprint(project: Projeto) -> CalculationFingerprint:
    return create_residential_project_fingerprint(
        project,
        project_schema_version="1.2",
    )


def _single_phase_connection(
    phase: FaseAlimentacao = FaseAlimentacao.FASE_1,
) -> LigacaoCircuito:
    return LigacaoCircuito(
        fases_utilizadas=(phase,),
        neutro_utilizado=True,
    )


def _phase_phase_connection() -> LigacaoCircuito:
    return LigacaoCircuito(
        fases_utilizadas=(
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_2,
        ),
        neutro_utilizado=False,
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


def _complete_phase_phase_plan(
    division: CircuitDivisionResult,
    supply: SistemaAlimentacao,
) -> PlanoLigacoesCircuitos:
    return criar_plano_ligacoes_circuitos(
        divisao=division,
        sistema=supply,
        associacoes=tuple(
            AssociacaoLigacaoCircuito(
                identificacao_circuito=circuit.identificacao,
                ligacao=_phase_phase_connection(),
            )
            for circuit in division.circuitos
        ),
    )


def _single_association_plan(
    division: CircuitDivisionResult,
    supply: SistemaAlimentacao,
    connection: LigacaoCircuito,
) -> PlanoLigacoesCircuitos:
    return criar_plano_ligacoes_circuitos(
        divisao=division,
        sistema=supply,
        associacoes=(
            AssociacaoLigacaoCircuito(
                identificacao_circuito=division.circuitos[0].identificacao,
                ligacao=connection,
            ),
        ),
    )


def _current_signature(
    result: CircuitConnectionPlanCurrentResult,
) -> tuple[tuple[str, Decimal, Decimal, str], ...]:
    return tuple(
        (
            item.identificacao,
            item.tensao.valor,
            item.corrente.valor,
            item.origem_tensao,
        )
        for item in result.circuitos
    )


def test_result_contains_currents_and_matching_reproducible_state() -> None:
    supply = _supply()
    project = _project(supply)
    division = dividir_circuitos_residenciais(project)
    plan = _complete_phase_phase_plan(division, supply)
    fingerprint = _fingerprint(project)

    result = calcular_correntes_plano_ligacoes_reproduziveis(
        division,
        plano=plan,
        calculation_fingerprint=fingerprint,
    )

    assert isinstance(result, ResidentialConnectionPlanCurrentReproducibleResult)
    assert isinstance(result.correntes, CircuitConnectionPlanCurrentResult)
    assert isinstance(result.estado_reproduzivel, ResidentialReproducibleState)
    assert result.estado_reproduzivel.calculation_fingerprint is fingerprint
    assert result.estado_reproduzivel.connection_plan is plan
    assert result.estado_reproduzivel.connection_plan_digest == (
        create_residential_connection_plan_digest(plan)
    )


def test_same_state_is_deterministic() -> None:
    supply = _supply()
    project = _project(supply)
    division = dividir_circuitos_residenciais(project)
    plan = _complete_phase_phase_plan(division, supply)
    fingerprint = _fingerprint(project)

    first = calcular_correntes_plano_ligacoes_reproduziveis(
        division,
        plano=plan,
        calculation_fingerprint=fingerprint,
    )
    second = calcular_correntes_plano_ligacoes_reproduziveis(
        division,
        plano=plan,
        calculation_fingerprint=fingerprint,
    )

    assert (
        first.estado_reproduzivel.state_digest
        == second.estado_reproduzivel.state_digest
    )
    assert (
        first.estado_reproduzivel.connection_plan_digest
        == second.estado_reproduzivel.connection_plan_digest
    )
    assert _current_signature(first.correntes) == _current_signature(second.correntes)
    assert first.correntes.circuitos_pendentes == second.correntes.circuitos_pendentes


def test_voltage_only_change_changes_fingerprint_state_and_current() -> None:
    original_supply = _supply(phase_phase_voltage="220")
    original_project = _project(original_supply)
    original_division = dividir_circuitos_residenciais(original_project)
    plan = _complete_phase_phase_plan(original_division, original_supply)

    changed_supply = _supply(phase_phase_voltage="230")
    changed_project = _project(changed_supply)
    changed_division = dividir_circuitos_residenciais(changed_project)

    original_fingerprint = _fingerprint(original_project)
    changed_fingerprint = _fingerprint(changed_project)

    original = calcular_correntes_plano_ligacoes_reproduziveis(
        original_division,
        plano=plan,
        calculation_fingerprint=original_fingerprint,
    )
    changed = calcular_correntes_plano_ligacoes_reproduziveis(
        changed_division,
        plano=plan,
        calculation_fingerprint=changed_fingerprint,
    )

    assert (
        original_fingerprint.fingerprint_digest
        != changed_fingerprint.fingerprint_digest
    )
    assert (
        original.estado_reproduzivel.connection_plan_digest
        == changed.estado_reproduzivel.connection_plan_digest
    )
    assert (
        original.estado_reproduzivel.state_digest
        != changed.estado_reproduzivel.state_digest
    )
    assert _current_signature(original.correntes) != _current_signature(
        changed.correntes
    )


def test_manual_connection_change_changes_plan_and_state_digest() -> None:
    supply = _supply()
    project = _project(supply)
    division = dividir_circuitos_residenciais(project)
    fingerprint = _fingerprint(project)

    first_plan = _single_association_plan(
        division,
        supply,
        _single_phase_connection(FaseAlimentacao.FASE_1),
    )
    second_plan = _single_association_plan(
        division,
        supply,
        _single_phase_connection(FaseAlimentacao.FASE_2),
    )

    first = calcular_correntes_plano_ligacoes_reproduziveis(
        division,
        plano=first_plan,
        calculation_fingerprint=fingerprint,
    )
    second = calcular_correntes_plano_ligacoes_reproduziveis(
        division,
        plano=second_plan,
        calculation_fingerprint=fingerprint,
    )

    assert (
        first.estado_reproduzivel.calculation_fingerprint.fingerprint_digest
        == second.estado_reproduzivel.calculation_fingerprint.fingerprint_digest
    )
    assert (
        first.estado_reproduzivel.connection_plan_digest
        != second.estado_reproduzivel.connection_plan_digest
    )
    assert (
        first.estado_reproduzivel.state_digest
        != second.estado_reproduzivel.state_digest
    )


def test_stale_plan_is_rejected_after_current_fingerprint_validation() -> None:
    supply = _supply()
    original_project = _project(supply, room_name="Sala")
    original_division = dividir_circuitos_residenciais(original_project)
    plan = _single_association_plan(
        original_division,
        supply,
        _single_phase_connection(),
    )

    current_project = _project(supply, room_name="Quarto")
    current_division = dividir_circuitos_residenciais(current_project)
    current_fingerprint = _fingerprint(current_project)

    with pytest.raises(
        EngineeringCalculationError,
        match="plano de ligacoes desatualizado",
    ):
        calcular_correntes_plano_ligacoes_reproduziveis(
            current_division,
            plano=plan,
            calculation_fingerprint=current_fingerprint,
        )


def test_project_without_explicit_supply_is_rejected() -> None:
    project = _project(None)
    division = dividir_circuitos_residenciais(project)
    external_supply = _supply()
    plan = _single_association_plan(
        division,
        external_supply,
        _single_phase_connection(),
    )
    fingerprint = _fingerprint(project)

    with pytest.raises(
        ProvenanceValidationError,
        match="sistema_alimentacao explicitamente",
    ):
        calcular_correntes_plano_ligacoes_reproduziveis(
            division,
            plano=plan,
            calculation_fingerprint=fingerprint,
        )


def test_fingerprint_from_another_technical_project_is_rejected() -> None:
    supply = _supply()
    current_project = _project(supply, room_area="12")
    another_project = _project(supply, room_area="13")
    division = dividir_circuitos_residenciais(current_project)
    plan = _single_association_plan(
        division,
        supply,
        _single_phase_connection(),
    )
    another_fingerprint = _fingerprint(another_project)

    assert (
        _fingerprint(current_project).fingerprint_digest
        != another_fingerprint.fingerprint_digest
    )

    with pytest.raises(
        ProvenanceValidationError,
        match="calculation_fingerprint nao corresponde ao projeto fornecido",
    ):
        calcular_correntes_plano_ligacoes_reproduziveis(
            division,
            plano=plan,
            calculation_fingerprint=another_fingerprint,
        )


def test_incompatible_fingerprint_fails_before_current_calculation(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    supply = _supply()
    current_project = _project(supply, room_area="12")
    another_project = _project(supply, room_area="13")
    division = dividir_circuitos_residenciais(current_project)
    plan = _single_association_plan(
        division,
        supply,
        _single_phase_connection(),
    )
    another_fingerprint = _fingerprint(another_project)

    def fail_if_called(*args: object, **kwargs: object) -> None:
        raise AssertionError("current calculation must not be called")

    monkeypatch.setattr(
        "eletrocopilot.engineering.currents.connection_reproducible."
        "calcular_correntes_plano_ligacoes_circuitos",
        fail_if_called,
    )

    with pytest.raises(
        ProvenanceValidationError,
        match="calculation_fingerprint nao corresponde ao projeto fornecido",
    ):
        calcular_correntes_plano_ligacoes_reproduziveis(
            division,
            plano=plan,
            calculation_fingerprint=another_fingerprint,
        )


def test_partial_plan_stays_explicit_and_reproducible() -> None:
    supply = _supply()
    project = _project(supply)
    division = dividir_circuitos_residenciais(project)
    plan = _single_association_plan(
        division,
        supply,
        _phase_phase_connection(),
    )
    fingerprint = _fingerprint(project)

    result = calcular_correntes_plano_ligacoes_reproduziveis(
        division,
        plano=plan,
        calculation_fingerprint=fingerprint,
    )

    expected_pending = tuple(
        circuit.identificacao for circuit in division.circuitos[1:]
    )

    assert len(plan.associacoes) == 1
    assert len(result.correntes.circuitos) == 1
    assert result.correntes.circuitos_pendentes == expected_pending
    assert result.estado_reproduzivel.connection_plan is plan
    assert result.estado_reproduzivel.connection_plan_digest == (
        create_residential_connection_plan_digest(plan)
    )


def test_three_phase_current_remains_rejected() -> None:
    supply = _supply(three_phase=True)
    project = _project(supply)
    division = dividir_circuitos_residenciais(project)
    plan = _single_association_plan(
        division,
        supply,
        _three_phase_connection(),
    )
    fingerprint = _fingerprint(project)

    with pytest.raises(
        EngineeringCalculationError,
        match="corrente de ligacao trifasica ainda nao pode ser calculada",
    ):
        calcular_correntes_plano_ligacoes_reproduziveis(
            division,
            plano=plan,
            calculation_fingerprint=fingerprint,
        )


def test_new_path_does_not_fallback_to_legacy_current_engine(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    supply = _supply()
    project = _project(supply)
    division = dividir_circuitos_residenciais(project)
    plan = _single_association_plan(
        division,
        supply,
        _single_phase_connection(),
    )
    fingerprint = _fingerprint(project)

    def fail_if_called(*args: object, **kwargs: object) -> None:
        raise AssertionError("legacy current engine must not be called")

    monkeypatch.setattr(
        "eletrocopilot.engineering.currents.residential.calcular_corrente_circuito",
        fail_if_called,
    )
    monkeypatch.setattr(
        "eletrocopilot.engineering.currents.residential."
        "calcular_correntes_divisao_circuitos",
        fail_if_called,
    )

    result = calcular_correntes_plano_ligacoes_reproduziveis(
        division,
        plano=plan,
        calculation_fingerprint=fingerprint,
    )

    assert len(result.correntes.circuitos) == 1
    assert result.correntes.circuitos[0].identificacao == (
        division.circuitos[0].identificacao
    )
