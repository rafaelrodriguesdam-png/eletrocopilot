"""Actual PDF extraction, plain-text safety and ready-evaluation UI integration."""

from __future__ import annotations

import ast
import logging
import re
from dataclasses import FrozenInstanceError, replace
from decimal import Decimal, Inexact, localcontext
from io import BytesIO
from pathlib import Path, PurePosixPath
from typing import cast
from unittest.mock import patch

import pytest
from pypdf import PdfReader
from pypdf.generic import DictionaryObject
from streamlit.runtime.memory_media_file_storage import MemoryMediaFileStorage
from streamlit_app_test_helpers import add_environment, click_button
from test_voltage_drop_ui import PAGE, _app, _context, _fill

from eletrocopilot.engineering.memorial.calculation_ledger import AppliedRule
from eletrocopilot.engineering.voltage_drop import DeclaredVoltageDropLimit
from eletrocopilot.infrastructure.reports.voltage_drop_document import (
    VOLTAGE_DROP_PDF_FILE_NAME,
    VOLTAGE_DROP_PDF_NOTICE,
    VoltageDropDocument,
    VoltageDropReportCircuit,
)
from eletrocopilot.infrastructure.reports.voltage_drop_pdf import build_voltage_drop_pdf
from eletrocopilot.presentation.error_handling import (
    PresentationOperation,
    safe_unexpected_error_message,
)
from eletrocopilot.presentation.streamlit.voltage_drop_document import (
    build_voltage_drop_document,
)
from eletrocopilot.presentation.streamlit.voltage_drop_flow import (
    StreamlitVoltageDropEvaluation,
    evaluate_streamlit_voltage_drop,
)

D = Decimal
LABEL = "Baixar memorial de queda dos trechos PDF"
VIEW = "eletrocopilot.presentation.streamlit.voltage_drop_view."


def _evaluation() -> StreamlitVoltageDropEvaluation:
    flow, plan, route, settings = _context()
    return evaluate_streamlit_voltage_drop(flow, plan, (route,), (settings,))


def _pdf_text(data: bytes) -> str:
    return "\n".join(page.extract_text() for page in PdfReader(BytesIO(data)).pages)


def _compact(text: str) -> str:
    return "".join(text.split())


def test_complete_pdf_preserves_effective_values_and_every_ledger_field() -> None:
    evaluation = _evaluation()
    document = build_voltage_drop_document("Projeto fictício", evaluation)
    data = build_voltage_drop_pdf(document)
    reader = PdfReader(BytesIO(data))
    text = _pdf_text(data)
    assert data.startswith(b"%PDF-")
    assert reader.metadata is not None
    assert reader.metadata.title == "EletroCopilot | Queda de tensão por trecho"
    fonts: list[DictionaryObject] = []
    for page in reader.pages:
        resources = cast(DictionaryObject, page["/Resources"])
        references = cast(DictionaryObject, resources["/Font"])
        fonts.extend(
            cast(DictionaryObject, ref.get_object()) for ref in references.values()
        )
    phi_fonts = [f for f in fonts if "DejaVuSans" in str(f.get("/BaseFont"))]
    assert phi_fonts
    assert all(
        "/FontFile2" in cast(DictionaryObject, f["/FontDescriptor"]) for f in phi_fonts
    )
    assert "calculado_sem_comparacao" not in text
    assert _compact("Sem comparação (limite não declarado)") in _compact(text)
    assert _compact("F1 + F2") in _compact(text)
    assert "Projeto fictício" in text
    assert _compact(VOLTAGE_DROP_PDF_NOTICE) in _compact(text)
    assert "0,6181818181818181818181818182" in _compact(text)
    assert "0,2809917355371900826446280992" in _compact(text)
    circuit = document.circuits[0]
    assert circuit.identifier == "CIR-ILU-01"
    assert circuit.effective_inputs
    for label, value in circuit.summary + circuit.effective_inputs:
        assert _compact(label) in _compact(text)
        assert _compact(value) in _compact(text)
    outcome = next(o for o in evaluation.circuitos if o.resultado is not None)
    assert outcome.resultado is not None
    assert len(circuit.steps) == len(outcome.resultado.ledger.passos) == 4
    for section in circuit.steps:
        assert _compact(section.title) in _compact(text)
        for label, value in section.fields:
            assert _compact(label) in _compact(text)
            assert _compact(value) in _compact(text)
    for number, page in enumerate(reader.pages, 1):
        assert tuple(float(x) for x in page.mediabox[2:]) == pytest.approx(
            (595.2756, 841.8898), abs=0.001
        )
        page_text = page.extract_text()
        assert f"Página {number}" in page_text
        assert "sem conformidade NBR 5410 ou cabo final" in page_text
        assert not page.get("/Annots")


