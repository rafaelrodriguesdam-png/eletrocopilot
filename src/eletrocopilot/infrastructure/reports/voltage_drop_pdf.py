"""Plain-text, in-memory PDF rendering of a ready voltage-drop document."""

from __future__ import annotations

from html import escape
from io import BytesIO
from pathlib import Path

import reportlab
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import (
    Flowable,
    LongTable,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    TableStyle,
)

from eletrocopilot.infrastructure.reports.voltage_drop_document import (
    VOLTAGE_DROP_PDF_NOTICE,
    VoltageDropDocument,
)

_FONT_DIRECTORY = Path(reportlab.__file__).resolve().parent / "fonts"
for _name, _file in (("VDVera", "Vera.ttf"), ("VDVeraBold", "VeraBd.ttf")):
    pdfmetrics.registerFont(TTFont(_name, str(_FONT_DIRECTORY / _file)))

pdfmetrics.registerFont(
    TTFont("VDPhi", str(Path(__file__).resolve().parent / "fonts/DejaVuSans-Phi.ttf"))
)

_INK = colors.HexColor("#17273A")
_ACCENT = colors.HexColor("#005E63")
_WIDTH = A4[0] - 84


def build_voltage_drop_pdf(document: VoltageDropDocument) -> bytes:
    """Render plain fields. No project, engine, UI, network or expression evaluation."""
    body = ParagraphStyle(
        "vd_body",
        fontName="VDVera",
        fontSize=9,
        leading=13,
        textColor=_INK,
        spaceAfter=5,
        splitLongWords=True,
    )
    heading = ParagraphStyle(
        "vd_heading",
        parent=body,
        fontName="VDVeraBold",
        fontSize=14,
        leading=19,
        textColor=_ACCENT,
        spaceBefore=12,
        spaceAfter=8,
        keepWithNext=True,
    )
    title = ParagraphStyle(
        "vd_title",
        parent=heading,
        fontSize=22,
        leading=27,
    )
    subheading = ParagraphStyle(
        "vd_subheading",
        parent=heading,
        fontSize=11,
        leading=15,
    )

    def paragraph(text: str, style: ParagraphStyle = body) -> Paragraph:
        # Only our <br/> is markup. User-provided HTML/Markdown remains literal.
        safe = escape(text).replace("\n", "<br/>")
        # Vera lacks phi; embed a licensed glyph instead of relying on reader fonts.
        safe = safe.replace("φ", '<font name="VDPhi">φ</font>')
        return Paragraph(safe, style)

    def table(fields: tuple[tuple[str, str], ...]) -> LongTable:
        cell = ParagraphStyle("vd_cell", parent=body, spaceAfter=0)
        rows = [[paragraph("Campo", cell), paragraph("Valor", cell)]]
        rows.extend(
            [paragraph(label, cell), paragraph(value, cell)] for label, value in fields
        )
        result = LongTable(
            rows,
            colWidths=[170, _WIDTH - 170],
            repeatRows=1,
            splitByRow=1,
            splitInRow=1,
            hAlign="LEFT",
        )
        result.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E0EFEE")),
                    (
                        "ROWBACKGROUNDS",
                        (0, 1),
                        (-1, -1),
                        [colors.white, colors.HexColor("#F3F6F8")],
                    ),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LINEBELOW", (0, 0), (-1, 0), 0.6, _ACCENT),
                    ("LEFTPADDING", (0, 0), (-1, -1), 7),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                    ("TOPPADDING", (0, 0), (-1, -1), 3),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                ]
            )
        )
        return result

    story: list[Flowable] = [
        paragraph("Memorial de queda de tensão por trecho", title),
        paragraph("Projeto: " + document.project_name),
        paragraph(VOLTAGE_DROP_PDF_NOTICE),
        paragraph("Hipóteses e limites", heading),
        paragraph(
            "Somente 1F+N ou 2F sem neutro, dois condutores iguais, sem "
            "paralelismo, carga equivalente concentrada no fim do percurso de ida "
            "e regime senoidal atrasado ou em fase. R e X correspondem às "
            "condições declaradas. Os dados de cabo são referências para os "
            "parâmetros, sem seleção ou dimensionamento aprovado."
        ),
        paragraph("Resumo dos circuitos atuais", heading),
    ]
    for circuit in document.circuits:
        story.extend(
            [
                paragraph(circuit.identifier, subheading),
                table(circuit.summary),
                Spacer(1, 7),
            ]
        )
    if not document.circuits:
        story.append(paragraph("Nenhum circuito atual."))
    for circuit in document.circuits:
        if not circuit.effective_inputs:
            continue
        story.extend(
            [
                PageBreak(),
                paragraph("Memória do trecho: " + circuit.identifier, heading),
                table(circuit.summary),
                Spacer(1, 10),
                paragraph("Entradas efetivas e referências", subheading),
                table(circuit.effective_inputs),
            ]
        )
        for step in circuit.steps:
            story.extend([paragraph(step.title, subheading), table(step.fields)])
    if document.orphan_identifiers:
        story.append(paragraph("Parâmetros de circuitos ausentes", heading))
        for identifier in document.orphan_identifiers:
            story.append(paragraph(identifier))
        story.append(
            paragraph(
                "Requer revisão: circuitos fora da divisão atual; "
                "parâmetros não aplicados."
            )
        )
    story.extend(
        [
            paragraph("Limitações e referências", heading),
            paragraph(VOLTAGE_DROP_PDF_NOTICE),
            paragraph(
                "As fontes e revisões aplicadas estão registradas nas memórias "
                "disponíveis. "
                "Sem estimativa não há memória calculada. "
                "Trifásico, harmônicos, neutro "
                "compartilhado, cargas distribuídas, condutores diferentes, proteções "
                "e queda a montante permanecem fora deste documento. A ausência de "
                "queda a montante não significa zero."
            ),
        ]
    )
    output = BytesIO()
    pdf = SimpleDocTemplate(
        output,
        pagesize=A4,
        leftMargin=42,
        rightMargin=42,
        topMargin=51,
        bottomMargin=58,
        title="EletroCopilot | Queda de tensão por trecho",
        author="EletroCopilot",
    )
    pdf.build(story, onFirstPage=_frame, onLaterPages=_frame)
    return output.getvalue()


def _frame(canvas: Canvas, document: SimpleDocTemplate) -> None:
    canvas.saveState()
    canvas.setFont("VDVeraBold", 8)
    canvas.setFillColor(_ACCENT)
    canvas.drawString(42, A4[1] - 31, "EletroCopilot | Memorial acadêmico de queda")
    canvas.setFont("VDVera", 7)
    canvas.drawString(
        42, 34, "Somente o trecho; sem conformidade NBR 5410 ou cabo final."
    )
    canvas.drawRightString(A4[0] - 42, 21, f"Página {document.page}")
    canvas.restoreState()
