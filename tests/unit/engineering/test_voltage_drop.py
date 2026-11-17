"""Independent numeric cases and boundary protection for the isolated kernel."""

from __future__ import annotations

from dataclasses import FrozenInstanceError, replace
from decimal import ROUND_DOWN, Decimal, Inexact, localcontext
from typing import Any

import pytest

from eletrocopilot.domain.entities import LigacaoCircuito
from eletrocopilot.domain.enums import FaseAlimentacao, MaterialCondutor
from eletrocopilot.domain.value_objects import (
    BitolaCondutorMM2,
    ComprimentoM,
    CorrenteA,
    TensaoV,
)
from eletrocopilot.engineering.exceptions import EngineeringCalculationError
from eletrocopilot.engineering.voltage_drop import (
    MODEL_VERSION,
    DeclaredVoltageDropLimit,
    VoltageDropCableParameters,
    VoltageDropHypothesis,
    VoltageDropInput,
    VoltageDropStatus,
    calcular_queda_tensao,
)

D = Decimal


def _input() -> VoltageDropInput:
    return VoltageDropInput(
        identificacao_circuito="CIR-FICTICIO-01",
        ligacao=LigacaoCircuito((FaseAlimentacao.FASE_1,), True),
        comprimento=ComprimentoM(D("50")),
        corrente=CorrenteA(D("10")),
        tensao=TensaoV(D("100")),
        parametros=VoltageDropCableParameters(
            resistencia_ohm_km=D("2"),
            reatancia_ohm_km=D("1"),
            material=MaterialCondutor.COBRE,
            secao=BitolaCondutorMM2(D("10")),
            identificacao_cabo="Cabo ficticio, sem uso executivo",
            temperatura_condutor_c=D("70"),
            frequencia_hz=D("60"),
            disposicao="Dois condutores iguais no mesmo percurso ficticio",
            fonte="Exemplo academico sintetico",
            revisao_fonte="1",
        ),
        cos_phi=D("1"),
        hipotese=VoltageDropHypothesis.TWO_EQUAL_CONDUCTORS_SINUSOIDAL_END_LOAD,
        justificativa_modelo="Carga senoidal concentrada e retorno igual declarados.",
    )


def _limit(value: str) -> DeclaredVoltageDropLimit:
    return DeclaredVoltageDropLimit(D(value), "Criterio ficticio", "Somente o trecho.")


def test_resistive_case_counts_one_way_length_and_return_exactly_once() -> None:
    # Loop resistance is 0.2 ohm, so the drop at 10 A is exactly 2 V.
    result = calcular_queda_tensao(_input())
    assert result.queda_v == D("2")
    assert result.queda_percentual == D("2")
    assert result.estado is VoltageDropStatus.SEM_COMPARACAO
    assert result.modelo == MODEL_VERSION
    assert result.entrada == _input()
    assert calcular_queda_tensao(
        replace(_input(), comprimento=ComprimentoM(D("100")))
    ).queda_v == D("4")


def test_reactive_case_matches_independent_exact_phasor_components() -> None:
    # Fraction oracle: loop Z = 0.2 + j0.15 and I = 8 - j6.
    # Real component of Z*I is 5/2, derived independently in the case record.
    data = _input()
    data = replace(
        data,
        comprimento=ComprimentoM(D("25")),
        cos_phi=D("0.8"),
        parametros=replace(
            data.parametros, resistencia_ohm_km=D("4"), reatancia_ohm_km=D("3")
        ),
    )
    result = calcular_queda_tensao(data)
    assert result.queda_v == D("2.5")
    assert result.queda_percentual == D("2.5")


def test_irrational_case_matches_independent_high_precision_geometry() -> None:
    # Unit equilateral triangle altitude + 1, evaluated independently at 90 digits.
    reference = D(
        "1.86602540378443864676372317075293618347140262690519031402790348972596650845440001854057309"
    )
    result = calcular_queda_tensao(replace(_input(), cos_phi=D("0.5")))
    assert abs(result.queda_v - reference) <= D("1e-27")


@pytest.mark.parametrize(
    "value, expected",
    [
        ("2.0001", VoltageDropStatus.DENTRO_LIMITE_DECLARADO),
        ("2", VoltageDropStatus.DENTRO_LIMITE_DECLARADO),
        ("1.9999", VoltageDropStatus.ACIMA_LIMITE_DECLARADO),
    ],
)
def test_compare_unrounded_values_even_when_display_rounding_would_hide_difference(
    value: str,
    expected: VoltageDropStatus,
) -> None:
    result = calcular_queda_tensao(replace(_input(), limite=_limit(value)))
    assert result.estado is expected
    assert result.queda_percentual == D("2")


