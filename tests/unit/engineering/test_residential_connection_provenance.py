"""Tests for residential reproducible state with explicit circuit connections."""

from __future__ import annotations

from dataclasses import FrozenInstanceError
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
    CircuitDivisionResult,
    PlanoLigacoesCircuitos,
    criar_plano_ligacoes_circuitos,
    dividir_circuitos_residenciais,
)
from eletrocopilot.engineering.provenance import (
    CalculationFingerprint,
    ProvenanceValidationError,
)
from eletrocopilot.engineering.provenance.residential import (
    create_residential_project_fingerprint,
)
from eletrocopilot.engineering.provenance.residential_connections import (
    ResidentialConnectionPlanFreshness,
    ResidentialReproducibleFreshness,
    create_residential_connection_plan_digest,
    create_residential_reproducible_state,
    determine_residential_connection_plan_freshness,
    determine_residential_reproducible_freshness,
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


def _project(supply: SistemaAlimentacao) -> Projeto:
    return Projeto(
        nome="Casa",
        tensao_padrao_v=TensaoV(Decimal("127")),
        sistema_alimentacao=supply,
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
                cargas=[
                    Carga(
                        nome="Forno",
                        tipo=TipoCarga.TUE,
                        potencia_va=PotenciaVA(Decimal("2200")),
                        quantidade=1,
                        tensao_v=TensaoV(Decimal("220")),
                    )
                ],
            ),
        ],
    )


def _connection(phase: FaseAlimentacao) -> LigacaoCircuito:
    return LigacaoCircuito(
        fases_utilizadas=(phase,),
        neutro_utilizado=True,
    )


def _plan(
    project: Projeto,
    supply: SistemaAlimentacao,
    *,
    phase: FaseAlimentacao = FaseAlimentacao.FASE_1,
) -> tuple[CircuitDivisionResult, PlanoLigacoesCircuitos]:
    division = dividir_circuitos_residenciais(project)
    plan = criar_plano_ligacoes_circuitos(
        divisao=division,
        sistema=supply,
        associacoes=(
            AssociacaoLigacaoCircuito(
                identificacao_circuito="CIR-ESP-01",
                ligacao=_connection(phase),
            ),
        ),
    )
    return division, plan


def _fingerprint(project: Projeto) -> CalculationFingerprint:
    return create_residential_project_fingerprint(
        project,
        project_schema_version="1.1",
    )


def test_connection_plan_digest_is_deterministic() -> None:
    supply = _supply()
    project = _project(supply)
    _, first = _plan(project, supply)
    _, second = _plan(project, supply)

    assert create_residential_connection_plan_digest(
        first
    ) == create_residential_connection_plan_digest(second)


def test_manual_connection_choice_changes_composite_state_only_through_plan() -> None:
    supply = _supply()
    project = _project(supply)
    fingerprint = _fingerprint(project)
    _, first_plan = _plan(
        project,
        supply,
        phase=FaseAlimentacao.FASE_1,
    )
    _, second_plan = _plan(
        project,
        supply,
        phase=FaseAlimentacao.FASE_2,
    )

    first_state = create_residential_reproducible_state(
        calculation_fingerprint=fingerprint,
        connection_plan=first_plan,
    )
    second_state = create_residential_reproducible_state(
        calculation_fingerprint=fingerprint,
        connection_plan=second_plan,
    )

    assert (
        first_state.calculation_fingerprint.fingerprint_digest
        == second_state.calculation_fingerprint.fingerprint_digest
    )
    assert first_state.connection_plan_digest != second_state.connection_plan_digest
    assert first_state.state_digest != second_state.state_digest


def test_voltage_change_keeps_plan_fresh_but_changes_reproducible_state() -> None:
    original_supply = _supply(phase_phase_voltage="220")
    original_project = _project(original_supply)
    _, plan = _plan(original_project, original_supply)

    changed_supply = _supply(phase_phase_voltage="230")
    changed_project = _project(changed_supply)
    changed_division = dividir_circuitos_residenciais(changed_project)

    assert (
        determine_residential_connection_plan_freshness(
            connection_plan=plan,
            division=changed_division,
            supply_system=changed_supply,
        )
        == ResidentialConnectionPlanFreshness.ATUALIZADO
    )

    original_state = create_residential_reproducible_state(
        calculation_fingerprint=_fingerprint(original_project),
        connection_plan=plan,
    )
    changed_state = create_residential_reproducible_state(
        calculation_fingerprint=_fingerprint(changed_project),
        connection_plan=plan,
    )

    assert original_state.connection_plan_digest == changed_state.connection_plan_digest
    assert original_state.state_digest != changed_state.state_digest


def test_topology_change_marks_plan_stale() -> None:
    original_supply = _supply()
    project = _project(original_supply)
    _, plan = _plan(project, original_supply)

    changed_supply = _supply(three_phase=True)
    changed_project = _project(changed_supply)
    changed_division = dividir_circuitos_residenciais(changed_project)

    assert (
        determine_residential_connection_plan_freshness(
            connection_plan=plan,
            division=changed_division,
            supply_system=changed_supply,
        )
        == ResidentialConnectionPlanFreshness.DESATUALIZADO
    )


