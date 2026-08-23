from dataclasses import FrozenInstanceError, replace
from decimal import Decimal, localcontext
from typing import Any, cast

import pytest

from eletrocopilot.domain.enums import FaseAlimentacao
from eletrocopilot.domain.value_objects import CorrenteA
from eletrocopilot.engineering.balancing import (
    PhaseCurrent,
    PhaseCurrentAggregationResult,
    PhaseCurrentPairDifference,
    PhaseImbalanceMetrics,
    calcular_metricas_desequilibrio_fases,
)
from eletrocopilot.engineering.exceptions import EngineeringCalculationError
from eletrocopilot.engineering.memorial import CalculationLedger


def _result(
    values: tuple[Decimal, ...],
    *,
    phases: tuple[FaseAlimentacao, ...] | None = None,
    pending: tuple[str, ...] = (),
) -> PhaseCurrentAggregationResult:
    resolved_phases = (
        phases
        or (
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_2,
            FaseAlimentacao.FASE_3,
        )[: len(values)]
    )

    return PhaseCurrentAggregationResult(
        fases=tuple(
            PhaseCurrent(fase=phase, corrente=CorrenteA(value))
            for phase, value in zip(resolved_phases, values, strict=True)
        ),
        circuitos_pendentes=pending,
        ledger=CalculationLedger(contexto="teste"),
    )


def test_uma_fase_tem_amplitude_zero_e_sem_pares() -> None:
    metrics = calcular_metricas_desequilibrio_fases(_result((Decimal("10"),)))

    assert metrics.corrente_minima == CorrenteA(Decimal("10"))
    assert metrics.corrente_maxima == CorrenteA(Decimal("10"))
    assert metrics.amplitude == CorrenteA(Decimal("0"))
    assert metrics.fases_minimas == (FaseAlimentacao.FASE_1,)
    assert metrics.fases_maximas == (FaseAlimentacao.FASE_1,)
    assert metrics.diferencas_pares == ()


def test_duas_fases_calculam_um_par() -> None:
    metrics = calcular_metricas_desequilibrio_fases(
        _result((Decimal("12"), Decimal("7")))
    )

    assert metrics.amplitude == CorrenteA(Decimal("5"))
    assert metrics.diferencas_pares == (
        PhaseCurrentPairDifference(
            fase_a=FaseAlimentacao.FASE_1,
            fase_b=FaseAlimentacao.FASE_2,
            diferenca=CorrenteA(Decimal("5")),
        ),
    )


def test_tres_fases_preservam_ordem_deterministica_dos_pares() -> None:
    metrics = calcular_metricas_desequilibrio_fases(
        _result((Decimal("10"), Decimal("4"), Decimal("7")))
    )

    assert metrics.diferencas_pares == (
        PhaseCurrentPairDifference(
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_2,
            CorrenteA(Decimal("6")),
        ),
        PhaseCurrentPairDifference(
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_3,
            CorrenteA(Decimal("3")),
        ),
        PhaseCurrentPairDifference(
            FaseAlimentacao.FASE_2,
            FaseAlimentacao.FASE_3,
            CorrenteA(Decimal("3")),
        ),
    )


def test_todas_iguais_aparecem_nos_dois_extremos() -> None:
    metrics = calcular_metricas_desequilibrio_fases(
        _result((Decimal("8"), Decimal("8"), Decimal("8")))
    )

    expected = (
        FaseAlimentacao.FASE_1,
        FaseAlimentacao.FASE_2,
        FaseAlimentacao.FASE_3,
    )
    assert metrics.amplitude == CorrenteA(Decimal("0"))
    assert metrics.fases_minimas == expected
    assert metrics.fases_maximas == expected


def test_empate_na_maxima_preserva_todas_as_fases() -> None:
    metrics = calcular_metricas_desequilibrio_fases(
        _result((Decimal("10"), Decimal("10"), Decimal("5")))
    )

    assert metrics.fases_maximas == (
        FaseAlimentacao.FASE_1,
        FaseAlimentacao.FASE_2,
    )
    assert metrics.fases_minimas == (FaseAlimentacao.FASE_3,)


def test_empate_na_minima_preserva_todas_as_fases() -> None:
    metrics = calcular_metricas_desequilibrio_fases(
        _result((Decimal("5"), Decimal("5"), Decimal("10")))
    )

    assert metrics.fases_minimas == (
        FaseAlimentacao.FASE_1,
        FaseAlimentacao.FASE_2,
    )
    assert metrics.fases_maximas == (FaseAlimentacao.FASE_3,)


def test_pendencias_sao_preservadas_exatamente() -> None:
    pending = ("CIR-02", "CIR-03")
    metrics = calcular_metricas_desequilibrio_fases(
        _result((Decimal("10"),), pending=pending)
    )

    assert metrics.circuitos_pendentes is pending


def test_decimal_extremo_preserva_diferenca_exata() -> None:
    with localcontext() as context:
        context.prec = 120
        expected = Decimal("1E+100") - Decimal("1E-12")

    metrics = calcular_metricas_desequilibrio_fases(
        _result((Decimal("1E+100"), Decimal("1E-12")))
    )

    assert metrics.amplitude.valor == expected
    assert metrics.diferencas_pares[0].diferenca.valor == expected


