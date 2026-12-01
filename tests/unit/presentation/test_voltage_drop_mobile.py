"""Readable summaries retain exact memory and engine comparison decisions."""

from decimal import ROUND_UP, Decimal, Inexact, localcontext

import pytest
from streamlit_app_test_helpers import click_button
from test_voltage_drop_ui import _app, _fill, _rows

from eletrocopilot.presentation.streamlit.voltage_drop_view import _summary_decimal_text


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("3.090909090909090909090909091", "3,0909"),
        ("0.6181818181818181818181818182", "0,6182"),
        ("0.2809917355371900826446280992", "0,2810"),
        ("0.28105", "0,2810"),
        ("0", "0,0000"),
        ("-0", "0,0000"),
        ("0.000000001", "< 0,0001"),
        ("-0.000000001", "Entre -0,0001 e 0"),
        ("123456789012345.67891", "123456789012345,6789"),
    ],
)
def test_display_rounding_is_context_independent_and_does_not_mutate_values(
    value: str, expected: str
) -> None:
    number = Decimal(value)
    with localcontext() as context:
        context.prec = 3
        context.rounding = ROUND_UP
        context.traps[Inexact] = True
        before = context.copy()
        assert _summary_decimal_text(number) == expected
        assert number.as_tuple() == Decimal(value).as_tuple()
        assert context.flags == before.flags
        assert context.prec == before.prec
        assert context.rounding == before.rounding


def test_real_panel_has_short_summary_and_exact_stacked_memory() -> None:
    app = _fill(_app())
    assert not app.exception
    row = next(r for r in _rows(app) if r["Circuito"] == "CIR-ILU-01")
    assert row["Queda estimada (V)"] == "0,6182"
    assert row["Queda estimada (%)"] == "0,2810"
    texts = [x.value for x in app.text]
    assert "Corrente conforme ligação: 3,0909 A" in texts
    assert "queda: 0,6181818181818181818181818182 V" in texts
    assert "queda percentual: 0,2809917355371900826446280992 %" in texts
    assert not any(x == "calculado_sem_comparacao" for x in texts)
    assert any(x.label == "Ver memória e valores completos" for x in app.expander)
    assert not any("Entrada" in x.value.columns for x in app.dataframe)
    assert any("delta_U = " in text for text in texts)
    assert any("percentual = 100 * delta_U / U" in text for text in texts)
    selector = next(
        x for x in app.selectbox if x.label == "Circuito para consultar a queda"
    )
    assert selector.options[0] == "CIR-ILU-01"
    app = selector.select(selector.options[-1]).run(timeout=20)
    assert any("Pendente" in text.value for text in app.text)


def test_same_rounded_percentage_keeps_opposite_engine_comparisons() -> None:
    app = _fill(_app())
    next(
        x
        for x in app.checkbox
        if x.label == "Comparar com limite declarado para este trecho"
    ).set_value(True)
    for limit, expected in [("0.280990", "Acima"), ("0.280992", "Dentro")]:
        for label, value in {
            "Limite declarado do trecho (%)": limit,
            "Referência do limite declarado": "Critério fictício",
            "Justificativa do limite para o trecho": "Teste de apresentação",
        }.items():
            next(x for x in app.text_input if x.label == label).set_value(value)
        app = click_button(app, "salvar parametros de queda")
        assert not app.exception
        row = next(r for r in _rows(app) if r["Circuito"] == "CIR-ILU-01")
        assert row["Queda estimada (%)"] == "0,2810"
        assert str(row["Comparação do trecho"]).startswith(expected)
        assert any("0,2809917355371900826446280992" in x.value for x in app.text)
