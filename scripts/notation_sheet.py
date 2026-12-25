#!/usr/bin/env python
"""Sheets of typed example rows: how this writer's formulas look and how an editor typed them.

    python scripts/notation_sheet.py OUT_DIR [--rows 10] [--skip 1]      ->  OUT_DIR/notation_1.png, notation_2.png, notation.md

Source: pages of the 1929/30 manuscript that have a transcription and a clean alignment of rows (annotations/align,
annotations/row_boxes.json, data/pages), never one of the six test pages.  Pages are ranked by the number of German
capitals in their formulas; of the first twelve, every second one (ranks 2, 4, … with --skip 1) is the pool, the
others are left for testing.  From the pool, rows are taken one by one so that each adds the most letters-with-
alphabet and signs not yet shown (greedy cover), at most --rows.  The sheet is given to a reader of another
notebook of the same writer (scripts/ms1927/collate.py packet --notation), who thereby sees both alphabets of
capitals side by side with their typed forms.  Measured: notes/NOTEBOOK.md, 25 December 2026, "H6".
"""
import argparse, collections, json, os, re, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "src"))
import alignfmt                                             # noqa: E402
from formulas import fnorm, macros_of, expand               # noqa: E402

TEST = {25, 45, 64, 85, 91, 113}
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def main():
    from PIL import Image, ImageDraw, ImageFont, ImageOps
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out"); ap.add_argument("--rows", type=int, default=10); ap.add_argument("--skip", type=int, default=1)
    a = ap.parse_args()
    M = macros_of(open(f"{HERE}/PB-MathLog27-30.tex", encoding="utf-8").read())
    RB = json.load(open(f"{HERE}/annotations/row_boxes.json"))["pages"]; f18 = ImageFont.truetype(FONT, 20)
    sym = lambda t: fnorm(expand(t, M))

    def clean(tex):
        """a formula of the transcription in plain LaTeX"""
        s = expand(tex, M)
        s = re.sub(r"\\(?:textstyle|displaystyle)\b", " ", s); s = re.sub(r"\\mbox\s*\{\s*(?:\\scriptsize)?\s*\$([^$]*)\$\s*\}", r" \1 ", s)
        s = re.sub(r"\\mathfrak\s+([A-Za-z])", r"\\mathfrak{\1}", s); s = re.sub(r"\\mathcal\s+([A-Za-z])", r"\\mathcal{\1}", s)
        s = re.sub(r"\\rightarrow\b", r"\\to", s); s = re.sub(r"\\hskip\s*-?[\d.]+\s*pt", " ", s); s = re.sub(r"\\[,;!]", " ", s)
        return re.sub(r"\s+", " ", s).strip()

    def feats(tex):
        out = set()
        for s in sym(tex):
            if s.startswith("FR"): out.add("German " + s[2:])
            elif s.startswith("SC"): out.add("script " + s[2:])
            elif len(s) == 1 and s.isalpha() and s.isupper(): out.add("plain " + s)
            elif len(s) == 1 and s.isalpha(): out.add("small " + s)
            elif s in ("→", "⊃", "∨", "&", "¬", "‾", "≡", "∈", "'", "_", "^", "…", "·", "\\frac", "="): out.add("sign " + s)
            elif s.startswith("\\"): out.add("cmd " + s)
        return out

    rows, gcount = {}, collections.Counter()
    for page in range(1, 126):
        if page in TEST:
            continue
        al = alignfmt.load(page); blk = alignfmt.block_of(page)
        if al is None or blk is None:
            continue
        out = []
        for lid, rec in sorted(al.items()):
            if not isinstance(rec["spec"], list) or rec.get("approx"):
                continue
            toks = [blk["tokens"][i] for i in rec["spec"] if i < len(blk["tokens"])]
            toks = [t for t in toks if not (t.get("ed") or t["k"] in ("gap", "note"))]
            ms = [t for t in toks if t["k"] == "m" and sym(t["t"])]
            if ms:
                out.append((lid, toks)); gcount[page] += sum(1 for t in ms for s in sym(t["t"]) if s.startswith("FR") and s[2].isupper())
        if out:
            rows[page] = out
    rank = [p for p, _ in sorted(gcount.items(), key=lambda x: (-x[1], x[0]))][:12]
    guides = rank[a.skip::2]
    pool = [(p, lid, toks) for p in guides for lid, toks in rows[p]]
    fs = lambda r: set().union(*[feats(t["t"]) for t in r[2] if t["k"] == "m"])
    chosen, covered = [], set()
    while len(chosen) < a.rows:
        best = max(pool, key=lambda r: (len(fs(r) - covered) if r not in chosen else -1, -r[0], -r[1]))
        if best in chosen or not fs(best) - covered:
            break
        chosen.append(best); covered |= fs(best)
    chosen.sort(key=lambda r: (r[0], r[1]))

    def row_text(toks):
        parts = [f"${clean(t['t'])}$" if t["k"] == "m" else t["t"] for t in toks if t["k"] != "m" or sym(t["t"])]
        s = re.sub(r"\s+([,.;:!?)“])", r"\1", " ".join(parts)); return re.sub(r"([(„])\s+", r"\1", s)

    tiles = []
    for i, (p, lid, toks) in enumerate(chosen, 1):
        pg = Image.open(f"{HERE}/data/pages/p{p:03d}.png").convert("L"); x0, y0, x1, y1 = RB[f"{p:03d}"]["rows"][lid]
        im = pg.crop((max(0, x0 - 12), max(0, y0 - 14), min(pg.width, x1 + 12), min(pg.height, y1 + 14))); sc = min(1.5, 1380 / im.width)
        tiles.append((i, ImageOps.autocontrast(im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS), cutoff=1)))
    os.makedirs(a.out, exist_ok=True); half = (len(tiles) + 1) // 2
    for si, part in enumerate((tiles[:half], tiles[half:]), 1):
        can = Image.new("L", (1480, sum(im.height + 18 for _, im in part) + 8), 255); dr = ImageDraw.Draw(can); y = 6
        for i, im in part:
            dr.text((8, y + im.height // 2 - 10), f"N{i}", fill=0, font=f18); can.paste(im, (80, y)); dr.rectangle((78, y - 2, 81 + im.width, y + im.height + 1), outline=150); y += im.height + 18
        can.save(f"{a.out}/notation_{si}.png")
    md = [f"# {len(chosen)} rows of the same writer from other pages, as an editor typed them".replace("# 10 rows", "# Ten rows"), "",
          f"The rows are on `notation_1.png` and `notation_2.png`, numbered N1 to N{len(chosen)}.  The words are given as transcribed; what matters here is how each formula was typed.", ""]
    md += [f"* **N{i}**: {row_text(toks)}" for i, (p, lid, toks) in enumerate(chosen, 1)]
    open(f"{a.out}/notation.md", "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("pool pages", guides, "| rows", [(p, lid) for p, lid, _ in chosen], "| shown", len(covered), "letters and signs")


if __name__ == "__main__":
    main()