def test_missing_plan_has_explicit_freshness_and_reproducible_state() -> None:
    supply = _supply()
    project = _project(supply)
    division = dividir_circuitos_residenciais(project)
    fingerprint = _fingerprint(project)

    assert (
        determine_residential_connection_plan_freshness(
            connection_plan=None,
            division=division,
            supply_system=supply,
        )
        == ResidentialConnectionPlanFreshness.NAO_DEFINIDO
    )

    first = create_residential_reproducible_state(
        calculation_fingerprint=fingerprint,
        connection_plan=None,
    )
    second = create_residential_reproducible_state(
        calculation_fingerprint=fingerprint,
        connection_plan=None,
    )

    assert first.connection_plan is None
    assert first.connection_plan_digest is None
    assert first.state_digest == second.state_digest


def test_reproducible_state_rejects_invalid_fingerprint() -> None:
    with pytest.raises(
        ProvenanceValidationError,
        match="CalculationFingerprint",
    ):
        create_residential_reproducible_state(
            calculation_fingerprint=object(),  # type: ignore[arg-type]
            connection_plan=None,
        )


def test_reproducible_state_is_immutable() -> None:
    supply = _supply()
    project = _project(supply)
    _, plan = _plan(project, supply)

    state = create_residential_reproducible_state(
        calculation_fingerprint=_fingerprint(project),
        connection_plan=plan,
    )

    with pytest.raises(FrozenInstanceError):
        state.state_digest = "0" * 64  # type: ignore[misc]


def test_freshness_rejects_invalid_current_engineering_state() -> None:
    supply = _supply()
    project = _project(supply)
    division = dividir_circuitos_residenciais(project)

    with pytest.raises(
        ProvenanceValidationError,
        match="CircuitDivisionResult",
    ):
        determine_residential_connection_plan_freshness(
            connection_plan=None,
            division=object(),  # type: ignore[arg-type]
            supply_system=supply,
        )

    with pytest.raises(
        ProvenanceValidationError,
        match="SistemaAlimentacao",
    ):
        determine_residential_connection_plan_freshness(
            connection_plan=None,
            division=division,
            supply_system=object(),  # type: ignore[arg-type]
        )


def test_freshness_rejects_invalid_connection_plan() -> None:
    supply = _supply()
    project = _project(supply)
    division = dividir_circuitos_residenciais(project)

    with pytest.raises(
        ProvenanceValidationError,
        match="PlanoLigacoesCircuitos",
    ):
        determine_residential_connection_plan_freshness(
            connection_plan=object(),  # type: ignore[arg-type]
            division=division,
            supply_system=supply,
        )


def test_composite_freshness_matches_identical_current_state() -> None:
    supply = _supply()
    project = _project(supply)
    division, plan = _plan(project, supply)
    fingerprint = _fingerprint(project)

    generated = create_residential_reproducible_state(
        calculation_fingerprint=fingerprint,
        connection_plan=plan,
    )

    freshness = determine_residential_reproducible_freshness(
        generated_state=generated,
        current_calculation_fingerprint=fingerprint,
        current_connection_plan=plan,
        current_division=division,
        current_supply_system=supply,
    )

    assert freshness.connection_plan_freshness == (
        ResidentialConnectionPlanFreshness.ATUALIZADO
    )
    assert freshness.calculation_fingerprint_matches
    assert freshness.connection_plan_digest_matches
    assert freshness.state_digest_matches


def test_voltage_change_stales_calculation_but_preserves_connection_plan() -> None:
    original_supply = _supply(phase_phase_voltage="220")
    original_project = _project(original_supply)
    _, plan = _plan(original_project, original_supply)

    generated = create_residential_reproducible_state(
        calculation_fingerprint=_fingerprint(original_project),
        connection_plan=plan,
    )

    current_supply = _supply(phase_phase_voltage="230")
    current_project = _project(current_supply)
    current_division = dividir_circuitos_residenciais(current_project)

    freshness = determine_residential_reproducible_freshness(
        generated_state=generated,
        current_calculation_fingerprint=_fingerprint(current_project),
        current_connection_plan=plan,
        current_division=current_division,
        current_supply_system=current_supply,
    )

    assert freshness.connection_plan_freshness == (
        ResidentialConnectionPlanFreshness.ATUALIZADO
    )
    assert not freshness.calculation_fingerprint_matches
    assert freshness.connection_plan_digest_matches
    assert not freshness.state_digest_matches


