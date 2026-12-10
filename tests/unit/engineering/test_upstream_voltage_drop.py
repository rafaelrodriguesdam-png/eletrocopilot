"""Declared upstream entries, explicit review and deterministic context binding."""

from collections.abc import Callable
from dataclasses import FrozenInstanceError, replace
from datetime import date, datetime
from decimal import Decimal
from unittest.mock import patch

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
)
from eletrocopilot.domain.value_objects import AreaM2, PerimetroM, TensaoV
from eletrocopilot.engineering.circuits import (
    AssociacaoLigacaoCircuito,
    CircuitDivisionResult,
    PlanoLigacoesCircuitos,
    criar_plano_ligacoes_circuitos,
    dividir_circuitos_residenciais,
    plano_ligacoes_esta_atualizado,
)
from eletrocopilot.engineering.voltage_drop.upstream import (
    UpstreamVoltageDropDeclaration,
    UpstreamVoltageDropSource,
    UpstreamVoltageDropState,
    construir_contexto_queda_montante,
    consultar_queda_montante,
    consultar_quedas_montante,
    validar_salvamento_queda_montante,
)

D = Decimal
F = FaseAlimentacao
ID = "CIR-ILU-01"


def _division() -> CircuitDivisionResult:
    return dividir_circuitos_residenciais(
        Projeto(
            nome="Projeto ficticio",
            tensao_padrao_v=TensaoV(D("127")),
            sistema_alimentacao=SistemaAlimentacao(
                fases_disponiveis=(F.FASE_1, F.FASE_2, F.FASE_3),
                neutro_disponivel=True,
                tensao_fase_neutro_v=TensaoV(D("127")),
                tensao_fase_fase_v=TensaoV(D("220")),
                origem_dados=OrigemDadosAlimentacao.EXEMPLO_ACADEMICO,
            ),
            ambientes=[
                Ambiente(
                    nome="Sala ficticia",
                    tipo=TipoAmbiente.SALA,
                    area_m2=AreaM2(D("12")),
                    perimetro_m=PerimetroM(D("14")),
                )
            ],
        )
    )


def _plan(
    division: CircuitDivisionResult,
    connection: LigacaoCircuito | None = None,
    identifier: str = ID,
) -> PlanoLigacoesCircuitos:
    supply = division.projeto.sistema_alimentacao
    assert supply is not None
    return criar_plano_ligacoes_circuitos(
        divisao=division,
        sistema=supply,
        associacoes=(
            AssociacaoLigacaoCircuito(
                identifier, connection or LigacaoCircuito((F.FASE_1, F.FASE_2), False)
            ),
        ),
    )


def _entry(
    division: CircuitDivisionResult,
    plan: PlanoLigacoesCircuitos,
    value: Decimal = D("0"),
) -> UpstreamVoltageDropDeclaration:
    return UpstreamVoltageDropDeclaration(
        contexto=construir_contexto_queda_montante(
            division, plano=plan, identificacao_circuito=ID
        ),
        queda_v=value,
        origem_percurso="Origem fictícia",
        destino_percurso="Quadro fictício",
        tipo_informacao=UpstreamVoltageDropSource.ESTIMATIVA_INFORMADA,
        fonte="Documento fictício",
        revisao_fonte="1",
        data_referencia=date(2026, 11, 29),
        justificativa_uso="Exclusivamente para teste.",
    )


def test_zero_is_distinct_from_absence_and_no_drop_calculation_is_called() -> None:
    division = _division()
    plan = _plan(division)
    with patch(
        "eletrocopilot.engineering.voltage_drop.connections.calcular_queda_tensao",
        side_effect=AssertionError("no calculation"),
    ):
        entry = _entry(division, plan)
        assert entry.contexto.tensao_referencia_v == D("220")
        assert entry.queda_v == D("0")
        assert consultar_queda_montante(ID, (), division, plano=plan) is (
            UpstreamVoltageDropState.NAO_INFORMADO
        )
        assert consultar_queda_montante(ID, (entry,), division, plano=plan) is (
            UpstreamVoltageDropState.ATUAL
        )
        assert (
            validar_salvamento_queda_montante(
                entry,
                division,
                plano=plan,
                contexto_revisado=True,
                assinatura_revisada=entry.contexto.assinatura_contexto,
            )
            == entry
        )