@pytest.mark.parametrize(
    "blocked", ["no_plan", "no_route", "no_settings", "stale_route", "stale_settings"]
)
def test_pending_and_review_have_no_effective_inputs_or_fabricated_memory(
    blocked: str,
) -> None:
    flow, plan, route, settings = _context()
    evaluation = evaluate_streamlit_voltage_drop(
        flow,
        None if blocked == "no_plan" else plan,
        (
            ()
            if blocked == "no_route"
            else (
                (
                    replace(route, assinatura_composicao="0" * 64)
                    if blocked == "stale_route"
                    else route
                ),
            )
        ),
        (
            ()
            if blocked == "no_settings"
            else (
                (
                    replace(settings, assinatura_composicao="0" * 64)
                    if blocked == "stale_settings"
                    else settings
                ),
            )
        ),
    )
    document = build_voltage_drop_document("Pendências", evaluation)
    assert all(not c.effective_inputs and not c.steps for c in document.circuits)
    text = _pdf_text(build_voltage_drop_pdf(document))
    assert "Não disponível" in text
    assert "0,618181" not in text
    assert "Entradas efetivas" not in text
    assert "Pendente de dados" in text or "Requer revisão" in text


@pytest.mark.parametrize("limit", [None, "99", "0.0001"])
def test_optional_limit_comparison_is_copied_from_ready_result(
    limit: str | None,
) -> None:
    flow, plan, route, settings = _context()
    if limit:
        settings = replace(
            settings,
            limite=DeclaredVoltageDropLimit(
                D(limit), "Critério sintético", "Somente o trecho fictício"
            ),
        )
    evaluation = evaluate_streamlit_voltage_drop(flow, plan, (route,), (settings,))
    text = _compact(
        _pdf_text(
            build_voltage_drop_pdf(build_voltage_drop_document("Limite", evaluation))
        )
    )
    expected = (
        "Sem comparação (limite não declarado)"
        if limit is None
        else (
            "Dentro do limite declarado do trecho"
            if limit == "99"
            else "Acima do limite declarado do trecho"
        )
    )
    assert _compact(expected) in text
    if limit:
        assert "Critériosintético" in text
        assert "Somenteotrechofictício" in text


def test_raw_outside_applicability_and_orphans_are_preserved_separately() -> None:
    flow, plan, route, settings = _context()
    settings = replace(
        settings, parametros=replace(settings.parametros, resistencia_ohm_km=D("1e12"))
    )
    orphan = replace(settings, identificacao_circuito="CIR-AUSENTE")
    evaluation = evaluate_streamlit_voltage_drop(
        flow, plan, (route,), (settings, orphan)
    )
    document = build_voltage_drop_document("Bruto", evaluation)
    text = _pdf_text(build_voltage_drop_pdf(document))
    outcome = next(o for o in evaluation.circuitos if o.resultado is not None)
    assert outcome.resultado is not None
    assert outcome.resultado.queda_percentual > 100
    assert format(outcome.resultado.queda_percentual, "f").replace(
        ".", ","
    ) in _compact(text)
    assert "Fora da aplicabilidade" in text
    assert "Parâmetros de circuitos ausentes" in text
    assert "CIR-AUSENTE" in text
    assert "tensão final" not in text.lower()
    assert all(c.identifier != "CIR-AUSENTE" for c in document.circuits)


