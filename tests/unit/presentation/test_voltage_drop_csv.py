"""Ready-result CSV accuracy, safety and real-page download freshness."""

from __future__ import annotations

import ast
import csv
from dataclasses import replace
from decimal import Decimal, Inexact, localcontext
from io import StringIO
from pathlib import Path, PurePosixPath
from unittest.mock import patch

import pytest
from streamlit.runtime.memory_media_file_storage import MemoryMediaFileStorage
from streamlit_app_test_helpers import add_environment, click_button
from test_voltage_drop_ui import PAGE, _app, _context, _fill

from eletrocopilot.engineering.voltage_drop import DeclaredVoltageDropLimit
from eletrocopilot.presentation.streamlit import (
    export_circuits_csv,
    export_currents_csv,
    export_load_forecast_csv,
    export_preliminary_materials_csv,
)
from eletrocopilot.presentation.streamlit.voltage_drop_csv import (
    VOLTAGE_DROP_CSV_FILE_NAME,
    VOLTAGE_DROP_CSV_HEADERS,
    VOLTAGE_DROP_CSV_NOTICE,
    export_voltage_drop_csv,
)
from eletrocopilot.presentation.streamlit.voltage_drop_flow import (
    StreamlitVoltageDropEvaluation,
    evaluate_streamlit_voltage_drop,
)

D = Decimal
LABEL = "Baixar queda de tensão dos trechos CSV"


def _evaluation() -> StreamlitVoltageDropEvaluation:
    flow, plan, route, settings = _context()
    return evaluate_streamlit_voltage_drop(flow, plan, (route,), (settings,))


def _rows(payload: bytes) -> list[dict[str, str]]:
    return list(csv.DictReader(StringIO(payload.decode("utf-8-sig")), delimiter=";"))


def _target(rows: list[dict[str, str]]) -> dict[str, str]:
    return next(row for row in rows if row["Circuito"] == "CIR-ILU-01")


def test_csv_keeps_effective_values_conditions_source_and_unrounded_result() -> None:
    evaluation = _evaluation()
    payload = export_voltage_drop_csv(evaluation)
    assert payload.startswith(b"\xef\xbb\xbf")
    rows = _rows(payload)
    row = _target(rows)
    outcome = next(
        x for x in evaluation.circuitos if x.identificacao_circuito == "CIR-ILU-01"
    )
    assert outcome.resultado is not None
    estimate = outcome.resultado
    assert row["Queda estimada (V)"] == format(estimate.queda_v, "f").replace(".", ",")
    assert row["Queda estimada (%)"] == format(estimate.queda_percentual, "f").replace(
        ".", ","
    )
    assert row["Corrente da ligação (A)"] == format(
        estimate.entrada.corrente.valor, "f"
    ).replace(".", ",")
    assert row["Tensão da ligação (V)"] == "220"
    assert row["Comprimento de ida (m)"] == "50"
    assert row["R por condutor (Ω/km)"] == "2"
    assert row["X por condutor (Ω/km)"] == "1"
    assert row["Fator de deslocamento cos φ"] == "1"
    assert row["Material do cabo de referência"] == "cobre"
    assert row["Seção de referência (mm²)"] == "10"
    assert row["Identificação do cabo de referência"] == "Cabo fictício"
    assert row["Temperatura do condutor (°C)"] == "70"
    assert row["Frequência dos parâmetros (Hz)"] == "60"
    assert row["Disposição dos condutores"] == "Dois condutores iguais"
    assert row["Fonte dos parâmetros"] == "Fonte sintética"
    assert row["Revisão da fonte"] == "1"
    assert row["Justificativa da hipótese"] == "Hipótese fictícia revisada"
    assert row["Modelo"] == estimate.modelo
    assert row["Origem da corrente e tensão"] == "Plano manual atual"
    assert row["Neutro utilizado"] == "Não"
    assert row["Fases utilizadas"]
    assert row["Comparação do trecho"] == "Sem comparação (limite não declarado)"
    assert row["Limite declarado do trecho (%)"] == ""
    assert row["Referência do limite"] == ""
    assert row["Fonte da fórmula"].startswith(
        "https://www.electrical-installation.org/"
    )
    assert all(r["Aviso de escopo"] == VOLTAGE_DROP_CSV_NOTICE for r in rows)
    assert all(set(r) == set(VOLTAGE_DROP_CSV_HEADERS) for r in rows)


