#!/usr/bin/env python3
"""Build a minimal, valid EPUB 3 from the chapter markdown.

Usage:  python3 build_epub.py
Output: The-Linden-Bird.epub
"""
from __future__ import annotations

import html
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CHAPTERS = ROOT / "chapters"

TITLE = "The Linden Bird"
SUBTITLE = "A Novella of Warsaw, 1958"
AUTHOR = "Novel OS"
UUID = "urn:uuid:6f1c2a54-1958-4b1d-9a3e-000000000066"

CSS = """\
body { font-family: Georgia, "Times New Roman", serif; line-height: 1.55;
       margin: 0 5%; color: #1b1b1b; }
h1 { font-size: 1.5em; text-align: center; margin: 3em 0 0.2em; font-weight: normal;
     letter-spacing: 0.04em; }
h2 { font-size: 1.05em; text-align: center; font-style: italic; font-weight: normal;
     margin: 0 0 2.5em; color: #555; }
h3 { font-size: 1.1em; text-align: center; font-weight: normal; font-style: italic; }
p { text-indent: 1.4em; margin: 0 0 0.2em; text-align: justify; }
p.first, h1 + p, h2 + p, hr + p { text-indent: 0; }
blockquote { margin: 2em 12%; font-style: italic; }
blockquote p { text-indent: 0; text-align: center; }
hr { border: 0; text-align: center; margin: 1.6em 0; }
hr:after { content: "\\2022 \\2022 \\2022"; letter-spacing: 0.6em; color: #777; }
.part { text-align: center; font-variant: small-caps; letter-spacing: 0.18em;
        margin: 4em 0 3em; font-size: 1.05em; }
.title { text-align: center; margin-top: 22%; }
.title h1 { font-size: 2.2em; margin-bottom: 0.3em; }
.title p { text-indent: 0; text-align: center; font-style: italic; color: #444; }
"""


def inline(text: str) -> str:
    out = html.escape(text, quote=False)
    out = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", out)
    out = re.sub(r"\*(.+?)\*", r"<em>\1</em>", out)
    return out


def md_to_xhtml(md: str) -> str:
    blocks = [b.strip("\n") for b in re.split(r"\n\s*\n", md.strip()) if b.strip()]
    parts: list[str] = []
    for block in blocks:
        if block.startswith("### "):
            parts.append(f"<h3>{inline(block[4:])}</h3>")
        elif block.startswith("## "):
            parts.append(f"<h2>{inline(block[3:])}</h2>")
        elif block.startswith("# "):
            parts.append(f"<h1>{inline(block[2:])}</h1>")
        elif block.strip() == "---":
            parts.append("<hr/>")
        elif block.startswith(">"):
            lines = [inline(l.lstrip("> ").strip()) for l in block.split("\n")]
            inner = "".join(f"<p>{l}</p>" for l in lines if l)
            parts.append(f"<blockquote>{inner}</blockquote>")
        elif block.startswith("**Part"):
            parts.append(f'<p class="part">{inline(block.strip("*"))}</p>')
        else:
            parts.append(f"<p>{inline(block)}</p>")
    return "\n".join(parts)


PAGE = """<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xml:lang="en" lang="en">
<head>
  <meta charset="utf-8"/>
  <title>{title}</title>
  <link rel="stylesheet" type="text/css" href="style.css"/>
</head>
<body>
{body}
</body>
</html>
"""


def page(title: str, body: str) -> str:
    return PAGE.format(title=html.escape(title), body=body)


def main() -> None:
    files = sorted(CHAPTERS.glob("*.md"))
    docs: list[tuple[str, str, str]] = []  # (id, title, xhtml)

    front = (ROOT / "front-matter.md").read_text(encoding="utf-8")
    front_body = md_to_xhtml(front)
    front_body = front_body.replace("<h1>The Linden Bird</h1>", '<div class="title"><h1>The Linden Bird</h1>', 1)
    front_body = front_body.replace("<h3>A Novella of Warsaw, 1958</h3>", "<p>A Novella of Warsaw, 1958</p>", 1)
    front_body = front_body.replace("<hr/>\n<blockquote>", "<p>", 1) if False else front_body
    docs.append(("front", TITLE, page(TITLE, front_body.replace("</blockquote>", "</blockquote></div>", 1))))

    for i, path in enumerate(files, start=1):
        md = path.read_text(encoding="utf-8")
        first = re.search(r"^## (.+)$", md, re.M)
        label = first.group(1) if first else f"Chapter {i}"
        docs.append((f"ch{i:02d}", f"Chapter {i}: {label}", page(f"Chapter {i}", md_to_xhtml(md))))

    back = (ROOT / "back-matter.md").read_text(encoding="utf-8")
    docs.append(("back", "A note on history", page("A note on history", md_to_xhtml(back))))

    manifest = "\n".join(
        f'    <item id="{i}" href="{i}.xhtml" media-type="application/xhtml+xml"/>' for i, _, _ in docs
    )
    spine = "\n".join(f'    <itemref idref="{i}"/>' for i, _, _ in docs)
    nav_items = "\n".join(
        f'      <li><a href="{i}.xhtml">{html.escape(t)}</a></li>' for i, t, _ in docs
    )

    opf = f"""<?xml version="1.0" encoding="utf-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="bookid" xml:lang="en">
  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
    <dc:identifier id="bookid">{UUID}</dc:identifier>
    <dc:title>{TITLE}</dc:title>
    <dc:creator>{AUTHOR}</dc:creator>
    <dc:language>en</dc:language>
    <dc:description>A novella of Warsaw, 1958.</dc:description>
    <meta property="dcterms:modified">2026-11-22T00:00:00Z</meta>
  </metadata>
  <manifest>
    <item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>
    <item id="css" href="style.css" media-type="text/css"/>
{manifest}
  </manifest>
  <spine>
{spine}
  </spine>
</package>
"""

    nav = f"""<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="en" lang="en">
<head><meta charset="utf-8"/><title>Contents</title>
<link rel="stylesheet" type="text/css" href="style.css"/></head>
<body>
  <nav epub:type="toc" id="toc">
    <h1>Contents</h1>
    <ol>
{nav_items}
    </ol>
  </nav>
</body>
</html>
"""

    container = """<?xml version="1.0" encoding="utf-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
  <rootfiles>
    <rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/>
  </rootfiles>
</container>
"""

    out = ROOT / "The-Linden-Bird.epub"
    with zipfile.ZipFile(out, "w") as z:
        z.writestr(zipfile.ZipInfo("mimetype"), "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        z.writestr("META-INF/container.xml", container, compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/content.opf", opf, compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/nav.xhtml", nav, compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/style.css", CSS, compress_type=zipfile.ZIP_DEFLATED)
        for i, _, body in docs:
            z.writestr(f"OEBPS/{i}.xhtml", body, compress_type=zipfile.ZIP_DEFLATED)

    print(f"wrote {out.name} — {len(docs)} documents — {out.stat().st_size/1024:.0f} KB")


if __name__ == "__main__":
    main()