@pytest.mark.parametrize("value", ["-1", "NaN", "Infinity", "1E+100", "1E-100"])
def test_invalid_drop_is_rejected(value: str) -> None:
    division = _division()
    with pytest.raises(ValueError):
        _entry(division, _plan(division), D(value))


@pytest.mark.parametrize("value", ["220", "220.01", "1000"])
def test_raw_value_at_or_above_reference_is_retained_for_review(value: str) -> None:
    division = _division()
    plan = _plan(division)
    entry = _entry(division, plan, D(value))
    assert entry.queda_v == D(value)
    assert consultar_queda_montante(ID, (entry,), division, plano=plan) is (
        UpstreamVoltageDropState.REVISAR
    )


@pytest.mark.parametrize(
    "replace_field",
    [
        pytest.param(
            lambda entry, value: replace(entry, origem_percurso=value),
            id="origem_percurso",
        ),
        pytest.param(
            lambda entry, value: replace(entry, destino_percurso=value),
            id="destino_percurso",
        ),
        pytest.param(lambda entry, value: replace(entry, fonte=value), id="fonte"),
        pytest.param(
            lambda entry, value: replace(entry, revisao_fonte=value),
            id="revisao_fonte",
        ),
        pytest.param(
            lambda entry, value: replace(entry, justificativa_uso=value),
            id="justificativa_uso",
        ),
    ],
)
def test_required_provenance_fields(
    replace_field: Callable[
        [UpstreamVoltageDropDeclaration, str], UpstreamVoltageDropDeclaration
    ],
) -> None:
    division = _division()
    entry = _entry(division, _plan(division))
    with pytest.raises(ValueError):
        replace_field(entry, " ")
    with pytest.raises(ValueError):
        replace_field(entry, "x" * 121)


def test_confirmation_requires_current_context() -> None:
    division = _division()
    plan = _plan(division)
    entry = _entry(division, plan)
    with pytest.raises(ValueError, match="Confirmação"):
        validar_salvamento_queda_montante(
            entry,
            division,
            plano=plan,
            contexto_revisado=False,
            assinatura_revisada=entry.contexto.assinatura_contexto,
        )
    with pytest.raises(ValueError, match="Contexto alterado"):
        validar_salvamento_queda_montante(
            entry,
            division,
            plano=plan,
            contexto_revisado=True,
            assinatura_revisada="0" * 64,
        )


def test_phase_and_neutral_changes_invalidate_even_when_voltage_is_equal() -> None:
    division = _division()
    plan = _plan(division)
    entry = _entry(division, plan)
    changed = _plan(division, LigacaoCircuito((F.FASE_1, F.FASE_3), False))
    assert consultar_queda_montante(ID, (entry,), division, plano=changed) is (
        UpstreamVoltageDropState.REVISAR
    )
    single = _plan(division, LigacaoCircuito((F.FASE_1,), True))
    assert construir_contexto_queda_montante(
        division, plano=single, identificacao_circuito=ID
    ).tensao_referencia_v == D("127")
    assert consultar_queda_montante(ID, (entry,), division, plano=single) is (
        UpstreamVoltageDropState.REVISAR
    )


def test_supply_voltage_change_requires_review_despite_valid_old_plan() -> None:
    division = _division()
    plan = _plan(division)
    entry = _entry(division, plan)
    supply = division.projeto.sistema_alimentacao
    assert supply is not None
    updated = dividir_circuitos_residenciais(
        replace(
            division.projeto,
            sistema_alimentacao=replace(supply, tensao_fase_fase_v=TensaoV(D("230"))),
        )
    )
    assert consultar_queda_montante(ID, (entry,), updated, plano=plan) is (
        UpstreamVoltageDropState.REVISAR
    )
    with pytest.raises(ValueError, match="Contexto alterado"):
        validar_salvamento_queda_montante(
            entry,
            updated,
            plano=plan,
            contexto_revisado=True,
            assinatura_revisada=entry.contexto.assinatura_contexto,
        )


