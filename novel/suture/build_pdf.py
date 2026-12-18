#!/usr/bin/env python3
"""Build the print-formatted PDF for Suture.

Requires ReportLab (tested with Python 3.11 / reportlab 4.x):
    python -m pip install reportlab
    python novel/suture/build_pdf.py
"""
from __future__ import annotations

import re
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import inch
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    PageBreak,
    PageTemplate,
    NextPageTemplate,
    Paragraph,
    Spacer,
)

ROOT = Path(__file__).resolve().parent
CHAPTERS = ROOT / "chapters"
OUTPUT = ROOT / "Suture.pdf"
PAGE_SIZE = (6 * inch, 9 * inch)


def register_fonts() -> tuple[str, str, str]:
    candidates = [
        Path("/usr/share/fonts/truetype/dejavu"),
        Path("/usr/share/fonts/dejavu"),
        Path("/Library/Fonts"),
    ]
    for folder in candidates:
        regular = folder / "DejaVuSerif.ttf"
        bold = folder / "DejaVuSerif-Bold.ttf"
        italic = folder / "DejaVuSerif-Italic.ttf"
        bold_italic = folder / "DejaVuSerif-BoldItalic.ttf"
        if all(p.exists() for p in (regular, bold, italic, bold_italic)):
            pdfmetrics.registerFont(TTFont("SutureSerif", str(regular)))
            pdfmetrics.registerFont(TTFont("SutureSerif-Bold", str(bold)))
            pdfmetrics.registerFont(TTFont("SutureSerif-Italic", str(italic)))
            pdfmetrics.registerFont(TTFont("SutureSerif-BoldItalic", str(bold_italic)))
            pdfmetrics.registerFontFamily(
                "SutureSerif", normal="SutureSerif", bold="SutureSerif-Bold",
                italic="SutureSerif-Italic", boldItalic="SutureSerif-BoldItalic",
            )
            return "SutureSerif", "SutureSerif-Bold", "SutureSerif-Italic"
    # ReportLab's built-in Times family is the portable fallback.
    return "Times-Roman", "Times-Bold", "Times-Italic"


REGULAR, BOLD, ITALIC = register_fonts()


def markup(text: str) -> str:
    """Escape prose and convert the small Markdown emphasis subset to XML tags."""
    chunks = re.split(r"(\*\*.+?\*\*|(?<!\*)\*[^*]+?\*(?!\*))", text)
    out = []
    for chunk in chunks:
        if chunk.startswith("**") and chunk.endswith("**"):
            out.append(f"<b>{escape(chunk[2:-2])}</b>")
        elif chunk.startswith("*") and chunk.endswith("*"):
            out.append(f"<i>{escape(chunk[1:-1])}</i>")
        else:
            out.append(escape(chunk))
    return "".join(out)


def body_story(styles: dict[str, ParagraphStyle]) -> list:
    story = []
    for path in sorted(CHAPTERS.glob("chapter-*.md")):
        raw = path.read_text(encoding="utf-8").strip()
        paragraphs = re.split(r"\n\s*\n", raw)
        for index, raw_paragraph in enumerate(paragraphs):
            text = raw_paragraph.strip()
            if not text:
                continue
            heading = re.match(r"^#\s+(.+)$", text)
            if heading:
                story.append(Paragraph(markup(heading.group(1)), styles["chapter"]))
                continue
            if re.fullmatch(r"(?:-{3,}|\*\s*\*\s*\*)", text):
                story.append(Spacer(1, 5))
                story.append(Paragraph("✦   ✦   ✦", styles["scene"]))
                story.append(Spacer(1, 5))
                continue
            # Preserve paragraph breaks while allowing prose lines to reflow.
            joined = " ".join(line.strip() for line in text.splitlines())
            style = styles["first"] if index == 1 else styles["body"]
            story.append(Paragraph(markup(joined), style))
    return story


class SutureDocTemplate(BaseDocTemplate):
    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph) and flowable.style.name == "ChapterHeading":
            title = flowable.getPlainText()
            match = re.match(r"Chapter\s+(\d+)", title)
            if match:
                key = f"chapter-{int(match.group(1)):02d}"
                self.canv.bookmarkPage(key)
                self.canv.addOutlineEntry(title, key, 0, False)


def on_body_page(canvas, doc):
    canvas.saveState()
    width, height = PAGE_SIZE
    canvas.setStrokeColor(colors.HexColor("#b8aa91"))
    canvas.setLineWidth(0.45)
    canvas.line(0.72 * inch, height - 0.52 * inch, width - 0.72 * inch, height - 0.52 * inch)
    canvas.setFont(REGULAR, 8)
    canvas.setFillColor(colors.HexColor("#5c5349"))
    if doc.page % 2:
        canvas.drawString(0.73 * inch, height - 0.42 * inch, "SUTURE")
        canvas.drawRightString(width - 0.73 * inch, height - 0.42 * inch, "A NOVEL")
    else:
        canvas.drawString(0.73 * inch, height - 0.42 * inch, "A NOVEL")
        canvas.drawRightString(width - 0.73 * inch, height - 0.42 * inch, "SUTURE")
    canvas.setStrokeColor(colors.HexColor("#b8aa91"))
    canvas.line(0.72 * inch, 0.53 * inch, width - 0.72 * inch, 0.53 * inch)
    canvas.setFont(REGULAR, 9)
    canvas.drawCentredString(width / 2, 0.32 * inch, str(doc.page))
    canvas.restoreState()


