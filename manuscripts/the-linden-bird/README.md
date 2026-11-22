# The Linden Bird

*A Novella of Warsaw, 1958*

---

**Warsaw, November 1958.** Zofia Wierzbicka, Deputy Director of the Office for Religious Denominations, is thirty-four, a Party member since 1945, and the most capable official in a building with a broken boiler. Father Jan Sowa is thirty-six, the most celebrated preacher of the Great Novena in the Lublin diocese, and the youngest candidate for a bishopric in the history of the Polish Church.

They were children together in a village on the Wieprz. In September 1943 they were supposed to meet at a ford and go into the forest together. Only one of them kept the appointment.

Fifteen years later the state wants a young, beloved priest to sit on its committee for the Millennium of the Polish State, and the Church wants the bishopric enough to spend him to get it. Zofia is told to obtain his signature. In a file in a drawer on Koszykowa Street is a letter she wrote to him in 1946 that he never received.

---

## Contents

| File | Chapter | Words |
|---|---|---|
| `chapters/01-the-file.md` | One — The File | 5,426 |
| `chapters/02-the-novena.md` | Two — The Novena | 4,676 |
| `chapters/03-the-office-on-krucza-street.md` | Three — The Office on Krucza Street | 5,288 |
| `chapters/04-blood-on-the-shawl.md` | Four — Blood on the Shawl | 7,778 |
| `chapters/05-the-long-field.md` | Five — The Long Field | 7,039 |
| `chapters/06-the-instrument.md` | Six — The Instrument | 5,955 |
| `chapters/07-the-church-on-freta-street.md` | Seven — The Church on Freta Street | 4,131 |
| `chapters/08-brzozowa.md` | Eight — Brzozowa | 3,914 |
| `chapters/09-the-ice.md` | Nine — The Ice | 4,060 |
| `chapters/10-what-remains.md` | Ten — What Remains | 4,669 |
| | **Total** | **52,936** |

Compiled manuscript: **`The-Linden-Bird.md`**.
EPUB: **`The-Linden-Bird.epub`**.
Print-ready PDF: **`The-Linden-Bird.pdf`** (6 × 9 in, 186 pp., with running heads, bookmarks and a title page).

## Orientation

- `story-bible.md` — cast, themes, structure, historical frame, motifs.
- `front-matter.md` / `back-matter.md` — title page, epigraph, historical note.
- `build.py` — compiles the chapters into `The-Linden-Bird.md`.
- `build_epub.py` — builds `The-Linden-Bird.epub` (standard library only).
- `build_pdf.py` — typesets `The-Linden-Bird.pdf` (needs `fpdf2` and the DejaVu Serif family).

```bash
python3 build.py
python3 build_epub.py
python3 build_pdf.py
```

## Note on length

The brief asked for ~40,000 words (roughly 4,000 per chapter). The manuscript came in at
~53,000 — the two historical chapters (Four and Five) run long, and each chapter carries a
complete scene architecture rather than a fragment. It is uniform in voice and can be cut to
40,000 by tightening the 1943–45 sequence and the Warsaw procedural chapters if a strict
novella length is required.

## Note on history

The setting is real and closely researched; every character and the village of Brzozowa are
invented. No historical person is given words they did not say in public. See the back matter
for the frame: the Polish October and its closure, the Great Novena, the competing Millennia
of 1966, the Office for Religious Denominations, and Department IV of the Security Service.
