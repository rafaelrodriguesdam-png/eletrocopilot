"""Tests for Streamlit circuit connection presentation helpers."""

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
    CircuitDivisionResult,
    PlanoLigacoesCircuitos,
    dividir_circuitos_residenciais,
)
from eletrocopilot.engineering.exceptions import EngineeringCalculationError
from eletrocopilot.presentation.streamlit.circuit_connections import (
    StreamlitCircuitConnectionPlanState,
    StreamlitCircuitConnectionSelection,
    StreamlitCircuitConnectionValidationError,
    build_streamlit_circuit_connection_options,
    build_streamlit_circuit_connection_plan,
    determine_streamlit_circuit_connection_plan_state,
    format_streamlit_circuit_connection,
)


def _supply(
    *,
    phases: tuple[FaseAlimentacao, ...] = (
        FaseAlimentacao.FASE_1,
        FaseAlimentacao.FASE_2,
    ),
    neutral: bool = True,
) -> SistemaAlimentacao:
    return SistemaAlimentacao(
        fases_disponiveis=phases,
        neutro_disponivel=neutral,
        tensao_fase_neutro_v=(TensaoV(Decimal("127")) if neutral else None),
        tensao_fase_fase_v=(TensaoV(Decimal("220")) if len(phases) >= 2 else None),
        origem_dados=OrigemDadosAlimentacao.DECLARADA_USUARIO,
    )


def _division() -> CircuitDivisionResult:
    project = Projeto(
        nome="Casa",
        tensao_padrao_v=TensaoV(Decimal("127")),
        ambientes=[
            Ambiente(
                nome="Cozinha",
                tipo=TipoAmbiente.COZINHA,
                area_m2=AreaM2(Decimal("10")),
                perimetro_m=PerimetroM(Decimal("13")),
                cargas=[
                    Carga(
                        nome="Forno",
                        tipo=TipoCarga.TUE,
                        potencia_va=PotenciaVA(Decimal("2200")),
                        quantidade=1,
                        tensao_v=TensaoV(Decimal("220")),
                    )
                ],
            )
        ],
    )
    return dividir_circuitos_residenciais(project)


def test_biphasic_supply_lists_all_structurally_valid_manual_choices() -> None:
    options = build_streamlit_circuit_connection_options(_supply())

    assert tuple(
        (
            option.fases_utilizadas,
            option.neutro_utilizado,
        )
        for option in options
    ) == (
        ((FaseAlimentacao.FASE_1,), True),
        ((FaseAlimentacao.FASE_2,), True),
        (
            (
                FaseAlimentacao.FASE_1,
                FaseAlimentacao.FASE_2,
            ),
            False,
        ),
        (
            (
                FaseAlimentacao.FASE_1,
                FaseAlimentacao.FASE_2,
            ),
            True,
        ),
    )


def test_supply_without_neutral_does_not_offer_phase_neutral_choices() -> None:
    options = build_streamlit_circuit_connection_options(_supply(neutral=False))

    assert len(options) == 1
    assert options[0].fases_utilizadas == (
        FaseAlimentacao.FASE_1,
        FaseAlimentacao.FASE_2,
    )
    assert not options[0].neutro_utilizado


def test_connection_label_is_compact_and_human_readable() -> None:
    assert (
        format_streamlit_circuit_connection(
            LigacaoCircuito(
                fases_utilizadas=(FaseAlimentacao.FASE_1,),
                neutro_utilizado=True,
            )
        )
        == "F1 + N"
    )

    assert (
        format_streamlit_circuit_connection(
            LigacaoCircuito(
                fases_utilizadas=(
                    FaseAlimentacao.FASE_1,
                    FaseAlimentacao.FASE_2,
                ),
                neutro_utilizado=False,
            )
        )
        == "F1 + F2"
    )


def test_partial_manual_selection_builds_partial_plan() -> None:
    division = _division()
    supply = _supply()

    first_id = division.circuitos[0].identificacao
    second_id = division.circuitos[1].identificacao

    plan = build_streamlit_circuit_connection_plan(
        divisao=division,
        sistema=supply,
        selecoes=(
            StreamlitCircuitConnectionSelection(
                identificacao_circuito=first_id,
                ligacao=LigacaoCircuito(
                    fases_utilizadas=(FaseAlimentacao.FASE_2,),
                    neutro_utilizado=True,
                ),
            ),
            StreamlitCircuitConnectionSelection(
                identificacao_circuito=second_id,
                ligacao=None,
            ),
        ),
    )

    assert plan is not None
    assert len(plan.associacoes) == 1
    assert plan.associacoes[0].identificacao_circuito == first_id
    assert plan.associacoes[0].ligacao.fases_utilizadas == (FaseAlimentacao.FASE_2,)


