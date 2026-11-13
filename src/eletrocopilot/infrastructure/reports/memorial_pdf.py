"""Render the existing preliminary memorial as an in-memory A4 PDF."""

from __future__ import annotations

from html import escape
from io import BytesIO
from pathlib import Path
from xml.etree import ElementTree as ET

import reportlab
from markdown import markdown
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

_ACCENT = colors.HexColor("#005E63")
_INK = colors.HexColor("#17273A")
_MUTED = colors.HexColor("#455B70")
_LINE = colors.HexColor("#C6D5DE")
_STRIPE = colors.HexColor("#EFF5F7")
_MARGIN = 42
_WIDTH = A4[0] - 2 * _MARGIN - 12

# Use fonts shipped by ReportLab so hosted and local exports use the same glyphs.
_FONT_DIRECTORY = Path(reportlab.__file__).resolve().parent / "fonts"
for _name, _file in (
    ("Vera", "Vera.ttf"),
    ("VeraBold", "VeraBd.ttf"),
    ("VeraItalic", "VeraIt.ttf"),
    ("VeraBoldItalic", "VeraBI.ttf"),
):
    pdfmetrics.registerFont(TTFont(_name, str(_FONT_DIRECTORY / _file)))
pdfmetrics.registerFontFamily(
    "Vera",
    normal="Vera",
    bold="VeraBold",
    italic="VeraItalic",
    boldItalic="VeraBoldItalic",
)


def build_memorial_pdf(memorial_markdown: str) -> bytes:
    """Lay out the generated memorial without calculating or importing project data."""
    document = ET.fromstring(
        "<root>" + markdown(memorial_markdown, extensions=["tables"]) + "</root>"
    )
    body = ParagraphStyle(
        "body", fontName="Vera", fontSize=9, leading=14, spaceAfter=5, textColor=_INK
    )
    headings = {
        "h1": ParagraphStyle(
            "title",
            parent=body,
            fontName="VeraBold",
            fontSize=25,
            leading=30,
            spaceAfter=14,
            keepWithNext=True,
        ),
        "h2": ParagraphStyle(
            "section",
            parent=body,
            fontName="VeraBold",
            fontSize=14,
            leading=20,
            spaceBefore=12,
            spaceAfter=6,
            textColor=_ACCENT,
            keepWithNext=True,
        ),
        "h3": ParagraphStyle(
            "subsection",
            parent=body,
            fontName="VeraBold",
            fontSize=10.5,
            leading=15,
            spaceBefore=8,
            spaceAfter=5,
            keepWithNext=True,
        ),
    }
    story: list[Flowable] = []
    for element in document:
        if element.tag in headings:
            text = _inline_text(element)
            if element.tag == "h2" and text.startswith("Apêndice B"):
                story.append(PageBreak())
            story.append(Paragraph(text, headings[element.tag]))
        elif element.tag == "p":
            story.append(Paragraph(_inline_text(element), body))
        elif element.tag == "table":
            story.extend((_build_table(element, body), Spacer(1, 8)))
        elif element.tag in {"ul", "ol"}:
            _append_list(story, element, body)
        else:
            raise ValueError("Estrutura inesperada no memorial Markdown.")

    output = BytesIO()
    pdf = SimpleDocTemplate(
        output,
        pagesize=A4,
        leftMargin=_MARGIN,
        rightMargin=_MARGIN,
        topMargin=53,
        bottomMargin=49,
        title="EletroCopilot | Memorial preliminar",
        author="EletroCopilot",
    )
    pdf.build(story, onFirstPage=_draw_page_frame, onLaterPages=_draw_page_frame)
    return output.getvalue()


def _inline_text(element: ET.Element) -> str:
    parts = [escape(element.text or "")]
    for child in element:
        if child.tag not in {"ol", "ul"}:
            # Keep markup from project names, links and images out of ReportLab.
            tag = {"strong": "b", "em": "i"}.get(child.tag)
            text = _inline_text(child)
            parts.append(f"<{tag}>{text}</{tag}>" if tag else text)
        parts.append(escape(child.tail or ""))
    return "".join(parts).strip()


def _build_table(element: ET.Element, body: ParagraphStyle) -> LongTable:
    rows = [
        [_inline_text(cell) for cell in row]
        for row in element.findall("./thead/tr") + element.findall("./tbody/tr")
    ]
    count = len(rows[0])
    weights = [
        max(7, min(32, max(len(row[index]) for row in rows))) for index in range(count)
    ]
    widths = [35 + (_WIDTH - 35 * count) * weight / sum(weights) for weight in weights]
    cell = ParagraphStyle("cell", parent=body, fontSize=7.5, leading=10.3, spaceAfter=0)
    header = ParagraphStyle(
        "header", parent=cell, fontName="VeraBold", textColor=colors.white
    )
    table = LongTable(
        [
            [Paragraph(text, header if index == 0 else cell) for text in row]
            for index, row in enumerate(rows)
        ],
        colWidths=widths,
        repeatRows=1,
        splitInRow=1,
        hAlign="LEFT",
    )
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), _ACCENT),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, _STRIPE]),
                ("LINEBELOW", (0, -1), (-1, -1), 0.5, _LINE),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    return table


def _append_list(
    story: list[Flowable], element: ET.Element, body: ParagraphStyle, depth: int = 0
) -> None:
    style = ParagraphStyle(
        "list",
        parent=body,
        leftIndent=12 + depth * 12,
        bulletIndent=depth * 12,
        bulletFontName="Vera",
        bulletFontSize=8,
    )
    for index, item in enumerate(element, 1):
        text = _inline_text(item)
        if text:
            bullet = f"{index}." if element.tag == "ol" else "•"
            story.append(Paragraph(text, style, bulletText=bullet))
        for child in item:
            if child.tag in {"ul", "ol"}:
                _append_list(story, child, body, depth + 1)


def _draw_page_frame(canvas: Canvas, document: SimpleDocTemplate) -> None:
    width, height = A4
    canvas.saveState()
    canvas.setStrokeColor(_LINE)
    canvas.line(_MARGIN, height - 41, width - _MARGIN, height - 41)
    canvas.line(_MARGIN, 41, width - _MARGIN, 41)
    canvas.setFillColor(_ACCENT)
    canvas.setFont("VeraBold", 9)
    canvas.drawString(_MARGIN, height - 32, "EletroCopilot")
    canvas.setFillColor(_MUTED)
    canvas.setFont("Vera", 8)
    canvas.drawRightString(width - _MARGIN, height - 32, "MEMORIAL PRELIMINAR")
    canvas.drawString(_MARGIN, 27, "Uso acadêmico - requer validação profissional")
    canvas.drawRightString(width - _MARGIN, 27, f"Página {document.page}")
    canvas.restoreState()