@pytest.mark.parametrize(
    "voltage, expected",
    [
        ("127", "1.574803149606299212598425197"),
        ("220", "0.9090909090909090909090909091"),
    ],
)
def test_percent_uses_explicit_voltage_for_each_connection(
    voltage: str, expected: str
) -> None:
    phases = (
        (FaseAlimentacao.FASE_1,)
        if voltage == "127"
        else (FaseAlimentacao.FASE_1, FaseAlimentacao.FASE_2)
    )
    data = replace(
        _input(),
        tensao=TensaoV(D(voltage)),
        ligacao=LigacaoCircuito(phases, voltage == "127"),
    )
    result = calcular_queda_tensao(data)
    assert result.queda_v == D("2")
    assert result.queda_percentual == D(expected)


@pytest.mark.parametrize("current, expected", [("500", "100"), ("750", "150")])
def test_unphysical_estimate_is_retained_and_never_approves_comparison(
    current: str, expected: str
) -> None:
    result = calcular_queda_tensao(
        replace(_input(), corrente=CorrenteA(D(current)), limite=_limit("99"))
    )
    assert result.estado is VoltageDropStatus.FORA_APLICABILIDADE
    assert result.queda_v == D(expected)
    assert result.queda_percentual == D(expected)


def test_zero_current_and_explicitly_justified_zero_reactance() -> None:
    data = _input()
    parameters = replace(
        data.parametros,
        reatancia_ohm_km=D("0"),
        justificativa_reatancia_zero="Desprezada somente neste exemplo ficticio.",
    )
    assert calcular_queda_tensao(replace(data, parametros=parameters)).queda_v == D("2")
    result = calcular_queda_tensao(replace(data, corrente=CorrenteA(D("0"))))
    assert result.queda_v == result.queda_percentual == 0
    assert result.estado is VoltageDropStatus.SEM_COMPARACAO


@pytest.mark.parametrize(
    "field, value",
    [
        ("resistencia_ohm_km", D("0")),
        ("resistencia_ohm_km", D("-1")),
        ("reatancia_ohm_km", D("-1")),
        ("reatancia_ohm_km", D("0")),
        ("frequencia_hz", D("0")),
        ("temperatura_condutor_c", D("-273.15")),
        ("fonte", ""),
        ("revisao_fonte", " "),
        ("disposicao", None),
        ("material", "cobre"),
        ("secao", D("10")),
        ("justificativa_reatancia_zero", ""),
    ],
)
def test_invalid_cable_parameters_fail_explicitly(field: str, value: Any) -> None:
    with pytest.raises(EngineeringCalculationError):
        replace(_input().parametros, **{field: value})


@pytest.mark.parametrize(
    "value",
    [D("NaN"), D("Infinity"), D("-Infinity"), D("1e99"), D("1e-99"), True, 0.8, "0.8"],
)
@pytest.mark.parametrize(
    "field",
    [
        "resistencia_ohm_km",
        "reatancia_ohm_km",
        "temperatura_condutor_c",
        "frequencia_hz",
    ],
)
def test_every_numeric_parameter_rejects_unsafe_or_nondecimal_values(
    field: str, value: Any
) -> None:
    with pytest.raises(EngineeringCalculationError):
        replace(_input().parametros, **{field: value})


@pytest.mark.parametrize(
    "field, value",
    [
        ("cos_phi", D("0")),
        ("cos_phi", D("-0.5")),
        ("cos_phi", D("1.01")),
        ("cos_phi", D("NaN")),
        ("cos_phi", True),
        ("cos_phi", 0.8),
        ("hipotese", None),
        ("hipotese", "dois_condutores_iguais_carga_senoidal_concentrada"),
        ("justificativa_modelo", ""),
        ("identificacao_circuito", ""),
        ("comprimento", D("50")),
        ("corrente", True),
        ("tensao", D("100")),
        ("parametros", None),
        ("ligacao", None),
        ("limite", D("4")),
        ("comprimento", ComprimentoM(D("1e99"))),
        ("corrente", CorrenteA(D("1e99"))),
        ("tensao", TensaoV(D("1e99"))),
    ],
)
def test_invalid_estimate_input_does_not_produce_a_result(
    field: str, value: Any
) -> None:
    with pytest.raises(EngineeringCalculationError):
        replace(_input(), **{field: value})


@pytest.mark.parametrize(
    "value", [D("0"), D("-1"), D("100"), D("NaN"), D("Infinity"), D("1e99"), True, 4.0]
)
def test_declared_limit_has_no_default_or_implicit_numeric_coercion(value: Any) -> None:
    with pytest.raises(EngineeringCalculationError):
        DeclaredVoltageDropLimit(value, "Ficticio", "Somente o trecho")


def test_limit_requires_reference_and_segment_justification() -> None:
    with pytest.raises(EngineeringCalculationError):
        replace(_limit("4"), referencia="")
    with pytest.raises(EngineeringCalculationError):
        replace(_limit("4"), justificativa_trecho="")


@pytest.mark.parametrize(
    "phases, neutral",
    [
        ((FaseAlimentacao.FASE_1, FaseAlimentacao.FASE_2), True),
        (
            (FaseAlimentacao.FASE_1, FaseAlimentacao.FASE_2, FaseAlimentacao.FASE_3),
            False,
        ),
        (
            (FaseAlimentacao.FASE_1, FaseAlimentacao.FASE_2, FaseAlimentacao.FASE_3),
            True,
        ),
    ],
)
def test_unsupported_connections_are_rejected(
    phases: tuple[FaseAlimentacao, ...], neutral: bool
) -> None:
    with pytest.raises(EngineeringCalculationError):
        replace(_input(), ligacao=LigacaoCircuito(phases, neutral))