@pytest.mark.parametrize(
    "blocked", ["no_plan", "no_route", "no_settings", "stale_route", "stale_settings"]
)
def test_unavailable_circuits_never_export_old_numbers_or_default_zero(
    blocked: str,
) -> None:
    flow, plan, route, settings = _context()
    routes = (
        ()
        if blocked == "no_route"
        else (
            (
                replace(route, assinatura_composicao="a" * 64)
                if blocked == "stale_route"
                else route
            ),
        )
    )
    parameters = (
        ()
        if blocked == "no_settings"
        else (
            (
                replace(settings, assinatura_composicao="b" * 64)
                if blocked == "stale_settings"
                else settings
            ),
        )
    )
    evaluation = evaluate_streamlit_voltage_drop(
        flow, None if blocked == "no_plan" else plan, routes, parameters
    )
    row = _target(_rows(export_voltage_drop_csv(evaluation)))
    assert row["Situação da queda"] == (
        "Requer revisão" if blocked.startswith("stale") else "Pendente de dados"
    )
    for column in [
        "Queda estimada (V)",
        "Queda estimada (%)",
        "Corrente da ligação (A)",
        "Tensão da ligação (V)",
        "Comprimento de ida (m)",
        "R por condutor (Ω/km)",
        "Modelo",
        "Comparação do trecho",
    ]:
        assert row[column] == ""
    assert row["Orientação"]


@pytest.mark.parametrize(
    "limit,expected", [("99", "Dentro do limite"), ("0.0001", "Acima do limite")]
)
def test_explicit_limit_and_sources_follow_the_ready_comparison(
    limit: str, expected: str
) -> None:
    flow, plan, route, settings = _context()
    settings = replace(
        settings,
        limite=DeclaredVoltageDropLimit(
            D(limit), "Critério fictício", "Apenas trecho quadro-carga"
        ),
    )
    row = _target(
        _rows(
            export_voltage_drop_csv(
                evaluate_streamlit_voltage_drop(flow, plan, (route,), (settings,))
            )
        )
    )
    assert row["Comparação do trecho"].startswith(expected)
    assert row["Limite declarado do trecho (%)"] == limit.replace(".", ",")
    assert row["Referência do limite"] == "Critério fictício"
    assert row["Justificativa do limite no trecho"] == "Apenas trecho quadro-carga"


def test_outside_applicability_exports_raw_values_without_clamping() -> None:
    flow, plan, route, settings = _context()
    settings = replace(
        settings, parametros=replace(settings.parametros, resistencia_ohm_km=D("1e12"))
    )
    row = _target(
        _rows(
            export_voltage_drop_csv(
                evaluate_streamlit_voltage_drop(flow, plan, (route,), (settings,))
            )
        )
    )
    assert row["Situação da queda"] == "Fora da aplicabilidade"
    assert row["Comparação do trecho"].startswith("Fora da aplicabilidade")
    assert D(row["Queda estimada (%)"].replace(",", ".")) > 100
    assert "Tensão final" not in row


def test_orphan_settings_are_separate_rows_without_effective_values() -> None:
    flow, plan, route, settings = _context()
    orphan = replace(settings, identificacao_circuito="CIR-TUE-999")
    evaluation = evaluate_streamlit_voltage_drop(
        flow, plan, (route,), (settings, orphan)
    )
    rows = _rows(export_voltage_drop_csv(evaluation))
    assert len(rows) == len(flow.divisao_circuitos.circuitos) + 1
    row = rows[-1]
    assert row["Circuito"] == orphan.identificacao_circuito
    assert row["Registro"] == "Parâmetros de circuito ausente"
    assert row["Situação da queda"] == "Requer revisão"
    assert row["Queda estimada (V)"] == ""
    assert row["Comprimento de ida (m)"] == ""
    assert row["Fonte dos parâmetros"] == ""


@pytest.mark.parametrize("prefix", ["=", "+", "-", "@", "\t", "\r", "\n"])
def test_every_text_row_uses_existing_formula_neutralization(prefix: str) -> None:
    evaluation = _evaluation()
    target = next(
        x for x in evaluation.circuitos if x.identificacao_circuito == "CIR-ILU-01"
    )
    changed = replace(target, motivo=prefix + "conteúdo sintético")
    rows = _rows(export_voltage_drop_csv(replace(evaluation, circuitos=(changed,))))
    assert rows[0]["Orientação"] == "'" + prefix + "conteúdo sintético"