def test_ready_document_is_immutable_stable_and_has_no_recalculation() -> None:
    evaluation = _evaluation()
    expected = build_voltage_drop_document("Estável", evaluation)
    with (
        patch(
            "eletrocopilot.engineering.voltage_drop.connections.calcular_queda_tensao",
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
            build_voltage_drop_document(
                "Estável",
                replace(evaluation, circuitos=tuple(reversed(evaluation.circuitos))),
            )
            == expected
        )
        assert build_voltage_drop_pdf(expected).startswith(b"%PDF-")
        assert context.prec == 3 and context.traps[Inexact]
    assert build_voltage_drop_document("Estável", _evaluation()) == expected
    with pytest.raises(FrozenInstanceError):
        expected.project_name = "alterado"  # type: ignore[misc]


def test_user_markup_is_literal_and_pdf_has_no_links_or_embedded_actions() -> None:
    sentinel = '<b>literal</b> [foto](https://example.invalid/a) & "texto"'
    document = VoltageDropDocument(
        sentinel,
        (VoltageDropReportCircuit("CIR-TESTE", (("Fonte", sentinel),)),),
    )
    data = build_voltage_drop_pdf(document)
    text = _compact(_pdf_text(data))
    assert _compact(sentinel) in text
    reader = PdfReader(BytesIO(data))
    assert not cast(DictionaryObject, reader.trailer["/Root"]).get("/OpenAction")
    assert all(not page.get("/Annots") for page in reader.pages)


def test_long_rows_split_across_pages_without_dropping_text() -> None:
    long_text = " ".join(f"PALAVRA{i:04}" for i in range(400))
    document = VoltageDropDocument(
        "Paginação sintética",
        (VoltageDropReportCircuit("CIR-LONGO", (("Fonte", long_text),)),),
    )
    data = build_voltage_drop_pdf(document)
    text = _pdf_text(data)
    assert len(PdfReader(BytesIO(data)).pages) > 1
    assert re.findall(r"PALAVRA\d{4}", text) == long_text.split()


def test_actual_page_download_uses_same_evaluation_as_table_and_csv() -> None:
    app = _fill(_app())
    storage = MemoryMediaFileStorage("/mock/media")
    with (
        patch(
            "streamlit.testing.v1.app_test.MemoryMediaFileStorage", return_value=storage
        ),
        patch(
            VIEW + "build_voltage_drop_document", wraps=build_voltage_drop_document
        ) as build,
        patch(VIEW + "export_voltage_drop_csv") as csv_export,
    ):
        csv_export.return_value = b"csv"
        app = app.run(timeout=30)
    assert not app.exception
    assert build.call_count == csv_export.call_count == 1
    assert build.call_args.args[1] is csv_export.call_args.args[0]
    button = next(x.proto for x in app.get("download_button") if x.proto.label == LABEL)
    payload = storage.get_file(PurePosixPath(button.url).name).content
    assert "0,6181818181818181818181818182" in _compact(_pdf_text(payload))
    assert VOLTAGE_DROP_PDF_FILE_NAME == "memorial-queda-tensao-trechos.pdf"
    app = click_button(app, "remover comprimento")
    assert not app.exception
    assert any(x.proto.label == LABEL for x in app.get("download_button"))
    app = add_environment(app.switch_page(PAGE + "environments.py").run(), "Sala teste")
    app = app.switch_page(PAGE + "circuits.py").run()
    assert not any(x.proto.label == LABEL for x in app.get("download_button"))


def test_render_failure_removes_previous_download_and_preserves_saved_state(
    caplog: pytest.LogCaptureFixture,
) -> None:
    app = _fill(_app())
    assert any(x.proto.label == LABEL for x in app.get("download_button"))
    with (
        patch(
            VIEW + "build_voltage_drop_pdf",
            side_effect=RuntimeError("SENTINELA /segredo/token-ficticio"),
        ),
        caplog.at_level(logging.ERROR),
    ):
        app = app.run(timeout=30)
    assert not app.exception
    assert not any(x.proto.label == LABEL for x in app.get("download_button"))
    assert any(
        x.proto.label == "Baixar queda de tensão dos trechos CSV"
        for x in app.get("download_button")
    )
    message = safe_unexpected_error_message(
        PresentationOperation.EXPORT_VOLTAGE_DROP_PDF
    )
    assert any(x.value == message for x in app.error)
    assert "SENTINELA" not in caplog.text
    assert "details_suppressed=true" in caplog.text
    assert not app.run(timeout=30).exception
    assert any(x.proto.label == LABEL for x in app.get("download_button"))


def test_infrastructure_has_no_dependency_on_presentation_or_engine_calculations() -> (
    None
):
    root = Path(__file__).resolve().parents[3]
    for name in ("voltage_drop_document.py", "voltage_drop_pdf.py"):
        tree = ast.parse(
            (root / "src/eletrocopilot/infrastructure/reports" / name).read_text()
        )
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                assert not (node.module or "").startswith(
                    ("eletrocopilot.presentation", "eletrocopilot.engineering")
                )


def test_optional_ledger_metadata_is_not_lost_in_pdf() -> None:
    evaluation = _evaluation()
    outcome = next(x for x in evaluation.circuitos if x.resultado is not None)
    assert outcome.resultado is not None
    estimate = outcome.resultado
    first = estimate.ledger.passos[0]
    assert first.formula is not None
    assert first.resultado is not None
    rule = AppliedRule("TESTE", "Fonte fictícia")
    step = replace(
        first,
        formula=replace(
            first.formula, variaveis=("VAR_SENTINELA",), descricao="DESC_FORMULA"
        ),
        entradas=(replace(first.entradas[0], descricao="DESC_ENTRADA"),),
        resultado=replace(first.resultado, descricao="DESC_RESULTADO"),
        regras_aplicadas=(
            replace(
                rule,
                codigo="COD_SENTINELA",
                titulo="TIT_SENTINELA",
                versao="VER_SENTINELA",
                edicao_fonte="ED_SENTINELA",
                justificativa="JUST_SENTINELA",
            ),
        ),
        observacoes="OBS_SENTINELA",
    )
    outcome = replace(
        outcome,
        resultado=replace(estimate, ledger=replace(estimate.ledger, passos=(step,))),
    )
    text = _pdf_text(
        build_voltage_drop_pdf(
            build_voltage_drop_document(
                "Metadados", replace(evaluation, circuitos=(outcome,))
            )
        )
    )
    for token in [
        "VAR_SENTINELA",
        "DESC_FORMULA",
        "DESC_ENTRADA",
        "DESC_RESULTADO",
        "COD_SENTINELA",
        "TIT_SENTINELA",
        "VER_SENTINELA",
        "ED_SENTINELA",
        "JUST_SENTINELA",
        "OBS_SENTINELA",
    ]:
        assert token in text
    assert str(step.id) not in text
    assert step.criado_em.isoformat() not in text


def test_zero_x_justification_and_negative_temperature_are_plain_numbers() -> None:
    flow, plan, route, settings = _context()
    settings = replace(
        settings,
        parametros=replace(
            settings.parametros,
            reatancia_ohm_km=D("0"),
            temperatura_condutor_c=D("-10"),
            justificativa_reatancia_zero="Parcela desprezada no exemplo",
        ),
    )
    document = build_voltage_drop_document(
        "Zero X", evaluate_streamlit_voltage_drop(flow, plan, (route,), (settings,))
    )
    fields = dict(
        next(c for c in document.circuits if c.effective_inputs).effective_inputs
    )
    assert fields["Temperatura do condutor (°C)"] == "-10"
    assert fields["X por condutor (Ω/km)"] == "0"
    text = _pdf_text(build_voltage_drop_pdf(document))
    assert "Parcela desprezada no exemplo" in text
    assert "'-10" not in text


def test_unsaved_form_draft_does_not_change_pdf_content_or_input_json() -> None:
    from eletrocopilot.presentation.streamlit.app import _json_replacement_context
    from eletrocopilot.presentation.streamlit.json_local import (
        export_streamlit_project_to_json,
    )

    app = _fill(_app())

    def snapshot() -> str:
        with patch(
            "eletrocopilot.presentation.streamlit.app.st.session_state",
            app.session_state,
        ):
            context = _json_replacement_context()
            return export_streamlit_project_to_json(
                context.project, plano_ligacoes_circuitos=context.plan
            )

    storage = MemoryMediaFileStorage("/mock/media")
    with patch(
        "streamlit.testing.v1.app_test.MemoryMediaFileStorage", return_value=storage
    ):
        app = app.run(timeout=30)
        button = next(
            x.proto for x in app.get("download_button") if x.proto.label == LABEL
        )
        before_text = _pdf_text(
            storage.get_file(PurePosixPath(button.url).name).content
        )
        before_json = snapshot()
        field = next(
            x for x in app.text_input if x.label == "Resistência por condutor R (Ω/km)"
        )
        app = field.set_value("299").run(timeout=30)
        button = next(
            x.proto for x in app.get("download_button") if x.proto.label == LABEL
        )
        after_text = _pdf_text(storage.get_file(PurePosixPath(button.url).name).content)
    assert before_text == after_text
    assert snapshot() == before_json
