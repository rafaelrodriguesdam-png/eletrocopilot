"""CSV-02: distinguish reference CSV from manual connection currents."""

from __future__ import annotations

import csv
from decimal import Decimal
from importlib import import_module
from io import StringIO
from typing import cast

import pytest
from streamlit_app_test_helpers import (
    click_button,
    generate_results,
    label_key,
    result,
    set_selectbox,
    start_app,
    text_contains,
)

from eletrocopilot.presentation.streamlit import (
    StreamlitFlowResult,
    export_currents_csv,
)


@pytest.mark.parametrize("page", ["overview", "reports"])
def test_export_explains_reference_currents_with_distinct_manual_plan(
    page: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    app = generate_results(click_button(start_app(), "carregar exemplo residencial"))
    original_result = result(app)
    original_csv = export_currents_csv(original_result)
    circuit_id = "CIR-ILU-01"

    app = set_selectbox(app, label_key(f"Ligação de {circuit_id}"), 3)
    app = click_button(app, "salvar plano de ligacoes")
    assert app.exception == []
    app = app.switch_page(
        "src/eletrocopilot/presentation/streamlit/pages/circuits.py"
    ).run(timeout=20)
    tables = [
        table.value
        for table in app.dataframe
        if "Corrente conforme ligação (A)" in table.value.columns
    ]
    assert len(tables) == 1
    assert tables[0]["Tensão resolvida (V)"].tolist() == ["220 V"]
    assert tables[0]["Corrente conforme ligação (A)"].tolist() == ["3,09 A"]

    app_module = import_module("eletrocopilot.presentation.streamlit.app")
    build_payloads = app_module._build_csv_export_payloads
    captured: list[bytes] = []

    def capture_payloads(
        flow_result: StreamlitFlowResult,
    ) -> tuple[bytes, bytes, bytes, bytes]:
        payloads = cast(tuple[bytes, bytes, bytes, bytes], build_payloads(flow_result))
        captured.append(payloads[2])
        return payloads

    monkeypatch.setattr(app_module, "_build_csv_export_payloads", capture_payloads)
    app = app.switch_page(
        f"src/eletrocopilot/presentation/streamlit/pages/{page}.py"
    ).run(timeout=20)

    assert app.exception == []
    assert any(
        button.label == "Baixar correntes de referência CSV"
        for button in app.download_button
    )
    assert text_contains(
        app,
        "o csv de correntes contem os valores de referencia da geracao dos resultados",
    )
    assert text_contains(
        app,
        "ele nao inclui as correntes calculadas pelo plano manual de ligacoes, "
        "exibidas em circuitos e fases",
    )
    assert result(app) == original_result
    assert captured == [original_csv]
    rows = list(csv.reader(StringIO(captured[0].decode("utf-8-sig")), delimiter=";"))
    row = next(row for row in rows[1:] if row[0] == circuit_id)
    assert row[2:4] == ["680", "127"]
    assert Decimal(row[4].replace(",", ".")) == Decimal("680") / Decimal("127")
