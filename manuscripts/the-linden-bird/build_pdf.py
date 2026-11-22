#!/usr/bin/env python3
"""Typeset The-Linden-Bird.md into a print-ready PDF.

Requires: fpdf2, and the DejaVu Serif family (regular / bold / italic / bold-italic).
Fonts are looked up in the usual system locations and in matplotlib's bundled fonts.

Usage:  python3 build_pdf.py
Output: The-Linden-Bird.pdf
"""
from __future__ import annotations

import re
from pathlib import Path

from fpdf import FPDF
from fpdf.enums import XPos, YPos

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "The-Linden-Bird.md"
OUT = ROOT / "The-Linden-Bird.pdf"

TITLE = "The Linden Bird"
SUBTITLE = "A Novella of Warsaw, 1958"
RUNNING = "THE LINDEN BIRD"

PAGE_W, PAGE_H = 152.4, 228.6  # mm — 6 x 9 in
ML = MR = 20.5
MT = 20.0
MB = 22.0
BODY = 10.3
LEAD = 5.45  # mm

INK = (18, 18, 18)
GREY = (110, 110, 110)
DOT = "·   ·   ·"


# ---------------------------------------------------------------- fonts
def find_fonts() -> dict[str, Path]:
    names = {
        "": "DejaVuSerif.ttf",
        "B": "DejaVuSerif-Bold.ttf",
        "I": "DejaVuSerif-Italic.ttf",
        "BI": "DejaVuSerif-BoldItalic.ttf",
    }
    dirs = [Path("/usr/share/fonts/truetype/dejavu"),
            Path("/usr/local/share/fonts/truetype/dejavu"),
            ROOT / "fonts"]
    try:
        import matplotlib

        dirs.append(Path(matplotlib.get_data_path()) / "fonts" / "ttf")
    except Exception:
        pass

    found: dict[str, Path] = {}
    for style, name in names.items():
        for d in dirs:
            p = d / name
            if p.exists():
                found[style] = p
                break
        else:
            raise SystemExit(f"font not found: {name}")
    return found


# ---------------------------------------------------------------- text
def smart(t: str) -> str:
    """Curly quotes and apostrophes."""
    out: list[str] = []
    for i, ch in enumerate(t):
        prev = t[i - 1] if i else " "
        nxt = t[i + 1] if i + 1 < len(t) else " "
        if ch == '"':
            out.append("“" if prev in " \t([—–-\n" or i == 0 else "”")
        elif ch == "'":
            if prev.isalpha() and nxt.isalpha():
                out.append("’")
            elif prev in " \t([—–-\n" and nxt.isalpha():
                out.append("‘")
            elif prev.isalpha() or prev in ".,!?":
                out.append("’")
            else:
                out.append("'")
        else:
            out.append(ch)
    return "".join(out)


def md_inline(t: str) -> str:
    """Convert *italics* / **bold** to fpdf2 markdown."""
    t = re.sub(r"\*\*(.+?)\*\*", lambda m: "\x00" + m.group(1) + "\x01", t)
    t = re.sub(r"\*(.+?)\*", r"__\1__", t)
    return t.replace("\x00", "**").replace("\x01", "**")


def plain(t: str) -> str:
    return t.replace("*", "").strip()