def test_all_undefined_manual_selections_mean_no_plan() -> None:
    division = _division()
    supply = _supply()

    selections = tuple(
        StreamlitCircuitConnectionSelection(
            identificacao_circuito=circuit.identificacao,
            ligacao=None,
        )
        for circuit in division.circuitos
    )

    assert (
        build_streamlit_circuit_connection_plan(
            divisao=division,
            sistema=supply,
            selecoes=selections,
        )
        is None
    )


def test_duplicate_circuit_selection_is_rejected() -> None:
    division = _division()
    supply = _supply()
    circuit_id = division.circuitos[0].identificacao

    with pytest.raises(
        StreamlitCircuitConnectionValidationError,
        match="duas selecoes",
    ):
        build_streamlit_circuit_connection_plan(
            divisao=division,
            sistema=supply,
            selecoes=(
                StreamlitCircuitConnectionSelection(
                    identificacao_circuito=circuit_id,
                    ligacao=None,
                ),
                StreamlitCircuitConnectionSelection(
                    identificacao_circuito=circuit_id,
                    ligacao=None,
                ),
            ),
        )


def test_connection_incompatible_with_supply_is_rejected_by_core() -> None:
    division = _division()
    supply = _supply()

    with pytest.raises(
        EngineeringCalculationError,
        match="fases indisponiveis",
    ):
        build_streamlit_circuit_connection_plan(
            divisao=division,
            sistema=supply,
            selecoes=(
                StreamlitCircuitConnectionSelection(
                    identificacao_circuito=(division.circuitos[0].identificacao),
                    ligacao=LigacaoCircuito(
                        fases_utilizadas=(FaseAlimentacao.FASE_3,),
                        neutro_utilizado=True,
                    ),
                ),
            ),
        )


def test_streamlit_connection_selection_is_immutable() -> None:
    selection = StreamlitCircuitConnectionSelection(
        identificacao_circuito="CIR-01",
        ligacao=None,
    )

    with pytest.raises(FrozenInstanceError):
        selection.ligacao = LigacaoCircuito(  # type: ignore[misc]
            fases_utilizadas=(FaseAlimentacao.FASE_1,),
            neutro_utilizado=True,
        )


def test_undefined_selection_for_unknown_circuit_is_rejected() -> None:
    division = _division()
    supply = _supply()

    with pytest.raises(
        StreamlitCircuitConnectionValidationError,
        match="circuito inexistente",
    ):
        build_streamlit_circuit_connection_plan(
            divisao=division,
            sistema=supply,
            selecoes=(
                StreamlitCircuitConnectionSelection(
                    identificacao_circuito="CIR-INEXISTENTE",
                    ligacao=None,
                ),
            ),
        )


def _manual_plan() -> tuple[
    CircuitDivisionResult,
    SistemaAlimentacao,
    PlanoLigacoesCircuitos,
]:
    division = _division()
    supply = _supply()

    plan = build_streamlit_circuit_connection_plan(
        divisao=division,
        sistema=supply,
        selecoes=(
            StreamlitCircuitConnectionSelection(
                identificacao_circuito=division.circuitos[0].identificacao,
                ligacao=LigacaoCircuito(
                    fases_utilizadas=(FaseAlimentacao.FASE_1,),
                    neutro_utilizado=True,
                ),
            ),
        ),
    )

    assert plan is not None
    return division, supply, plan


def test_connection_plan_state_is_not_defined_without_plan() -> None:
    division = _division()

    assert (
        determine_streamlit_circuit_connection_plan_state(
            plano=None,
            divisao=division,
            sistema=_supply(),
        )
        == StreamlitCircuitConnectionPlanState.NAO_DEFINIDO
    )


def test_connection_plan_state_is_current_for_same_division_and_supply() -> None:
    division, supply, plan = _manual_plan()

    assert (
        determine_streamlit_circuit_connection_plan_state(
            plano=plan,
            divisao=division,
            sistema=supply,
        )
        == StreamlitCircuitConnectionPlanState.ATUALIZADO
    )


def test_connection_plan_state_is_stale_after_supply_topology_change() -> None:
    division, _supply_original, plan = _manual_plan()

    changed_supply = _supply(
        phases=(
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_2,
            FaseAlimentacao.FASE_3,
        ),
    )

    assert (
        determine_streamlit_circuit_connection_plan_state(
            plano=plan,
            divisao=division,
            sistema=changed_supply,
        )
        == StreamlitCircuitConnectionPlanState.DESATUALIZADO
    )


def test_existing_plan_is_stale_when_supply_is_removed() -> None:
    division, _supply_original, plan = _manual_plan()

    assert (
        determine_streamlit_circuit_connection_plan_state(
            plano=plan,
            divisao=division,
            sistema=None,
        )
        == StreamlitCircuitConnectionPlanState.DESATUALIZADO
    )
