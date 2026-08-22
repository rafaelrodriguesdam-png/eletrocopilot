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
    PlanoLigacoesCircuitos,
    criar_plano_ligacoes_circuitos,
    dividir_circuitos_residenciais,
)
from eletrocopilot.engineering.circuits.residential import CircuitDivisionResult
from eletrocopilot.engineering.currents.connection_reproducible import (
    calcular_correntes_plano_ligacoes_reproduziveis,
)
from eletrocopilot.engineering.provenance.models import CalculationFingerprint
from eletrocopilot.engineering.provenance.residential import (
    create_residential_project_fingerprint,
)
from eletrocopilot.engineering.provenance.residential_connections import (
    ResidentialConnectionPlanFreshness,
)
from eletrocopilot.engineering.review.technical_state import (
    POST_24C_TECHNICAL_STATE_SCHEMA_VERSION,
    ResidentialPost24CTechnicalStateValidationError,
    construir_estado_tecnico_residencial_pos_24c,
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
    include_specific_load: bool = True,
) -> Projeto:
    loads = (
        [
            Carga(
                nome="Forno",
                tipo=TipoCarga.TUE,
                potencia_va=PotenciaVA(Decimal("2200")),
                quantidade=1,
                tensao_v=TensaoV(Decimal("220")),
            )
        ]
        if include_specific_load
        else []
    )

    return Projeto(
        nome="Casa",
        tensao_padrao_v=TensaoV(Decimal("127")),
        sistema_alimentacao=supply,
        ambientes=[
            Ambiente(
                nome=room_name,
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


def _connection(phase: FaseAlimentacao = FaseAlimentacao.FASE_1) -> LigacaoCircuito:
    return LigacaoCircuito(
        fases_utilizadas=(phase,),
        neutro_utilizado=True,
    )


def _partial_plan(
    division: CircuitDivisionResult,
    supply: SistemaAlimentacao,
    *,
    identification: str | None = None,
) -> PlanoLigacoesCircuitos:
    target = identification or division.circuitos[0].identificacao
    return criar_plano_ligacoes_circuitos(
        divisao=division,
        sistema=supply,
        associacoes=(
            AssociacaoLigacaoCircuito(
                identificacao_circuito=target,
                ligacao=_connection(),
            ),
        ),
    )


def _fingerprint(project: Projeto) -> CalculationFingerprint:
    return create_residential_project_fingerprint(
        project,
        project_schema_version="1.2",
    )


def test_sistema_explicito_sem_plano_usa_read_model_tecnico() -> None:
    supply = _supply()
    project = _project(supply)
    division = dividir_circuitos_residenciais(project)
    fingerprint = _fingerprint(project)

    state = construir_estado_tecnico_residencial_pos_24c(
        division,
        calculation_fingerprint=fingerprint,
    )

    assert state.schema_version == POST_24C_TECHNICAL_STATE_SCHEMA_VERSION
    assert state.project_name == "Casa"
    assert state.current_supply_system is supply
    assert state.plan_freshness == ResidentialConnectionPlanFreshness.NAO_DEFINIDO
    assert state.associated_circuit_ids == ()
    assert state.circuits_without_association == tuple(
        circuito.identificacao for circuito in division.circuitos
    )
    assert state.has_current_result is False
    assert state.calculated_current_circuit_ids == ()
    assert state.pending_current_circuit_ids == ()
    assert state.current_reproducible_state.connection_plan is None
    assert state.current_reproducible_state.state_digest


def test_plano_sem_alimentacao_atual_nao_inventa_freshness() -> None:
    external_supply = _supply()
    project = _project(None)
    division = dividir_circuitos_residenciais(project)
    plan = _partial_plan(division, external_supply)
    fingerprint = _fingerprint(project)

    state = construir_estado_tecnico_residencial_pos_24c(
        division,
        calculation_fingerprint=fingerprint,
        plano=plan,
    )

    assert state.current_supply_system is None
    assert state.current_plan is plan
    assert state.plan_freshness is None
    assert state.associated_circuit_ids == (plan.associacoes[0].identificacao_circuito,)
    assert state.has_current_result is False
    assert state.reproducible_freshness is None


def test_plano_parcial_atualizado_sem_resultado_nao_cria_corrente_automaticamente() -> (
    None
):
    supply = _supply()
    project = _project(supply)
    division = dividir_circuitos_residenciais(project)
    plan = _partial_plan(division, supply)
    fingerprint = _fingerprint(project)

    state = construir_estado_tecnico_residencial_pos_24c(
        division,
        calculation_fingerprint=fingerprint,
        plano=plan,
    )

    assert state.plan_freshness == ResidentialConnectionPlanFreshness.ATUALIZADO
    assert state.associated_circuit_ids == (plan.associacoes[0].identificacao_circuito,)
    assert state.circuits_without_association == tuple(
        circuito.identificacao
        for circuito in division.circuitos
        if circuito.identificacao != plan.associacoes[0].identificacao_circuito
    )
    assert state.has_current_result is False
    assert state.calculated_current_circuit_ids == ()
    assert state.pending_current_circuit_ids == ()


def test_plano_parcial_com_resultado_reproduzivel_atual_herda_ids_do_resultado() -> (
    None
):
    supply = _supply()
    project = _project(supply)
    division = dividir_circuitos_residenciais(project)
    plan = _partial_plan(division, supply)
    fingerprint = _fingerprint(project)
    result = calcular_correntes_plano_ligacoes_reproduziveis(
        division,
        plano=plan,
        calculation_fingerprint=fingerprint,
    )

    state = construir_estado_tecnico_residencial_pos_24c(
        division,
        calculation_fingerprint=fingerprint,
        plano=plan,
        resultado_correntes=result,
    )

    assert state.calculated_current_circuit_ids == tuple(
        item.identificacao for item in result.correntes.circuitos
    )
    assert state.pending_current_circuit_ids == result.correntes.circuitos_pendentes
    assert state.reproducible_freshness is not None
    assert state.reproducible_freshness.calculation_fingerprint_matches is True
    assert state.reproducible_freshness.connection_plan_digest_matches is True
    assert state.reproducible_freshness.state_digest_matches is True
    assert (
        state.current_reproducible_state.state_digest
        == result.estado_reproduzivel.state_digest
    )


def test_resultado_antigo_apos_mudanca_somente_de_tensao_mantem_plano_fresco() -> None:
    original_supply = _supply(phase_phase_voltage="220")
    original_project = _project(original_supply)
    original_division = dividir_circuitos_residenciais(original_project)
    original_plan = _partial_plan(original_division, original_supply)
    original_fingerprint = _fingerprint(original_project)
    original_result = calcular_correntes_plano_ligacoes_reproduziveis(
        original_division,
        plano=original_plan,
        calculation_fingerprint=original_fingerprint,
    )

    changed_supply = _supply(phase_phase_voltage="230")
    changed_project = _project(changed_supply)
    changed_division = dividir_circuitos_residenciais(changed_project)
    changed_fingerprint = _fingerprint(changed_project)

    state = construir_estado_tecnico_residencial_pos_24c(
        changed_division,
        calculation_fingerprint=changed_fingerprint,
        plano=original_plan,
        resultado_correntes=original_result,
    )

    assert state.plan_freshness == ResidentialConnectionPlanFreshness.ATUALIZADO
    assert state.reproducible_freshness is not None
    assert state.reproducible_freshness.calculation_fingerprint_matches is False
    assert state.reproducible_freshness.connection_plan_digest_matches is True
    assert state.reproducible_freshness.state_digest_matches is False


def test_plano_antigo_apos_alteracao_estrutural_da_divisao_fica_desatualizado() -> None:
    supply = _supply()
    original_project = _project(supply, room_name="Sala")
    original_division = dividir_circuitos_residenciais(original_project)
    original_plan = _partial_plan(original_division, supply)

    changed_project = _project(supply, room_name="Quarto")
    changed_division = dividir_circuitos_residenciais(changed_project)
    changed_fingerprint = _fingerprint(changed_project)

    state = construir_estado_tecnico_residencial_pos_24c(
        changed_division,
        calculation_fingerprint=changed_fingerprint,
        plano=original_plan,
    )

    assert state.plan_freshness == ResidentialConnectionPlanFreshness.DESATUALIZADO
    assert state.has_current_result is False


def test_fingerprint_do_projeto_incorreto_falha_com_excecao_especifica() -> None:
    supply = _supply()
    project = _project(supply)
    division = dividir_circuitos_residenciais(project)
    other_project = _project(supply, room_name="Quarto")
    wrong_fingerprint = _fingerprint(other_project)

    with pytest.raises(ResidentialPost24CTechnicalStateValidationError):
        construir_estado_tecnico_residencial_pos_24c(
            division,
            calculation_fingerprint=wrong_fingerprint,
        )


def test_determinismo_e_immutabilidade_do_read_model() -> None:
    supply = _supply()
    project = _project(supply)
    division = dividir_circuitos_residenciais(project)
    plan = _partial_plan(division, supply)
    fingerprint = _fingerprint(project)

    first = construir_estado_tecnico_residencial_pos_24c(
        division,
        calculation_fingerprint=fingerprint,
        plano=plan,
    )
    second = construir_estado_tecnico_residencial_pos_24c(
        division,
        calculation_fingerprint=fingerprint,
        plano=plan,
    )

    assert first == second
    assert first.schema_version == second.schema_version
    assert first.current_circuit_ids == second.current_circuit_ids
    with pytest.raises(FrozenInstanceError):
        first.project_name = "Mutado"  # type: ignore[misc]
