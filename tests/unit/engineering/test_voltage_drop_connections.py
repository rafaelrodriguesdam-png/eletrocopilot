"""Current-plan binding, per-circuit isolation and stale-result detection."""

from __future__ import annotations

from dataclasses import FrozenInstanceError, replace
from decimal import ROUND_DOWN, Decimal, Inexact, localcontext
from typing import Any
from unittest.mock import patch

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
    MaterialCondutor,
    OrigemDadosAlimentacao,
    TipoAmbiente,
    TipoCarga,
)
from eletrocopilot.domain.value_objects import (
    AreaM2,
    BitolaCondutorMM2,
    ComprimentoM,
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
from eletrocopilot.engineering.circuits.connections import (
    criar_assinatura_composicao_circuito,
)
from eletrocopilot.engineering.exceptions import EngineeringCalculationError
from eletrocopilot.engineering.provenance import (
    CalculationFingerprint,
    ProvenanceValidationError,
)
from eletrocopilot.engineering.provenance.residential import (
    create_residential_project_fingerprint,
)
from eletrocopilot.engineering.voltage_drop import (
    CircuitVoltageDropDeclaration,
    CircuitVoltageDropPlanResult,
    CircuitVoltageDropState,
    DeclaredVoltageDropLimit,
    VoltageDropCableParameters,
    VoltageDropHypothesis,
    avaliar_queda_tensao_circuitos,
    queda_tensao_circuitos_esta_atualizada,
)

D = Decimal
F = FaseAlimentacao
MODULE = "eletrocopilot.engineering.voltage_drop.connections."


def _division() -> CircuitDivisionResult:
    supply = SistemaAlimentacao(
        fases_disponiveis=(F.FASE_1, F.FASE_2, F.FASE_3),
        neutro_disponivel=True,
        tensao_fase_neutro_v=TensaoV(D("127")),
        tensao_fase_fase_v=TensaoV(D("220")),
        origem_dados=OrigemDadosAlimentacao.EXEMPLO_ACADEMICO,
    )
    project = Projeto(
        nome="Projeto ficticio",
        tensao_padrao_v=TensaoV(D("127")),
        sistema_alimentacao=supply,
        ambientes=[
            Ambiente(
                nome="Sala",
                tipo=TipoAmbiente.SALA,
                area_m2=AreaM2(D("12")),
                perimetro_m=PerimetroM(D("14")),
            ),
            Ambiente(
                nome="Cozinha",
                tipo=TipoAmbiente.COZINHA,
                area_m2=AreaM2(D("9")),
                perimetro_m=PerimetroM(D("12")),
                cargas=[
                    Carga(
                        nome="Forno ficticio",
                        tipo=TipoCarga.TUE,
                        potencia_va=PotenciaVA(D("2200")),
                        tensao_v=TensaoV(D("220")),
                    )
                ],
            ),
        ],
    )
    return dividir_circuitos_residenciais(project)


def _fingerprint(division: CircuitDivisionResult) -> CalculationFingerprint:
    return create_residential_project_fingerprint(
        division.projeto, project_schema_version="1.5"
    )


def _plan(
    division: CircuitDivisionResult,
    selections: dict[str, LigacaoCircuito] | None = None,
) -> PlanoLigacoesCircuitos:
    supply = division.projeto.sistema_alimentacao
    assert supply is not None
    choices = (
        selections
        if selections is not None
        else {"CIR-ILU-01": LigacaoCircuito((F.FASE_1, F.FASE_2), False)}
    )
    return criar_plano_ligacoes_circuitos(
        divisao=division,
        sistema=supply,
        associacoes=tuple(
            AssociacaoLigacaoCircuito(key, value) for key, value in choices.items()
        ),
    )


def _declaration(
    division: CircuitDivisionResult, identifier: str = "CIR-ILU-01"
) -> CircuitVoltageDropDeclaration:
    circuit = next(
        item for item in division.circuitos if item.identificacao == identifier
    )
    return CircuitVoltageDropDeclaration(
        identifier,
        criar_assinatura_composicao_circuito(circuit),
        ComprimentoM(D("50")),
        VoltageDropCableParameters(
            D("2"),
            D("1"),
            MaterialCondutor.COBRE,
            BitolaCondutorMM2(D("10")),
            "Cabo ficticio",
            D("70"),
            D("60"),
            "Dois condutores iguais",
            "Fonte sintetica",
            "1",
        ),
        D("1"),
        VoltageDropHypothesis.TWO_EQUAL_CONDUCTORS_SINUSOIDAL_END_LOAD,
        "Hipotese senoidal concentrada declarada.",
    )


def _run(
    division: CircuitDivisionResult,
    plan: PlanoLigacoesCircuitos | None,
    declarations: tuple[CircuitVoltageDropDeclaration, ...],
    fingerprint: CalculationFingerprint | None = None,
) -> CircuitVoltageDropPlanResult:
    return avaliar_queda_tensao_circuitos(
        division,
        plano=plan,
        calculation_fingerprint=(
            fingerprint if fingerprint is not None else _fingerprint(division)
        ),
        declaracoes=declarations,
    )


def _fresh(
    result: CircuitVoltageDropPlanResult,
    division: CircuitDivisionResult,
    plan: PlanoLigacoesCircuitos | None,
    declarations: tuple[CircuitVoltageDropDeclaration, ...],
    fingerprint: CalculationFingerprint | None = None,
) -> bool:
    return queda_tensao_circuitos_esta_atualizada(
        result,
        division,
        plano=plan,
        calculation_fingerprint=(
            fingerprint if fingerprint is not None else _fingerprint(division)
        ),
        declaracoes=declarations,
    )


def test_partial_plan_uses_only_its_actual_voltage_and_current() -> None:
    division = _division()
    plan = _plan(division)
    declarations = (_declaration(division),)
    result = _run(division, plan, declarations)
    outcomes = {item.identificacao_circuito: item for item in result.circuitos}
    lighting = outcomes["CIR-ILU-01"]
    assert lighting.estado is CircuitVoltageDropState.CALCULADO
    assert lighting.corrente is not None and lighting.resultado is not None
    assert lighting.corrente.tensao.valor == D("220")
    assert lighting.corrente.origem_tensao == "ligacao_sistema_alimentacao"
    assert lighting.resultado.entrada.tensao == lighting.corrente.tensao
    assert lighting.resultado.entrada.corrente == lighting.corrente.corrente
    assert lighting.corrente.corrente.valor == D("1.181818181818181818181818182")
    assert lighting.resultado.queda_v == D("0.2363636363636363636363636364")
    assert all(
        item.estado is CircuitVoltageDropState.PENDENTE
        and item.resultado is None
        and item.corrente is None
        for item in result.circuitos
        if item.identificacao_circuito != "CIR-ILU-01"
    )
    assert _fresh(result, division, plan, declarations)


def test_missing_supply_plan_and_parameters_never_receive_a_fallback() -> None:
    division = _division()
    assert all(
        item.resultado is None and item.estado is CircuitVoltageDropState.PENDENTE
        for item in _run(division, None, ()).circuitos
    )
    result = _run(division, _plan(division), ())
    assert (
        next(
            item
            for item in result.circuitos
            if item.identificacao_circuito == "CIR-ILU-01"
        ).motivo
        == "parametros_nao_declarados"
    )
    project = replace(division.projeto, sistema_alimentacao=None)
    no_supply = dividir_circuitos_residenciais(project)
    assert all(
        item.motivo == "alimentacao_nao_declarada"
        for item in _run(no_supply, None, ()).circuitos
    )


def test_stale_plan_is_explicitly_blocked_for_all_circuits() -> None:
    division = _division()
    plan = _plan(division)
    declaration = _declaration(division)
    old_result = _run(division, plan, (declaration,))
    supply = division.projeto.sistema_alimentacao
    assert supply is not None
    updated_project = replace(
        division.projeto,
        sistema_alimentacao=replace(
            supply, fases_disponiveis=(F.FASE_1,), tensao_fase_fase_v=None
        ),
    )
    updated = dividir_circuitos_residenciais(updated_project)
    assert not _fresh(old_result, updated, plan, (declaration,))
    result = _run(updated, plan, (declaration,))
    assert all(
        item.estado is CircuitVoltageDropState.REVISAR
        and item.resultado is None
        and item.corrente is None
        for item in result.circuitos
    )


def test_changed_composition_requires_explicit_review_and_orphans_are_retained() -> (
    None
):
    division = _division()
    declaration = _declaration(division)
    project = replace(
        division.projeto,
        ambientes=[
            *division.projeto.ambientes,
            Ambiente(
                nome="Quarto ficticio",
                tipo=TipoAmbiente.DORMITORIO,
                area_m2=AreaM2(D("10")),
                perimetro_m=PerimetroM(D("12")),
            ),
        ],
    )
    updated = dividir_circuitos_residenciais(project)
    orphan = replace(declaration, identificacao_circuito="CIR-REMOVIDO")
    result = _run(updated, _plan(updated), (declaration, orphan))
    lighting = next(
        item for item in result.circuitos if item.identificacao_circuito == "CIR-ILU-01"
    )
    assert lighting.estado is CircuitVoltageDropState.REVISAR
    assert lighting.motivo == "composicao_alterada" and lighting.resultado is None
    assert result.declaracoes_orfas == ("CIR-REMOVIDO",)
    reviewed = _declaration(updated)
    assert _run(updated, _plan(updated), (reviewed,)).circuitos[1].resultado is not None


def test_one_unsupported_or_incompatible_connection_does_not_hide_valid_circuits() -> (
    None
):
    division = _division()
    declarations = tuple(
        _declaration(division, c.identificacao) for c in division.circuitos
    )
    plan = _plan(
        division,
        {
            "CIR-ILU-01": LigacaoCircuito((F.FASE_1, F.FASE_2, F.FASE_3), False),
            "CIR-TUG-GER-01": LigacaoCircuito((F.FASE_1,), True),
            "CIR-ESP-01": LigacaoCircuito((F.FASE_1,), True),
        },
    )
    result = _run(division, plan, declarations)
    outcomes = {item.identificacao_circuito: item for item in result.circuitos}
    assert outcomes["CIR-ILU-01"].estado is CircuitVoltageDropState.FORA_APLICABILIDADE
    assert outcomes["CIR-ILU-01"].resultado is None
    assert outcomes["CIR-TUG-GER-01"].estado is CircuitVoltageDropState.CALCULADO
    assert outcomes["CIR-ESP-01"].estado is CircuitVoltageDropState.REVISAR
    assert outcomes["CIR-ESP-01"].resultado is None


def test_wrong_fingerprint_and_stale_derived_division_are_rejected() -> None:
    division = _division()
    plan = _plan(division)
    old = _fingerprint(division)
    division.projeto.ambientes[1].cargas[0].potencia_va = PotenciaVA(D("4400"))
    with pytest.raises(ProvenanceValidationError, match="fingerprint"):
        _run(division, plan, (), old)
    # Fresh project fingerprint must not make old derived circuit totals usable.
    with pytest.raises(EngineeringCalculationError, match="divisao"):
        _run(division, plan, (), _fingerprint(division))


def test_same_ids_with_power_or_voltage_changes_invalidate_previous_result() -> None:
    division = _division()
    declaration = _declaration(division)
    plan = _plan(division)
    result = _run(division, plan, (declaration,))
    supply = division.projeto.sistema_alimentacao
    assert supply is not None
    updated = dividir_circuitos_residenciais(
        replace(
            division.projeto,
            sistema_alimentacao=replace(supply, tensao_fase_fase_v=TensaoV(D("230"))),
        )
    )
    assert not _fresh(result, updated, plan, (declaration,))
    new_result = _run(updated, plan, (declaration,))
    current = next(
        item.corrente
        for item in new_result.circuitos
        if item.identificacao_circuito == "CIR-ILU-01"
    )
    assert current is not None and current.tensao.valor == D("230")
    assert result.identidade != new_result.identidade
    changed = replace(
        division.projeto,
        ambientes=[
            replace(division.projeto.ambientes[0], area_m2=AreaM2(D("20"))),
            division.projeto.ambientes[1],
        ],
    )
    new_division = dividir_circuitos_residenciais(changed)
    assert not _fresh(result, new_division, plan, (declaration,))


@pytest.mark.parametrize(
    "change",
    [
        "length",
        "R",
        "X",
        "cos",
        "limit",
        "limit_source",
        "limit_scope",
        "source",
        "revision",
        "temperature",
        "frequency",
        "arrangement",
        "material",
        "section",
        "cable",
        "justification",
        "composition",
        "orphan",
        "zero_x_reason",
    ],
)
def test_each_effective_input_and_its_metadata_invalidates_the_identity(
    change: str,
) -> None:
    division = _division()
    plan = _plan(division)
    declaration = replace(
        _declaration(division),
        limite=DeclaredVoltageDropLimit(D("4"), "Criterio ficticio", "Somente trecho"),
    )
    result = _run(division, plan, (declaration,))
    p = declaration.parametros
    assert declaration.limite is not None
    replacements = {
        "length": replace(declaration, comprimento=ComprimentoM(D("51"))),
        "R": replace(declaration, parametros=replace(p, resistencia_ohm_km=D("3"))),
        "X": replace(declaration, parametros=replace(p, reatancia_ohm_km=D("2"))),
        "cos": replace(declaration, cos_phi=D("0.8")),
        "limit": replace(
            declaration, limite=replace(declaration.limite, percentual=D("3"))
        ),
        "limit_source": replace(
            declaration, limite=replace(declaration.limite, referencia="Outra fonte")
        ),
        "limit_scope": replace(
            declaration,
            limite=replace(
                declaration.limite, justificativa_trecho="Outro escopo declarado"
            ),
        ),
        "source": replace(declaration, parametros=replace(p, fonte="Outra fonte")),
        "revision": replace(declaration, parametros=replace(p, revisao_fonte="2")),
        "temperature": replace(
            declaration, parametros=replace(p, temperatura_condutor_c=D("75"))
        ),
        "frequency": replace(declaration, parametros=replace(p, frequencia_hz=D("50"))),
        "arrangement": replace(
            declaration, parametros=replace(p, disposicao="Outra disposicao")
        ),
        "material": replace(
            declaration, parametros=replace(p, material=MaterialCondutor.ALUMINIO)
        ),
        "section": replace(
            declaration, parametros=replace(p, secao=BitolaCondutorMM2(D("16")))
        ),
        "cable": replace(
            declaration, parametros=replace(p, identificacao_cabo="Outro cabo")
        ),
        "justification": replace(
            declaration, justificativa_modelo="Outra hipotese de uso declarada"
        ),
        "composition": replace(declaration, assinatura_composicao="0" * 64),
        "orphan": replace(declaration, identificacao_circuito="CIR-REMOVIDO"),
        "zero_x_reason": replace(
            declaration,
            parametros=replace(
                p, justificativa_reatancia_zero="Justificativa adicional"
            ),
        ),
    }
    changed = (replacements[change],)
    assert not _fresh(result, division, plan, changed)
    assert result.identidade != _run(division, plan, changed).identidade


def test_canonical_order_freshness_and_current_are_independent_of_decimal_context() -> (
    None
):
    division = _division()
    plan = _plan(division)
    declarations = tuple(
        _declaration(division, c.identificacao) for c in division.circuitos
    )
    expected = _run(division, plan, declarations)
    fingerprint = _fingerprint(division)
    with localcontext() as ctx:
        ctx.prec = 4
        ctx.rounding = ROUND_DOWN
        ctx.traps[Inexact] = True
        flags = dict(ctx.flags)
        actual = _run(division, plan, tuple(reversed(declarations)), fingerprint)
        assert dict(ctx.flags) == flags
        assert _fresh(expected, division, plan, declarations, fingerprint)
        assert ctx.prec == 4 and ctx.rounding == ROUND_DOWN
    assert expected.identidade == actual.identidade
    assert [
        item.resultado.queda_percentual if item.resultado else None
        for item in expected.circuitos
    ] == [
        item.resultado.queda_percentual if item.resultado else None
        for item in actual.circuitos
    ]


def test_freshness_never_recalculates_current_or_voltage_drop() -> None:
    division = _division()
    plan = _plan(division)
    declarations = (_declaration(division),)
    result = _run(division, plan, declarations)
    with (
        patch(
            MODULE + "calcular_corrente_circuito_por_ligacao",
            side_effect=AssertionError("must not recalculate"),
        ),
        patch(
            MODULE + "calcular_queda_tensao",
            side_effect=AssertionError("must not recalculate"),
        ),
    ):
        assert _fresh(result, division, plan, declarations)
    assert not _fresh(result, division, None, declarations)
    assert not _fresh(result, division, plan, ())


@pytest.mark.parametrize(
    "field, value",
    [
        ("cos_phi", D("NaN")),
        ("cos_phi", True),
        ("cos_phi", D("0")),
        ("cos_phi", D("2")),
        ("comprimento", None),
        ("parametros", None),
        ("assinatura_composicao", ""),
        ("hipotese", None),
        ("limite", D("4")),
        ("justificativa_modelo", ""),
    ],
)
def test_malformed_declarations_are_rejected(field: str, value: Any) -> None:
    with pytest.raises(EngineeringCalculationError):
        replace(_declaration(_division()), **{field: value})


def test_ambiguous_or_malformed_batches_and_tampered_totals_are_rejected() -> None:
    division = _division()
    plan = _plan(division)
    declaration = _declaration(division)
    with pytest.raises(EngineeringCalculationError, match="duplicadas"):
        _run(division, plan, (declaration, declaration))
    first = division.circuitos[0]
    tampered = replace(
        division,
        circuitos=(
            replace(first, potencia_total=PotenciaVA(D("9999"))),
            *division.circuitos[1:],
        ),
    )
    with pytest.raises(EngineeringCalculationError, match="divisao"):
        _run(tampered, plan, (declaration,))
    result = _run(division, plan, (declaration,))
    with pytest.raises(FrozenInstanceError):
        setattr(result, "identidade", "0" * 64)  # noqa: B010
    assert not _fresh(result, tampered, plan, (declaration,))


def test_changing_only_the_phase_assignment_invalidates_the_saved_result() -> None:
    division = _division()
    declaration = _declaration(division)
    first = _plan(division, {"CIR-ILU-01": LigacaoCircuito((F.FASE_1,), True)})
    second = _plan(division, {"CIR-ILU-01": LigacaoCircuito((F.FASE_2,), True)})
    before = _run(division, first, (declaration,))
    after = _run(division, second, (declaration,))
    assert not _fresh(before, division, second, (declaration,))
    assert before.identidade != after.identidade
    a = next(i.resultado for i in before.circuitos if i.resultado is not None)
    b = next(i.resultado for i in after.circuitos if i.resultado is not None)
    assert a.queda_v == b.queda_v


def test_large_estimate_keeps_its_raw_result_without_approving_the_segment() -> None:
    division = _division()
    declaration = replace(
        _declaration(division), comprimento=ComprimentoM(D("1000000"))
    )
    result = _run(division, _plan(division), (declaration,))
    lighting = next(
        i for i in result.circuitos if i.identificacao_circuito == "CIR-ILU-01"
    )
    assert lighting.estado is CircuitVoltageDropState.FORA_APLICABILIDADE
    assert lighting.resultado is not None and lighting.resultado.queda_percentual > 100


@pytest.mark.parametrize(
    "name", ["MODEL_VERSION", "PLAN_IDENTITY_VERSION", "FORMULA_SOURCE"]
)
def test_changing_effective_model_identity_invalidates_previous_results(
    name: str,
) -> None:
    division = _division()
    plan = _plan(division)
    declarations = (_declaration(division),)
    result = _run(division, plan, declarations)
    with patch(MODULE + name, "future-test-version"):
        assert not _fresh(result, division, plan, declarations)


def test_display_only_metadata_does_not_change_engine_identity() -> None:
    division = _division()
    plan = _plan(division)
    declarations = (_declaration(division),)
    result = _run(division, plan, declarations)
    renamed = dividir_circuitos_residenciais(
        replace(division.projeto, nome="Outro nome ficticio")
    )
    assert _fresh(result, renamed, plan, declarations)


def test_pending_result_can_be_current_without_claiming_input_readiness() -> None:
    division = _division()
    result = _run(division, None, ())
    assert _fresh(result, division, None, ())
    assert all(
        i.estado is CircuitVoltageDropState.PENDENTE and i.resultado is None
        for i in result.circuitos
    )


def test_unexpected_internal_failure_is_not_silently_converted_into_pending_data() -> (
    None
):
    division = _division()
    plan = _plan(division)
    declarations = (_declaration(division),)
    with (
        patch(
            MODULE + "calcular_corrente_circuito_por_ligacao",
            side_effect=RuntimeError("fictitious internal failure"),
        ),
        pytest.raises(RuntimeError, match="internal"),
    ):
        _run(division, plan, declarations)


@pytest.mark.parametrize("declarations", [[], (None,), ("bad",)])
def test_invalid_collection_types_are_not_accepted(declarations: Any) -> None:
    division = _division()
    with pytest.raises(EngineeringCalculationError, match="tupla"):
        _run(division, None, declarations)
