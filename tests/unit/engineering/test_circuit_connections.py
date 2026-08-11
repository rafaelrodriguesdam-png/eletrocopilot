"""Tests for deterministic circuit connection plans."""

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
    criar_assinatura_divisao_circuitos,
    criar_assinatura_sistema_alimentacao,
    criar_plano_ligacoes_circuitos,
    dividir_circuitos_residenciais,
    plano_ligacoes_esta_atualizado,
)
from eletrocopilot.engineering.exceptions import (
    EngineeringCalculationError,
)


def _load(
    name: str,
    *,
    voltage: str = "220",
) -> Carga:
    return Carga(
        nome=name,
        tipo=TipoCarga.TUE,
        potencia_va=PotenciaVA(Decimal("2200")),
        quantidade=1,
        tensao_v=TensaoV(Decimal(voltage)),
    )


def _project(
    loads: list[Carga],
) -> Projeto:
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


def _supply(
    *,
    phase_phase_voltage: str = "220",
) -> SistemaAlimentacao:
    return SistemaAlimentacao(
        fases_disponiveis=(
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_2,
        ),
        neutro_disponivel=True,
        tensao_fase_neutro_v=TensaoV(Decimal("127")),
        tensao_fase_fase_v=TensaoV(Decimal(phase_phase_voltage)),
        origem_dados=OrigemDadosAlimentacao.DECLARADA_USUARIO,
    )