# ---------------------------------------------------------------- document
class Book(FPDF):
    def __init__(self, fonts: dict[str, Path]) -> None:
        super().__init__(orientation="P", unit="mm", format=(PAGE_W, PAGE_H))
        for style, path in fonts.items():
            self.add_font("Serif", style, str(path))
        self.set_margins(ML, MT, MR)
        self.set_auto_page_break(True, MB)
        self.page_meta: dict[int, tuple[bool, bool]] = {}
        self._pending: tuple[bool, bool] = (False, False)
        self.set_title(TITLE)
        self.set_subject(SUBTITLE)
        self.set_author("NovelOS")
        self.set_creator("NovelOS / build_pdf.py")

    def new_page(self, heading: bool = False, number: bool = False) -> None:
        self._pending = (heading, number)
        self.add_page()

    # running head
    def header(self) -> None:
        head, number = self._pending
        self.page_meta[self.page_no()] = (head, number)
        if not head:
            self.set_y(MT)
            return
        self.set_font("Serif", "", 7.0)
        self.set_text_color(*GREY)
        self.set_char_spacing(1.1)
        self.set_y(10.5)
        self.cell(0, 4, RUNNING, align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.set_char_spacing(0)
        self.set_text_color(*INK)
        self.set_y(MT)

    def footer(self) -> None:
        if not self.page_meta.get(self.page_no(), (False, False))[1]:
            return
        self.set_y(-13)
        self.set_font("Serif", "", 8.2)
        self.set_text_color(*GREY)
        self.cell(0, 5, str(self.page_no()), align="C")
        self.set_text_color(*INK)

    # helpers
    def rule(self, width: float = 24.0, gap: float = 3.4) -> None:
        y = self.get_y() + gap
        self.set_draw_color(*GREY)
        self.set_line_width(0.2)
        self.line((PAGE_W - width) / 2, y, (PAGE_W + width) / 2, y)
        self.set_y(y + gap)

    def spaced(self, text: str, size: float, track: float, y: float | None = None) -> None:
        if y is not None:
            self.set_y(y)
        self.set_font("Serif", "", size)
        self.set_char_spacing(track)
        self.cell(0, size * 0.46, text, align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.set_char_spacing(0)

    def para(self, text: str, indent: bool = True) -> None:
        text = smart(text)
        text = md_inline(text)
        if indent:
            text = "\u2003\u2003" + text
        self.set_font("Serif", "", BODY)
        self.multi_cell(0, LEAD, text, align="J", markdown=True,
                        new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.ln(1.1)

    def scene_break(self) -> None:
        self.ln(3.0)
        self.set_font("Serif", "", 8.6)
        self.set_text_color(*GREY)
        self.cell(0, 5, DOT, align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.set_text_color(*INK)
        self.ln(3.6)


# ---------------------------------------------------------------- blocks
def parse(md: str) -> list[tuple[str, str]]:
    blocks: list[tuple[str, str]] = []
    for raw in re.split(r"\n\s*\n", md.strip()):
        b = raw.strip("\n").rstrip()
        if not b.strip():
            continue
        if b.strip() == "---":
            kind = "break"
        elif b.startswith("### "):
            kind = "subtitle"
        elif b.startswith("## "):
            kind = "h2"
        elif b.startswith("# "):
            kind = "h1"
        elif b.startswith(">"):
            kind = "quote"
        elif re.fullmatch(r"\*\*Part [^*]+\*\*", b.strip()):
            kind = "part"
        else:
            kind = "p"
        blocks.append((kind, b.strip()))

    # a scene break immediately before a heading is just a chapter divider
    out: list[tuple[str, str]] = []
    for i, (kind, text) in enumerate(blocks):
        if kind == "break":
            nxt = blocks[i + 1][0] if i + 1 < len(blocks) else None
            if nxt in ("h1", "h2", "part", None):
                continue
        out.append((kind, text))
    return out


def main() -> None:
    fonts = find_fonts()
    pdf = Book(fonts)
    pdf.alias_nb_pages()

    blocks = parse(SRC.read_text(encoding="utf-8"))

    # ---- title page
    pdf.new_page()
    pdf.set_y(52)
    pdf.set_font("Serif", "", 25.5)
    pdf.set_char_spacing(0.7)
    pdf.cell(0, 12, TITLE, align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_char_spacing(0)
    pdf.ln(3)
    pdf.rule(width=30)
    pdf.ln(2)
    pdf.set_font("Serif", "I", 11.5)
    pdf.cell(0, 7, SUBTITLE, align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    pdf.set_y(PAGE_H - 84)
    pdf.set_font("Serif", "I", 9.4)
    for line in ("Przeszłość — to dziś, tylko cokolwiek dalej.",
                 "The past is today, only a little further on."):
        pdf.cell(0, 5.0, line, align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(3)
    pdf.set_font("Serif", "", 8.4)
    pdf.set_text_color(*GREY)
    pdf.cell(0, 4.6, "— CYPRIAN KAMIL NORWID", align="C",
             new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_text_color(*INK)

    # ---- body
    first_para = True
    expect_title = False
    skipped_title = False
    started = False

    for kind, text in blocks:
        if kind == "h1" and text == "# " + TITLE:
            skipped_title = True
            continue

        if kind == "subtitle" or (kind == "quote" and skipped_title):
            continue  # already set on the title page

        if kind == "part":
            label = plain(text.strip("*"))
            head, _, tail = label.partition("—")
            started = True
            pdf.new_page(heading=False, number=False)
            pdf.start_section(label, level=0)
            pdf._pending = (True, True)
            pdf.spaced(head.strip().upper(), 8.8, 2.6, y=PAGE_H / 2 - 14)
            pdf.ln(3)
            pdf.set_font("Serif", "I", 13.5)
            pdf.cell(0, 7, tail.strip(), align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
            continue

        if kind == "h1":  # chapter
            label = plain(text[2:])  # "Chapter One"
            started = True
            pdf.new_page(heading=False, number=True)
            current = label
            pdf.spaced(label.upper(), 8.6, 2.4, y=MT + 24)
            pdf.ln(2)
            pdf.rule(width=18, gap=2.2)
            pdf.ln(1.5)
            expect_title = True
            first_para = True
            pdf._pending = (True, True)   # heads resume on later pages
            continue

        if kind == "h2":
            title = plain(text[3:])
            if expect_title:
                pdf.start_section(f"{current}: {title}", level=1)
                pdf.set_font("Serif", "I", 15.2)
                pdf.cell(0, 8.5, title, align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
                pdf.ln(5.0)
                expect_title = False
            else:  # a section of back matter
                pdf.new_page(heading=False, number=True)
                pdf.spaced("AFTERWORD", 8.6, 2.4, y=MT + 20)
                pdf.ln(2)
                pdf.rule(width=18, gap=2.2)
                pdf.ln(1.5)
                pdf.set_font("Serif", "I", 15.2)
                pdf.cell(0, 8.5, title, align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
                pdf.ln(5.0)
                pdf._pending = (True, True)
            first_para = True
            continue

        if kind == "break":
            if not started:
                continue
            pdf.scene_break()
            first_para = True
            continue

        if kind == "quote":
            lines = [plain(l.lstrip("> ").strip()) for l in text.split("\n")]
            pdf.set_font("Serif", "I", 9.6)
            for line in lines:
                if line:
                    pdf.multi_cell(0, 4.9, smart(line), align="C",
                                   new_x=XPos.LMARGIN, new_y=YPos.NEXT)
            pdf.ln(2)
            continue

        pdf.para(text, indent=not first_para)
        first_para = False

    pdf.output(str(OUT))
    print(f"wrote {OUT.name} — {pdf.page_no()} pages — {OUT.stat().st_size/1024:.0f} KB")


if __name__ == "__main__":
    main()