def test_changed_composition_and_orphan_preservation() -> None:
    division = _division()
    entry = _entry(division, _plan(division))
    updated = dividir_circuitos_residenciais(
        replace(
            division.projeto,
            ambientes=[
                *division.projeto.ambientes,
                Ambiente(
                    nome="Quarto fictício",
                    tipo=TipoAmbiente.DORMITORIO,
                    area_m2=AreaM2(D("10")),
                    perimetro_m=PerimetroM(D("12")),
                ),
            ],
        )
    )
    assert consultar_queda_montante(ID, (entry,), updated, plano=_plan(updated)) is (
        UpstreamVoltageDropState.REVISAR
    )
    orphan = replace(
        entry, contexto=replace(entry.contexto, identificacao_circuito="CIR-REMOVIDO")
    )
    assert (
        consultar_queda_montante(
            "CIR-REMOVIDO", (orphan,), updated, plano=_plan(updated)
        )
        is UpstreamVoltageDropState.CIRCUITO_AUSENTE
    )
    assert orphan.queda_v == D("0")
    assert consultar_queda_montante(ID, (orphan,), updated, plano=_plan(updated)) is (
        UpstreamVoltageDropState.NAO_INFORMADO
    )


def test_missing_plan_and_unsupported_connection_are_rejected() -> None:
    division = _division()
    with pytest.raises(ValueError):
        construir_contexto_queda_montante(
            division, plano=None, identificacao_circuito=ID
        )
    unsupported = _plan(
        division, LigacaoCircuito((F.FASE_1, F.FASE_2, F.FASE_3), False)
    )
    with pytest.raises(ValueError):
        construir_contexto_queda_montante(
            division, plano=unsupported, identificacao_circuito=ID
        )


def test_duplicate_entries_and_immutability() -> None:
    division = _division()
    plan = _plan(division)
    entry = _entry(division, plan)
    with pytest.raises(ValueError, match="duplicadas"):
        consultar_queda_montante(ID, (entry, entry), division, plano=plan)
    with pytest.raises(FrozenInstanceError):
        entry.queda_v = D("1")  # type: ignore[misc]
    with pytest.raises(ValueError, match="calendário"):
        replace(entry, data_referencia=datetime(2026, 11, 29))


def test_stale_manual_plan_and_unassigned_circuit_require_review() -> None:
    division = _division()
    plan = _plan(division)
    entry = _entry(division, plan)
    supply = division.projeto.sistema_alimentacao
    assert supply is not None
    updated = dividir_circuitos_residenciais(
        replace(
            division.projeto,
            sistema_alimentacao=replace(supply, fases_disponiveis=(F.FASE_1, F.FASE_2)),
        )
    )
    assert consultar_queda_montante(ID, (entry,), updated, plano=plan) is (
        UpstreamVoltageDropState.REVISAR
    )
    other_plan = _plan(division, identifier="CIR-TUG-GER-01")
    assert consultar_queda_montante(ID, (entry,), division, plano=other_plan) is (
        UpstreamVoltageDropState.REVISAR
    )


def test_context_must_match_reference_fields_not_only_digest() -> None:
    division = _division()
    plan = _plan(division)
    entry = _entry(division, plan, D("0.1234567890123456789012345678"))
    assert entry.queda_v == D("0.1234567890123456789012345678")
    tampered = replace(
        entry, contexto=replace(entry.contexto, tensao_referencia_v=D("127"))
    )
    assert consultar_queda_montante(ID, (tampered,), division, plano=plan) is (
        UpstreamVoltageDropState.REVISAR
    )
    with pytest.raises(ValueError, match="Contexto alterado"):
        validar_salvamento_queda_montante(
            tampered,
            division,
            plano=plan,
            contexto_revisado=True,
            assinatura_revisada=entry.contexto.assinatura_contexto,
        )