def test_context_isolation_preserves_callers_settings_flags_and_traps() -> None:
    data = replace(_input(), cos_phi=D("0.5"), tensao=TensaoV(D("127")))
    expected = calcular_queda_tensao(data)
    with localcontext() as ctx:
        ctx.prec = 4
        ctx.rounding = ROUND_DOWN
        ctx.Emax = 3
        ctx.Emin = -3
        ctx.traps[Inexact] = True
        ctx.flags[Inexact] = True
        flags = ctx.flags.copy()
        actual = calcular_queda_tensao(data)
        assert actual.queda_v == expected.queda_v
        assert actual.queda_percentual == expected.queda_percentual
        assert ctx.prec == 4 and ctx.rounding == ROUND_DOWN
        assert ctx.Emax == 3 and ctx.Emin == -3
        assert ctx.traps[Inexact]
        assert dict(ctx.flags) == flags, {
            signal.__name__: (flags[signal], ctx.flags[signal])
            for signal in flags
            if flags[signal] != ctx.flags[signal]
        }


def test_result_is_immutable_and_ledger_carries_parameters_and_provenance() -> None:
    data = replace(_input(), limite=_limit("1.99"))
    result = calcular_queda_tensao(data)
    for instance, name, value in (
        (result, "queda_v", D("0")),
        (data.parametros, "fonte", "Changed"),
    ):
        with pytest.raises(FrozenInstanceError):
            setattr(instance, name, value)
    assert len(result.ledger.passos) == 4
    recorded = {item.nome: item.valor for item in result.ledger.passos[0].entradas}
    assert recorded["fonte dos parametros"] == data.parametros.fonte
    assert recorded["revisao da fonte"] == data.parametros.revisao_fonte
    assert recorded["frequencia"] == D("60")
    assert recorded["limite declarado do trecho"] == D("1.99")
    assert result.ledger.passos[0].resultado is not None
    assert result.ledger.passos[0].resultado.valor == D("0.05")
    assert result.ledger.passos[2].regras_aplicadas[0].codigo == MODEL_VERSION
    assert result.ledger.passos[3].observacoes == result.estado.value
    # Execution IDs/timestamps follow the existing Ledger convention.
    other = calcular_queda_tensao(data)
    assert [(s.formula, s.entradas, s.resultado) for s in result.ledger.passos] == [
        (s.formula, s.entradas, s.resultado) for s in other.ledger.passos
    ]


def test_kernel_rejects_non_input_objects() -> None:
    with pytest.raises(EngineeringCalculationError):
        calcular_queda_tensao(None)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    "change",
    [
        "length",
        "current",
        "voltage",
        "resistance",
        "reactance",
        "cos_phi",
        "limit",
        "source",
    ],
)
def test_changes_produce_fresh_technical_results_without_caching(change: str) -> None:
    data = replace(_input(), cos_phi=D("0.8"))
    original = calcular_queda_tensao(data)
    replacements: dict[str, VoltageDropInput] = {
        "length": replace(data, comprimento=ComprimentoM(D("100"))),
        "current": replace(data, corrente=CorrenteA(D("20"))),
        "voltage": replace(data, tensao=TensaoV(D("200"))),
        "resistance": replace(
            data, parametros=replace(data.parametros, resistencia_ohm_km=D("4"))
        ),
        "reactance": replace(
            data, parametros=replace(data.parametros, reatancia_ohm_km=D("2"))
        ),
        "cos_phi": replace(data, cos_phi=D("1")),
        "limit": replace(data, limite=_limit("1")),
        "source": replace(data, parametros=replace(data.parametros, revisao_fonte="2")),
    }
    updated = calcular_queda_tensao(replacements[change])
    assert updated.entrada != original.entrada
    if change == "limit":
        assert updated.estado is VoltageDropStatus.ACIMA_LIMITE_DECLARADO
    elif change == "source":
        assert updated.ledger.passos[0].entradas != original.ledger.passos[0].entradas
    else:
        assert updated.queda_percentual != original.queda_percentual
    assert calcular_queda_tensao(data).queda_percentual == original.queda_percentual


def test_zero_reactance_still_requires_explicit_valid_reference() -> None:
    data = _input()
    parameters = replace(
        data.parametros,
        reatancia_ohm_km=D("0"),
        justificativa_reatancia_zero="Hipotese resistiva do exemplo ficticio.",
    )
    result = calcular_queda_tensao(replace(data, parametros=parameters))
    assert result.queda_v == D("2")
    first_inputs = {item.nome: item.valor for item in result.ledger.passos[0].entradas}
    assert (
        first_inputs["justificativa de X zero"]
        == parameters.justificativa_reatancia_zero
    )
    assert first_inputs["fonte dos parametros"] == parameters.fonte
