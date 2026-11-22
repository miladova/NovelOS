#!/usr/bin/env python3
"""Compile the chapter files into a single manuscript.

Usage:  python3 build.py
Output: The-Linden-Bird.md
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CHAPTERS = ROOT / "chapters"

# Part headings are inserted before these chapter numbers.
PARTS = {
    1: "**Part One — The List**",
    4: "**Part Two — The Ford**",
    6: "**Part Three — The Signature**",
    9: "**Part Four — The Ice**",
}


def main() -> None:
    files = sorted(CHAPTERS.glob("*.md"))
    if len(files) != 10:
        raise SystemExit(f"expected 10 chapters, found {len(files)}")

    out = [(ROOT / "front-matter.md").read_text(encoding="utf-8").rstrip(), ""]

    for i, path in enumerate(files, start=1):
        if i in PARTS:
            out += [PARTS[i], "", "---", ""]
        body = path.read_text(encoding="utf-8").strip()
        out += [body, "", "---", ""]

    out.append((ROOT / "back-matter.md").read_text(encoding="utf-8").strip())
    out.append("")

    text = "\n".join(out)
    (ROOT / "The-Linden-Bird.md").write_text(text, encoding="utf-8")

    words = len(text.split())
    print(f"wrote The-Linden-Bird.md — {words:,} words — {len(files)} chapters")


if __name__ == "__main__":
    main()