def test_contexto_decimal_externo_nao_controla_resultado() -> None:
    with localcontext() as context:
        context.prec = 7

        metrics = calcular_metricas_desequilibrio_fases(
            _result((Decimal("1E+100"), Decimal("1E-12")))
        )

        assert context.prec == 7

    with localcontext() as context:
        context.prec = 120
        expected = Decimal("1E+100") - Decimal("1E-12")

    assert metrics.amplitude.valor == expected


def test_modelos_sao_imutaveis() -> None:
    pair = PhaseCurrentPairDifference(
        FaseAlimentacao.FASE_1,
        FaseAlimentacao.FASE_2,
        CorrenteA(Decimal("1")),
    )
    metrics = calcular_metricas_desequilibrio_fases(
        _result((Decimal("2"), Decimal("1")))
    )

    with pytest.raises(FrozenInstanceError):
        cast(Any, pair).diferenca = CorrenteA(Decimal("2"))

    with pytest.raises(FrozenInstanceError):
        cast(Any, metrics).amplitude = CorrenteA(Decimal("2"))


def test_tipo_de_resultado_invalido_e_rejeitado() -> None:
    with pytest.raises(
        EngineeringCalculationError,
        match="PhaseCurrentAggregationResult",
    ):
        calcular_metricas_desequilibrio_fases(cast(Any, object()))


def test_resultado_sem_fases_e_rejeitado() -> None:
    result = replace(_result((Decimal("1"),)), fases=())

    with pytest.raises(
        EngineeringCalculationError,
        match="pelo menos uma fase",
    ):
        calcular_metricas_desequilibrio_fases(result)


def test_fases_devem_ser_tupla() -> None:
    result = replace(
        _result((Decimal("1"),)),
        fases=cast(
            Any, [PhaseCurrent(FaseAlimentacao.FASE_1, CorrenteA(Decimal("1")))]
        ),
    )

    with pytest.raises(EngineeringCalculationError, match="tupla"):
        calcular_metricas_desequilibrio_fases(result)


def test_item_que_nao_e_phase_current_e_rejeitado() -> None:
    result = replace(
        _result((Decimal("1"),)),
        fases=cast(Any, ("invalido",)),
    )

    with pytest.raises(EngineeringCalculationError, match="PhaseCurrent"):
        calcular_metricas_desequilibrio_fases(result)


def test_fase_invalida_e_rejeitada() -> None:
    result = replace(
        _result((Decimal("1"),)),
        fases=(
            PhaseCurrent(
                fase=cast(Any, "F1"),
                corrente=CorrenteA(Decimal("1")),
            ),
        ),
    )

    with pytest.raises(EngineeringCalculationError, match="fase agregada invalida"):
        calcular_metricas_desequilibrio_fases(result)


def test_corrente_invalida_e_rejeitada() -> None:
    result = replace(
        _result((Decimal("1"),)),
        fases=(
            PhaseCurrent(
                fase=FaseAlimentacao.FASE_1,
                corrente=cast(Any, Decimal("1")),
            ),
        ),
    )

    with pytest.raises(EngineeringCalculationError, match="corrente de fase invalida"):
        calcular_metricas_desequilibrio_fases(result)


def test_fases_duplicadas_sao_rejeitadas() -> None:
    result = _result(
        (Decimal("1"), Decimal("2")),
        phases=(
            FaseAlimentacao.FASE_1,
            FaseAlimentacao.FASE_1,
        ),
    )

    with pytest.raises(EngineeringCalculationError, match="fases duplicadas"):
        calcular_metricas_desequilibrio_fases(result)


def test_ordem_nao_canonica_e_rejeitada() -> None:
    result = _result(
        (Decimal("1"), Decimal("2")),
        phases=(
            FaseAlimentacao.FASE_2,
            FaseAlimentacao.FASE_1,
        ),
    )

    with pytest.raises(EngineeringCalculationError, match="ordem canonica"):
        calcular_metricas_desequilibrio_fases(result)


def test_pendentes_devem_ser_tupla() -> None:
    result = replace(
        _result((Decimal("1"),)),
        circuitos_pendentes=cast(Any, ["CIR-02"]),
    )

    with pytest.raises(
        EngineeringCalculationError, match="pendentes devem ser uma tupla"
    ):
        calcular_metricas_desequilibrio_fases(result)


@pytest.mark.parametrize(
    "pending",
    [
        ("",),
        (cast(Any, 123),),
    ],
)
def test_identificacoes_pendentes_invalidas_sao_rejeitadas(
    pending: tuple[Any, ...],
) -> None:
    result = replace(
        _result((Decimal("1"),)),
        circuitos_pendentes=cast(Any, pending),
    )

    with pytest.raises(
        EngineeringCalculationError,
        match="textos nao vazios",
    ):
        calcular_metricas_desequilibrio_fases(result)


def test_identificacoes_pendentes_duplicadas_sao_rejeitadas() -> None:
    result = replace(
        _result((Decimal("1"),)),
        circuitos_pendentes=("CIR-02", "CIR-02"),
    )

    with pytest.raises(EngineeringCalculationError, match="duplicadas"):
        calcular_metricas_desequilibrio_fases(result)


def test_retorna_tipo_publico_esperado() -> None:
    metrics = calcular_metricas_desequilibrio_fases(
        _result((Decimal("3"), Decimal("1")))
    )

    assert isinstance(metrics, PhaseImbalanceMetrics)
