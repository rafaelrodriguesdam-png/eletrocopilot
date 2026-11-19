"""Readiness panel follows saved inputs and the current manual calculation."""

from __future__ import annotations

from unittest.mock import patch

from streamlit.testing.v1 import AppTest
from streamlit_app_test_helpers import (
    add_environment,
    click_button,
    generate_results,
    label_key,
    result,
    set_checkbox,
    set_selectbox,
    start_app,
)

_PAGE = "src/eletrocopilot/presentation/streamlit/pages/"


def _demo() -> AppTest:
    app = generate_results(click_button(start_app(), "carregar exemplo residencial"))
    return app.switch_page(_PAGE + "circuits.py").run()


def _table(app: AppTest) -> dict[str, dict[str, str]]:
    assert app.exception == []
    frame = next(
        item.value
        for item in app.dataframe
        if "Situação do percurso" in item.value.columns
    )
    return {row["Circuito"]: row for row in frame.to_dict(orient="records")}


def _save_length(app: AppTest) -> AppTest:
    next(item for item in app.text_input if item.label == "Comprimento (m)").set_value(
        "18,25"
    )
    return click_button(app, "salvar comprimento")


def _save_first_connection(app: AppTest) -> AppTest:
    identification = result(app).divisao_circuitos.circuitos[0].identificacao
    app = set_selectbox(app, label_key(f"Ligação de {identification}"), 3)
    return click_button(app, "salvar plano de ligacoes")


def test_partial_plan_exposes_only_calculated_currents_and_saved_lengths() -> None:
    app = _demo()
    table = _table(app)
    assert all(row["Tensão da ligação (V)"] == "—" for row in table.values())
    assert all(row["Corrente da ligação (A)"] == "—" for row in table.values())
    assert all(row["Situação do percurso"] == "Não informado" for row in table.values())

    app = _save_first_connection(_save_length(app))
    table = _table(app)
    first = result(app).divisao_circuitos.circuitos[0].identificacao
    assert table[first]["Comprimento (m)"] == "18,25 m"
    assert table[first]["Situação do percurso"] == "Informado"
    assert table[first]["Tensão da ligação (V)"] == "220 V"
    assert table[first]["Corrente da ligação (A)"] != "—"
    assert (
        table[first]["Próxima ação"]
        == "Conferir parâmetros no painel de queda de tensão"
    )
    remaining = [row for key, row in table.items() if key != first]
    assert remaining
    assert all(row["Corrente da ligação (A)"] == "—" for row in remaining)

    app = click_button(app, "remover plano de ligacoes")
    table = _table(app)
    assert all(row["Corrente da ligação (A)"] == "—" for row in table.values())
    assert table[first]["Comprimento (m)"] == "18,25 m"
    app = click_button(app, "remover comprimento")
    assert all(
        row["Situação do percurso"] == "Não informado" for row in _table(app).values()
    )


def test_changed_composition_requires_length_and_plan_review() -> None:
    app = _save_first_connection(_save_length(_demo()))
    app = add_environment(
        app.switch_page(_PAGE + "environments.py").run(), "Escritório"
    )
    # Old results are hidden before regeneration.
    app = app.switch_page(_PAGE + "circuits.py").run()
    assert not any(
        "Situação do percurso" in item.value.columns for item in app.dataframe
    )
    app = generate_results(app.switch_page(_PAGE + "overview.py").run())
    table = _table(app.switch_page(_PAGE + "circuits.py").run())
    assert table["CIR-ILU-01"]["Situação do percurso"] == "Revisar"
    assert table["CIR-ILU-01"]["Comprimento (m)"] == "—"
    assert "Revisar percurso" in table["CIR-ILU-01"]["Próxima ação"]
    assert all(row["Corrente da ligação (A)"] == "—" for row in table.values())


def test_changed_supply_topology_blocks_previous_manual_current() -> None:
    app = _save_first_connection(_demo())
    app = app.switch_page(_PAGE + "overview.py").run()
    app = click_button(set_checkbox(app, "f3", True), "salvar")
    app = generate_results(app).switch_page(_PAGE + "circuits.py").run()
    table = _table(app)
    assert all(row["Tensão da ligação (V)"] == "—" for row in table.values())
    assert all(row["Corrente da ligação (A)"] == "—" for row in table.values())


def test_manual_calculation_failure_keeps_panel_pending() -> None:
    app = _save_first_connection(_demo())
    with patch(
        "eletrocopilot.presentation.streamlit.app.calculate_streamlit_manual_phase_balance",
        side_effect=ValueError("Fictitious unavailable result"),
    ):
        app = app.run()
    assert all(row["Corrente da ligação (A)"] == "—" for row in _table(app).values())


def test_missing_supply_and_ungenerated_project_do_not_supply_reference_current() -> (
    None
):
    app = start_app().switch_page(_PAGE + "circuits.py").run()
    assert not any(
        "Situação do percurso" in item.value.columns for item in app.dataframe
    )
    app = add_environment(app.switch_page(_PAGE + "environments.py").run(), "Sala")
    app = generate_results(app.switch_page(_PAGE + "overview.py").run())
    table = _table(app.switch_page(_PAGE + "circuits.py").run())
    assert all(row["Tensão da ligação (V)"] == "—" for row in table.values())
    assert all(row["Corrente da ligação (A)"] == "—" for row in table.values())