def test_manual_connection_change_stales_state_without_staling_calculation() -> None:
    supply = _supply()
    project = _project(supply)
    division, generated_plan = _plan(
        project,
        supply,
        phase=FaseAlimentacao.FASE_1,
    )
    _, current_plan = _plan(
        project,
        supply,
        phase=FaseAlimentacao.FASE_2,
    )
    fingerprint = _fingerprint(project)

    generated = create_residential_reproducible_state(
        calculation_fingerprint=fingerprint,
        connection_plan=generated_plan,
    )

    freshness = determine_residential_reproducible_freshness(
        generated_state=generated,
        current_calculation_fingerprint=fingerprint,
        current_connection_plan=current_plan,
        current_division=division,
        current_supply_system=supply,
    )

    assert freshness.connection_plan_freshness == (
        ResidentialConnectionPlanFreshness.ATUALIZADO
    )
    assert freshness.calculation_fingerprint_matches
    assert not freshness.connection_plan_digest_matches
    assert not freshness.state_digest_matches


def test_topology_change_marks_current_plan_stale_independently() -> None:
    original_supply = _supply()
    original_project = _project(original_supply)
    _, plan = _plan(original_project, original_supply)

    generated = create_residential_reproducible_state(
        calculation_fingerprint=_fingerprint(original_project),
        connection_plan=plan,
    )

    current_supply = _supply(three_phase=True)
    current_project = _project(current_supply)
    current_division = dividir_circuitos_residenciais(current_project)

    freshness = determine_residential_reproducible_freshness(
        generated_state=generated,
        current_calculation_fingerprint=_fingerprint(current_project),
        current_connection_plan=plan,
        current_division=current_division,
        current_supply_system=current_supply,
    )

    assert freshness.connection_plan_freshness == (
        ResidentialConnectionPlanFreshness.DESATUALIZADO
    )
    assert not freshness.calculation_fingerprint_matches
    assert freshness.connection_plan_digest_matches
    assert not freshness.state_digest_matches


def test_removing_current_plan_stales_composite_state_explicitly() -> None:
    supply = _supply()
    project = _project(supply)
    division, plan = _plan(project, supply)
    fingerprint = _fingerprint(project)

    generated = create_residential_reproducible_state(
        calculation_fingerprint=fingerprint,
        connection_plan=plan,
    )

    freshness = determine_residential_reproducible_freshness(
        generated_state=generated,
        current_calculation_fingerprint=fingerprint,
        current_connection_plan=None,
        current_division=division,
        current_supply_system=supply,
    )

    assert freshness.connection_plan_freshness == (
        ResidentialConnectionPlanFreshness.NAO_DEFINIDO
    )
    assert freshness.calculation_fingerprint_matches
    assert not freshness.connection_plan_digest_matches
    assert not freshness.state_digest_matches


def test_missing_plan_can_still_match_generated_missing_plan_state() -> None:
    supply = _supply()
    project = _project(supply)
    division = dividir_circuitos_residenciais(project)
    fingerprint = _fingerprint(project)

    generated = create_residential_reproducible_state(
        calculation_fingerprint=fingerprint,
        connection_plan=None,
    )

    freshness = determine_residential_reproducible_freshness(
        generated_state=generated,
        current_calculation_fingerprint=fingerprint,
        current_connection_plan=None,
        current_division=division,
        current_supply_system=supply,
    )

    assert freshness.connection_plan_freshness == (
        ResidentialConnectionPlanFreshness.NAO_DEFINIDO
    )
    assert freshness.calculation_fingerprint_matches
    assert freshness.connection_plan_digest_matches
    assert freshness.state_digest_matches


def test_composite_freshness_is_immutable_and_validates_boolean_fields() -> None:
    freshness = ResidentialReproducibleFreshness(
        connection_plan_freshness=ResidentialConnectionPlanFreshness.NAO_DEFINIDO,
        calculation_fingerprint_matches=True,
        connection_plan_digest_matches=True,
        state_digest_matches=True,
    )

    with pytest.raises(FrozenInstanceError):
        freshness.state_digest_matches = False  # type: ignore[misc]

    with pytest.raises(
        ProvenanceValidationError,
        match="calculation_fingerprint_matches",
    ):
        ResidentialReproducibleFreshness(
            connection_plan_freshness=(ResidentialConnectionPlanFreshness.NAO_DEFINIDO),
            calculation_fingerprint_matches=1,  # type: ignore[arg-type]
            connection_plan_digest_matches=True,
            state_digest_matches=True,
        )


def test_composite_freshness_rejects_incoherent_state_digest() -> None:
    impossible_states = (
        (False, True, True),
        (True, False, True),
        (True, True, False),
    )

    for calculation_matches, plan_matches, state_matches in impossible_states:
        with pytest.raises(
            ProvenanceValidationError,
            match="componentes do estado reproduzivel",
        ):
            ResidentialReproducibleFreshness(
                connection_plan_freshness=(
                    ResidentialConnectionPlanFreshness.ATUALIZADO
                ),
                calculation_fingerprint_matches=calculation_matches,
                connection_plan_digest_matches=plan_matches,
                state_digest_matches=state_matches,
            )
