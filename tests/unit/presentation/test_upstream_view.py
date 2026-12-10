"""Integrated page scenarios, requiring the locked Streamlit environment."""

from __future__ import annotations

from decimal import Decimal

from streamlit.testing.v1 import AppTest
from streamlit_app_test_helpers import (
    click_button,
    generate_results,
    label_key,
    set_selectbox,
    start_app,
)

from eletrocopilot.engineering.voltage_drop.upstream import UpstreamVoltageDropSource
from eletrocopilot.presentation.streamlit.app import _UPSTREAM_VOLTAGE_DROP_STATE_KEY

PAGE = "src/eletrocopilot/presentation/streamlit/pages/"
ID = "CIR-ILU-01"


def _page() -> AppTest:
    app = generate_results(click_button(start_app(), "carregar exemplo residencial"))
    app = app.switch_page(PAGE + "circuits.py").run()
    app = set_selectbox(app, label_key("Ligação de CIR-ILU-01"), 3)
    return click_button(app, "salvar plano de ligacoes")


def _select(app: AppTest, identifier: str = ID) -> AppTest:
    return (
        next(x for x in app.selectbox if x.label == "Circuito para queda a montante")
        .set_value(identifier)
        .run(timeout=20)
    )


def _fill(app: AppTest, *, confirm: bool = True, drop: str = "0") -> AppTest:
    texts = {
        "Queda a montante (V)": drop,
        "Origem do percurso externo": "Origem fictícia",
        "Destino do percurso (quadro)": "Quadro fictício",
        "Fonte da informação": "Fonte fictícia",
        "Revisão da fonte": "1",
        "Justificativa de uso": "Somente teste",
        "Data de referência (AAAA-MM-DD)": "2026-11-29",
    }
    for widget in app.text_input:
        if widget.label in texts:
            widget.set_value(texts[widget.label])
    next(
        x for x in app.selectbox if x.label == "Tipo da informação a montante"
    ).set_value(UpstreamVoltageDropSource.MEDICAO)
    next(
        x for x in app.checkbox if x.label.startswith("Confirmo que revisei")
    ).set_value(confirm)
    return click_button(app, "salvar declaracao a montante")


def _regenerate(app: AppTest) -> AppTest:
    app = generate_results(app.switch_page(PAGE + "results.py").run())
    return app.switch_page(PAGE + "circuits.py").run(timeout=20)


def _rows(app: AppTest) -> list[dict[str, object]]:
    assert not app.exception
    rows = next(
        x.value for x in app.dataframe if "Situação a montante" in x.value.columns
    ).to_dict(orient="records")
    return list(rows)


def test_save_requires_confirmation_and_regeneration_then_remove() -> None:
    app = _select(_page())
    assert not app.exception
    assert (
        next(x for x in app.text_input if x.label == "Queda a montante (V)").value == ""
    )
    assert (
        next(
            x for x in app.selectbox if x.label == "Tipo da informação a montante"
        ).value
        is None
    )
    assert (
        next(
            x for x in app.text_input if x.label.startswith("Data de referência (")
        ).value
        == ""
    )
    app = _fill(app, confirm=False)
    assert any("Declaração não salva" in x.value for x in app.error)
    assert not app.session_state.filtered_state.get(
        _UPSTREAM_VOLTAGE_DROP_STATE_KEY, ()
    )
    app = _fill(app)
    assert not app.exception
    (entry,) = app.session_state[_UPSTREAM_VOLTAGE_DROP_STATE_KEY]
    assert entry.queda_v == Decimal(0)
    assert not any("Situação a montante" in x.value.columns for x in app.dataframe)
    app = _select(_regenerate(app))
    assert any(
        row["Circuito"] == ID and row["Situação a montante"] == "Entrada atual"
        for row in _rows(app)
    )
    assert not next(
        x for x in app.checkbox if x.label.startswith("Confirmo que revisei")
    ).value
    app = click_button(app, "remover declaracao a montante")
    assert not app.session_state[_UPSTREAM_VOLTAGE_DROP_STATE_KEY]
    app = _regenerate(app)
    assert any(
        row["Circuito"] == ID
        and row["Situação a montante"] == "Não informado"
        and row["Queda informada (V)"] == "—"
        for row in _rows(app)
    )


def test_invalid_edit_does_not_replace_saved_entry() -> None:
    app = _fill(_select(_page()), drop="1,25")
    original = app.session_state[_UPSTREAM_VOLTAGE_DROP_STATE_KEY]
    app = _fill(_select(_regenerate(app)), drop="NaN")
    assert any("Declaração não salva" in x.value for x in app.error)
    assert app.session_state[_UPSTREAM_VOLTAGE_DROP_STATE_KEY] == original


def test_switching_circuits_drops_unsubmitted_draft() -> None:
    app = _select(_page())
    next(x for x in app.text_input if x.label == "Queda a montante (V)").set_value("5")
    next(
        x for x in app.checkbox if x.label.startswith("Confirmo que revisei")
    ).set_value(True)
    other = next(str(row["Circuito"]) for row in _rows(app) if row["Circuito"] != ID)
    app = _select(app, other)
    app = _select(app)
    assert (
        next(x for x in app.text_input if x.label == "Queda a montante (V)").value == ""
    )
    assert not next(
        x for x in app.checkbox if x.label.startswith("Confirmo que revisei")
    ).value