def on_cover_page(canvas, doc):
    canvas.saveState()
    width, height = PAGE_SIZE
    canvas.setStrokeColor(colors.HexColor("#8d7258"))
    canvas.setLineWidth(1)
    canvas.rect(0.42 * inch, 0.42 * inch, width - 0.84 * inch, height - 0.84 * inch)
    canvas.setStrokeColor(colors.HexColor("#d0c1aa"))
    canvas.setLineWidth(0.5)
    canvas.rect(0.52 * inch, 0.52 * inch, width - 1.04 * inch, height - 1.04 * inch)
    canvas.restoreState()


def build():
    base = getSampleStyleSheet()
    styles = {
        "cover_title": ParagraphStyle(
            "CoverTitle", parent=base["Title"], fontName=BOLD, fontSize=34,
            leading=40, alignment=TA_CENTER, textColor=colors.HexColor("#332a24"),
            spaceAfter=20,
        ),
        "cover_subtitle": ParagraphStyle(
            "CoverSubtitle", parent=base["Normal"], fontName=ITALIC,
            fontSize=14, leading=20, alignment=TA_CENTER,
            textColor=colors.HexColor("#625346"),
        ),
        "cover_meta": ParagraphStyle(
            "CoverMeta", parent=base["Normal"], fontName=REGULAR,
            fontSize=9, leading=14, alignment=TA_CENTER,
            textColor=colors.HexColor("#6c6259"),
        ),
        "front_heading": ParagraphStyle(
            "FrontHeading", parent=base["Heading1"], fontName=BOLD,
            fontSize=20, leading=26, alignment=TA_CENTER,
            textColor=colors.HexColor("#332a24"), spaceAfter=20,
        ),
        "toc": ParagraphStyle(
            "TOC", parent=base["Normal"], fontName=REGULAR,
            fontSize=10, leading=16, leftIndent=8, firstLineIndent=0,
            textColor=colors.HexColor("#332a24"),
        ),
        "chapter": ParagraphStyle(
            "ChapterHeading", parent=base["Heading1"], fontName=BOLD,
            fontSize=20, leading=26, alignment=TA_CENTER,
            textColor=colors.HexColor("#332a24"), spaceBefore=0,
            spaceAfter=28, keepWithNext=True, pageBreakBefore=True,
        ),
        "body": ParagraphStyle(
            "BodyTextBook", parent=base["BodyText"], fontName=REGULAR,
            fontSize=10.25, leading=15.1, alignment=TA_JUSTIFY,
            firstLineIndent=17, spaceAfter=5.5, textColor=colors.HexColor("#211e1b"),
            allowWidows=0, allowOrphans=0,
        ),
        "first": ParagraphStyle(
            "FirstParagraph", parent=base["BodyText"], fontName=REGULAR,
            fontSize=10.25, leading=15.1, alignment=TA_JUSTIFY,
            firstLineIndent=0, spaceAfter=5.5, textColor=colors.HexColor("#211e1b"),
            allowWidows=0, allowOrphans=0,
        ),
        "scene": ParagraphStyle(
            "SceneBreak", parent=base["Normal"], fontName=REGULAR,
            fontSize=9, leading=14, alignment=TA_CENTER,
            textColor=colors.HexColor("#8d7258"), spaceBefore=4, spaceAfter=4,
        ),
    }

    doc = SutureDocTemplate(
        str(OUTPUT), pagesize=PAGE_SIZE, title="Suture",
        subject="Historical fiction set in occupied Warsaw, 1943–1946",
        author="", leftMargin=0.78 * inch, rightMargin=0.72 * inch,
        topMargin=0.78 * inch, bottomMargin=0.76 * inch,
    )
    frame = Frame(
        doc.leftMargin, doc.bottomMargin, doc.width, doc.height,
        id="normal", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0,
    )
    doc.addPageTemplates([
        PageTemplate(id="Cover", frames=[frame], onPage=on_cover_page),
        PageTemplate(id="Body", frames=[frame], onPage=on_body_page),
    ])

    story = [
        Spacer(1, 1.7 * inch),
        Paragraph("SUTURE", styles["cover_title"]),
        Paragraph("A Novel", styles["cover_subtitle"]),
        Spacer(1, 0.32 * inch),
        Paragraph("WARSAW · 1943–1946", styles["cover_meta"]),
        Spacer(1, 0.12 * inch),
        Paragraph("Twenty Chapters", styles["cover_meta"]),
        Spacer(1, 2.0 * inch),
        Paragraph("A story of memory, medicine, complicity, and the cost of mercy.", styles["cover_meta"]),
        NextPageTemplate("Body"),
        PageBreak(),
        Paragraph("Contents", styles["front_heading"]),
    ]
    for path in sorted(CHAPTERS.glob("chapter-*.md")):
        first_line = path.read_text(encoding="utf-8").splitlines()[0]
        heading = re.sub(r"^#\s+", "", first_line).strip()
        number = int(re.search(r"chapter-(\d+)", path.stem).group(1))
        story.append(Paragraph(
            f'<link href="#chapter-{number:02d}">{markup(heading)}</link>',
            styles["toc"],
        ))
    story.extend(body_story(styles))
    doc.multiBuild(story)
    print(f"Wrote {OUTPUT} ({OUTPUT.stat().st_size:,} bytes)")


if __name__ == "__main__":
    build()