def test_batch_checks_division_and_plan_once_and_retains_orphans() -> None:
    division = _division()
    supply = division.projeto.sistema_alimentacao
    assert supply is not None
    plan = criar_plano_ligacoes_circuitos(
        divisao=division,
        sistema=supply,
        associacoes=tuple(
            AssociacaoLigacaoCircuito(
                c.identificacao, LigacaoCircuito((F.FASE_1,), True)
            )
            for c in division.circuitos
        ),
    )
    template = _entry(division, plan)
    entries = tuple(
        replace(
            template,
            contexto=construir_contexto_queda_montante(
                division, plano=plan, identificacao_circuito=c.identificacao
            ),
        )
        for c in division.circuitos
    )
    orphan = replace(
        template, contexto=replace(template.contexto, identificacao_circuito="ORFAO")
    )
    module = "eletrocopilot.engineering.voltage_drop.upstream."
    with (
        patch(
            module + "dividir_circuitos_residenciais",
            wraps=dividir_circuitos_residenciais,
        ) as rebuild,
        patch(
            module + "plano_ligacoes_esta_atualizado",
            wraps=plano_ligacoes_esta_atualizado,
        ) as check,
        patch(
            "eletrocopilot.engineering.voltage_drop.connections.calcular_queda_tensao",
            side_effect=AssertionError("no calculation"),
        ),
    ):
        states = consultar_quedas_montante((*entries, orphan), division, plano=plan)
    assert rebuild.call_count == 1
    assert check.call_count == 1
    assert states["ORFAO"] is UpstreamVoltageDropState.CIRCUITO_AUSENTE
    assert all(
        states[c.identificacao] is UpstreamVoltageDropState.ATUAL
        for c in division.circuitos
    )


def test_batch_missing_and_incoherent_entries_remain_distinct() -> None:
    division = _division()
    plan = _plan(division)
    entry = _entry(division, plan, D("220"))
    states = consultar_quedas_montante((entry,), division, plano=plan)
    assert states[ID] is UpstreamVoltageDropState.REVISAR
    assert all(
        state is UpstreamVoltageDropState.NAO_INFORMADO
        for key, state in states.items()
        if key != ID
    )
    with pytest.raises(ValueError, match="duplicadas"):
        consultar_quedas_montante((entry, entry), division, plano=plan)


def test_batch_rejects_stale_division_without_moving_saved_context() -> None:
    division = _division()
    plan = _plan(division)
    entry = _entry(division, plan)
    division.projeto.ambientes.append(
        Ambiente(
            nome="Quarto fictício",
            tipo=TipoAmbiente.DORMITORIO,
            area_m2=AreaM2(D("10")),
            perimetro_m=PerimetroM(D("12")),
        )
    )
    assert consultar_quedas_montante((entry,), division, plano=plan)[ID] is (
        UpstreamVoltageDropState.REVISAR
    )


def test_batch_handles_503_saved_entries_without_rebuilding_per_entry() -> None:
    division = _division()
    plan = _plan(division)
    entry = _entry(division, plan)
    orphans = tuple(
        replace(
            entry,
            contexto=replace(entry.contexto, identificacao_circuito=f"ORFAO-{i}"),
        )
        for i in range(502)
    )
    with patch(
        "eletrocopilot.engineering.voltage_drop.upstream.dividir_circuitos_residenciais",
        wraps=dividir_circuitos_residenciais,
    ) as rebuild:
        states = consultar_quedas_montante((entry, *orphans), division, plano=plan)
    assert rebuild.call_count == 1
    assert states[ID] is UpstreamVoltageDropState.ATUAL
    assert all(
        states[item.contexto.identificacao_circuito]
        is UpstreamVoltageDropState.CIRCUITO_AUSENTE
        for item in orphans
    )