def _single_phase_connection() -> LigacaoCircuito:
    return LigacaoCircuito(
        fases_utilizadas=(FaseAlimentacao.FASE_1,),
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


def test_division_signature_is_deterministic() -> None:
    project = _project([_load("Forno")])

    first = dividir_circuitos_residenciais(project)
    second = dividir_circuitos_residenciais(project)

    assert criar_assinatura_divisao_circuitos(
        first
    ) == criar_assinatura_divisao_circuitos(second)


def test_division_signature_ignores_incidental_circuit_order() -> None:
    from dataclasses import replace

    division = dividir_circuitos_residenciais(_project([_load("Forno")]))

    reordered = replace(
        division,
        circuitos=tuple(reversed(division.circuitos)),
    )

    assert criar_assinatura_divisao_circuitos(
        division
    ) == criar_assinatura_divisao_circuitos(reordered)


def test_division_signature_ignores_ledger_metadata() -> None:
    project = _project([_load("Forno")])

    first = dividir_circuitos_residenciais(project)
    second = dividir_circuitos_residenciais(project)

    assert first.ledger is not second.ledger
    assert criar_assinatura_divisao_circuitos(
        first
    ) == criar_assinatura_divisao_circuitos(second)


def test_division_signature_changes_when_specific_load_order_changes() -> None:
    first = dividir_circuitos_residenciais(
        _project(
            [
                _load("Forno"),
                _load("Chuveiro"),
            ]
        )
    )
    second = dividir_circuitos_residenciais(
        _project(
            [
                _load("Chuveiro"),
                _load("Forno"),
            ]
        )
    )

    assert criar_assinatura_divisao_circuitos(
        first
    ) != criar_assinatura_divisao_circuitos(second)


def test_division_signature_ignores_declared_voltage_change() -> None:
    first = dividir_circuitos_residenciais(_project([_load("Forno", voltage="127")]))
    second = dividir_circuitos_residenciais(_project([_load("Forno", voltage="220")]))

    assert criar_assinatura_divisao_circuitos(
        first
    ) == criar_assinatura_divisao_circuitos(second)


def test_supply_signature_tracks_connection_topology_only() -> None:
    first = criar_assinatura_sistema_alimentacao(_supply(phase_phase_voltage="220"))
    same = criar_assinatura_sistema_alimentacao(_supply(phase_phase_voltage="220"))
    voltage_changed = criar_assinatura_sistema_alimentacao(
        _supply(phase_phase_voltage="230")
    )

    topology_changed = criar_assinatura_sistema_alimentacao(
        SistemaAlimentacao(
            fases_disponiveis=(
                FaseAlimentacao.FASE_1,
                FaseAlimentacao.FASE_2,
                FaseAlimentacao.FASE_3,
            ),
            neutro_disponivel=True,
            tensao_fase_neutro_v=TensaoV(Decimal("127")),
            tensao_fase_fase_v=TensaoV(Decimal("220")),
            origem_dados=(OrigemDadosAlimentacao.DECLARADA_USUARIO),
        )
    )

    assert first == same
    assert first == voltage_changed
    assert first != topology_changed


def test_plan_accepts_partial_explicit_associations() -> None:
    division = dividir_circuitos_residenciais(_project([_load("Forno")]))

    plan = criar_plano_ligacoes_circuitos(
        divisao=division,
        sistema=_supply(),
        associacoes=(
            AssociacaoLigacaoCircuito(
                identificacao_circuito="CIR-ILU-01",
                ligacao=_single_phase_connection(),
            ),
        ),
    )

    assert isinstance(plan, PlanoLigacoesCircuitos)
    assert len(plan.associacoes) == 1
    assert plan.associacoes[0].identificacao_circuito == ("CIR-ILU-01")


def test_plan_normalizes_association_order() -> None:
    division = dividir_circuitos_residenciais(_project([_load("Forno")]))

    plan = criar_plano_ligacoes_circuitos(
        divisao=division,
        sistema=_supply(),
        associacoes=(
            AssociacaoLigacaoCircuito(
                identificacao_circuito="CIR-ESP-01",
                ligacao=_phase_phase_connection(),
            ),
            AssociacaoLigacaoCircuito(
                identificacao_circuito="CIR-ILU-01",
                ligacao=_single_phase_connection(),
            ),
        ),
    )

    assert [item.identificacao_circuito for item in plan.associacoes] == [
        "CIR-ESP-01",
        "CIR-ILU-01",
    ]


def test_plan_rejects_duplicate_circuit_association() -> None:
    division = dividir_circuitos_residenciais(_project([_load("Forno")]))

    with pytest.raises(
        EngineeringCalculationError,
        match="duas ligacoes",
    ):
        criar_plano_ligacoes_circuitos(
            divisao=division,
            sistema=_supply(),
            associacoes=(
                AssociacaoLigacaoCircuito(
                    identificacao_circuito="CIR-ILU-01",
                    ligacao=_single_phase_connection(),
                ),
                AssociacaoLigacaoCircuito(
                    identificacao_circuito="CIR-ILU-01",
                    ligacao=_single_phase_connection(),
                ),
            ),
        )


def test_plan_rejects_unknown_circuit() -> None:
    division = dividir_circuitos_residenciais(_project([_load("Forno")]))

    with pytest.raises(
        EngineeringCalculationError,
        match="inexistente",
    ):
        criar_plano_ligacoes_circuitos(
            divisao=division,
            sistema=_supply(),
            associacoes=(
                AssociacaoLigacaoCircuito(
                    identificacao_circuito="CIR-INEXISTENTE",
                    ligacao=_single_phase_connection(),
                ),
            ),
        )


def test_plan_rejects_connection_incompatible_with_supply() -> None:
    division = dividir_circuitos_residenciais(_project([_load("Forno")]))
    invalid_connection = LigacaoCircuito(
        fases_utilizadas=(FaseAlimentacao.FASE_3,),
        neutro_utilizado=True,
    )

    with pytest.raises(
        EngineeringCalculationError,
        match="incompativel",
    ):
        criar_plano_ligacoes_circuitos(
            divisao=division,
            sistema=_supply(),
            associacoes=(
                AssociacaoLigacaoCircuito(
                    identificacao_circuito="CIR-ILU-01",
                    ligacao=invalid_connection,
                ),
            ),
        )


def test_plan_becomes_stale_when_division_changes() -> None:
    original_division = dividir_circuitos_residenciais(
        _project(
            [
                _load("Forno"),
                _load("Chuveiro"),
            ]
        )
    )
    changed_division = dividir_circuitos_residenciais(
        _project(
            [
                _load("Chuveiro"),
                _load("Forno"),
            ]
        )
    )

    plan = criar_plano_ligacoes_circuitos(
        divisao=original_division,
        sistema=_supply(),
        associacoes=(
            AssociacaoLigacaoCircuito(
                identificacao_circuito="CIR-ESP-01",
                ligacao=_phase_phase_connection(),
            ),
        ),
    )

    assert plano_ligacoes_esta_atualizado(
        plan,
        divisao=original_division,
        sistema=_supply(),
    )
    assert not plano_ligacoes_esta_atualizado(
        plan,
        divisao=changed_division,
        sistema=_supply(),
    )


def test_plan_becomes_stale_when_supply_topology_changes() -> None:
    division = dividir_circuitos_residenciais(_project([_load("Forno")]))

    original_supply = _supply(phase_phase_voltage="220")

    plan = criar_plano_ligacoes_circuitos(
        divisao=division,
        sistema=original_supply,
        associacoes=(
            AssociacaoLigacaoCircuito(
                identificacao_circuito="CIR-ESP-01",
                ligacao=_phase_phase_connection(),
            ),
        ),
    )

    voltage_changed = _supply(phase_phase_voltage="230")

    topology_changed = SistemaAlimentacao(
        fases_disponiveis=(
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_2,
            FaseAlimentacao.FASE_3,
        ),
        neutro_disponivel=True,
        tensao_fase_neutro_v=TensaoV(Decimal("127")),
        tensao_fase_fase_v=TensaoV(Decimal("220")),
        origem_dados=(OrigemDadosAlimentacao.DECLARADA_USUARIO),
    )

    assert plano_ligacoes_esta_atualizado(
        plan,
        divisao=division,
        sistema=voltage_changed,
    )

    assert not plano_ligacoes_esta_atualizado(
        plan,
        divisao=division,
        sistema=topology_changed,
    )


def test_plan_is_immutable() -> None:
    division = dividir_circuitos_residenciais(_project([_load("Forno")]))

    plan = criar_plano_ligacoes_circuitos(
        divisao=division,
        sistema=_supply(),
        associacoes=(
            AssociacaoLigacaoCircuito(
                identificacao_circuito="CIR-ILU-01",
                ligacao=_single_phase_connection(),
            ),
        ),
    )

    with pytest.raises(FrozenInstanceError):
        plan.assinatura_divisao = "0" * 64  # type: ignore[misc]


def test_freshness_rejects_forged_plan_with_unknown_circuit() -> None:
    division = dividir_circuitos_residenciais(_project([_load("Forno")]))
    supply = _supply()

    valid_plan = criar_plano_ligacoes_circuitos(
        divisao=division,
        sistema=supply,
        associacoes=(
            AssociacaoLigacaoCircuito(
                identificacao_circuito="CIR-ILU-01",
                ligacao=_single_phase_connection(),
            ),
        ),
    )

    forged_plan = PlanoLigacoesCircuitos(
        assinatura_divisao=valid_plan.assinatura_divisao,
        assinatura_alimentacao=valid_plan.assinatura_alimentacao,
        associacoes=(
            AssociacaoLigacaoCircuito(
                identificacao_circuito="CIR-INEXISTENTE",
                ligacao=_single_phase_connection(),
            ),
        ),
    )

    assert not plano_ligacoes_esta_atualizado(
        forged_plan,
        divisao=division,
        sistema=supply,
    )


def test_freshness_rejects_forged_plan_incompatible_with_supply() -> None:
    division = dividir_circuitos_residenciais(_project([_load("Forno")]))
    supply = _supply()

    valid_plan = criar_plano_ligacoes_circuitos(
        divisao=division,
        sistema=supply,
        associacoes=(
            AssociacaoLigacaoCircuito(
                identificacao_circuito="CIR-ILU-01",
                ligacao=_single_phase_connection(),
            ),
        ),
    )

    forged_plan = PlanoLigacoesCircuitos(
        assinatura_divisao=valid_plan.assinatura_divisao,
        assinatura_alimentacao=valid_plan.assinatura_alimentacao,
        associacoes=(
            AssociacaoLigacaoCircuito(
                identificacao_circuito="CIR-ILU-01",
                ligacao=LigacaoCircuito(
                    fases_utilizadas=(FaseAlimentacao.FASE_3,),
                    neutro_utilizado=True,
                ),
            ),
        ),
    )

    assert not plano_ligacoes_esta_atualizado(
        forged_plan,
        divisao=division,
        sistema=supply,
    )