def test_metadata_quotes_semicolons_newlines_zero_x_and_negative_temperature() -> None:
    flow, plan, route, settings = _context()
    source = 'Fonte "fictícia"; revisão\nsegunda linha'
    settings = replace(
        settings,
        parametros=replace(
            settings.parametros,
            fonte=source,
            reatancia_ohm_km=D("0"),
            justificativa_reatancia_zero="Parcela desprezada no exemplo",
            temperatura_condutor_c=D("-10"),
        ),
    )
    row = _target(
        _rows(
            export_voltage_drop_csv(
                evaluate_streamlit_voltage_drop(flow, plan, (route,), (settings,))
            )
        )
    )
    assert row["Fonte dos parâmetros"] == source
    assert row["X por condutor (Ω/km)"] == "0"
    assert row["Justificativa de X zero"] == "Parcela desprezada no exemplo"
    assert row["Temperatura do condutor (°C)"] == "'-10"


def test_export_is_stable_without_recalculation_and_ignores_decimal_context() -> None:
    evaluation = _evaluation()
    expected = export_voltage_drop_csv(evaluation)
    with (
        patch(
            "eletrocopilot.engineering.voltage_drop.connections.calcular_queda_tensao",
            side_effect=AssertionError("recalculation"),
        ),
        patch(
            "eletrocopilot.engineering.voltage_drop.connections.calcular_corrente_circuito_por_ligacao",
            side_effect=AssertionError("recalculation"),
        ),
        patch(
            "eletrocopilot.presentation.streamlit.voltage_drop_flow.avaliar_queda_tensao_circuitos",
            side_effect=AssertionError("recalculation"),
        ),
        localcontext() as context,
    ):
        context.prec = 3
        context.traps[Inexact] = True
        assert (
            export_voltage_drop_csv(
                replace(evaluation, circuitos=tuple(reversed(evaluation.circuitos)))
            )
            == expected
        )
        assert context.prec == 3 and context.traps[Inexact]
    assert export_voltage_drop_csv(_evaluation()) == expected


def test_legacy_exports_are_unchanged_and_ready_empty_evaluation_has_header_only() -> (
    None
):
    flow, _, _, _ = _context()
    exporters = (
        export_load_forecast_csv,
        export_circuits_csv,
        export_currents_csv,
        export_preliminary_materials_csv,
    )
    previous = tuple(exporter(flow) for exporter in exporters)
    evaluation = _evaluation()
    assert (
        _rows(
            export_voltage_drop_csv(
                replace(evaluation, circuitos=(), parametros_orfaos=())
            )
        )
        == []
    )
    assert tuple(exporter(flow) for exporter in exporters) == previous


def test_download_contains_the_same_ready_evaluation_rendered_on_actual_page() -> None:
    app = _fill(_app())
    storage = MemoryMediaFileStorage("/mock/media")
    with (
        patch(
            "streamlit.testing.v1.app_test.MemoryMediaFileStorage", return_value=storage
        ),
        patch(
            "eletrocopilot.presentation.streamlit.voltage_drop_view.export_voltage_drop_csv",
            wraps=export_voltage_drop_csv,
        ) as export,
    ):
        app = app.run(timeout=20)
    assert not app.exception
    assert export.call_count == 1
    button = next(
        item.proto for item in app.get("download_button") if item.proto.label == LABEL
    )
    payload = storage.get_file(PurePosixPath(button.url).name).content
    assert payload == export_voltage_drop_csv(export.call_args.args[0])
    assert _target(_rows(payload))["Queda estimada (V)"]
    assert VOLTAGE_DROP_CSV_FILE_NAME == "queda-tensao-trechos.csv"
    app = click_button(app, "remover comprimento")
    assert not app.exception
    app = add_environment(
        app.switch_page(PAGE + "environments.py").run(), "Escritório fictício"
    )
    app = app.switch_page(PAGE + "circuits.py").run()
    assert not any(item.label == LABEL for item in app.download_button)


def test_csv_module_contains_no_calculation_or_ui_imports() -> None:
    path = (
        Path(__file__).resolve().parents[3]
        / "src/eletrocopilot/presentation/streamlit/voltage_drop_csv.py"
    )
    tree = ast.parse(path.read_text())
    forbidden = {
        "calcular_queda_tensao",
        "avaliar_queda_tensao_circuitos",
        "evaluate_streamlit_voltage_drop",
        "calcular_corrente_circuito_por_ligacao",
        "dividir_circuitos_residenciais",
    }
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            assert all(alias.name != "streamlit" for alias in node.names)
        if isinstance(node, ast.ImportFrom):
            assert all(alias.name not in forbidden for alias in node.names)
            assert "voltage_drop_view" not in (node.module or "")
        if isinstance(node, ast.Call):
            name = (
                node.func.id
                if isinstance(node.func, ast.Name)
                else node.func.attr if isinstance(node.func, ast.Attribute) else ""
            )
            assert name not in forbidden
