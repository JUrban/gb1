"""H6: does a notation sheet (rows of the same writer with their typed formulas) help a formula reader?
Rows of 1929/30 training pages only (the six test pages are left out; the positions of the formulas and the words
of the row are supplied to the reader, so this is not a free transcription).  Notebook, 25 December 2026, "H6".

    scripts/probe/h6_build.py OUT   -> OUT/{a1,a2,b1,b2} (arm a: brief only; arm b: brief + sheets; halves 1 and 2 of
                                       the same target rows), OUT_key.json (the typed formulas: keep it from the readers)

The assignment is fixed by the rule in the code: the twelve training pages with most German capitals in formulas,
ranked from 1; odd ranks are targets, even ranks the pool for the sheet; target rows alternate between the two halves in page
and row order.  config/h6/manifest.json records the result (row ids only, no formulas)."""
import sys, json, collections, os, re
sys.path.insert(0, "/project/src")
import alignfmt
from formulas import fnorm, macros_of, expand
from PIL import Image, ImageDraw, ImageFont, ImageOps
OUT = sys.argv[1]
M = macros_of(open("/project/PB-MathLog27-30.tex", encoding="utf-8").read())
RB = json.load(open("/project/annotations/row_boxes.json"))["pages"]
TEST = {25, 45, 64, 85, 91, 113}
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"; f18 = ImageFont.truetype(FONT, 20)

def clean(tex):
    """the key's formula in plain LaTeX, as shown on the sheet"""
    s = expand(tex, M)
    s = re.sub(r"\\(?:textstyle|displaystyle)\b", " ", s); s = re.sub(r"\\mbox\s*\{\s*(?:\\scriptsize)?\s*\$([^$]*)\$\s*\}", r" \1 ", s)
    s = re.sub(r"\\mathfrak\s+([A-Za-z])", r"\\mathfrak{\1}", s); s = re.sub(r"\\mathcal\s+([A-Za-z])", r"\\mathcal{\1}", s)
    s = re.sub(r"\\rightarrow\b", r"\\to", s); s = re.sub(r"\\hskip\s*-?[\d.]+\s*pt", " ", s); s = re.sub(r"\\[,;!]", " ", s)
    return re.sub(r"\s+", " ", s).strip()

def feats(tex):
    out = set()
    for s in fnorm(expand(tex, M)):
        if s.startswith("FR"): out.add("German " + s[2:])
        elif s.startswith("SC"): out.add("script " + s[2:])
        elif len(s) == 1 and s.isalpha() and s.isupper(): out.add("plain " + s)
        elif len(s) == 1 and s.isalpha(): out.add("small " + s)
        elif s in ("→", "⊃", "∨", "&", "¬", "‾", "≡", "∈", "'", "_", "^", "…", "·", "\\frac", "="): out.add("sign " + s)
        elif s.startswith("\\"): out.add("cmd " + s)
    return out

rows = {}                                                         # page -> [(lid, tokens of the row)]
gcount = collections.Counter()
for page in range(1, 126):
    if page in TEST: continue
    al = alignfmt.load(page); blk = alignfmt.block_of(page)
    if al is None or blk is None: continue
    out = []
    for lid, rec in sorted(al.items()):
        if not isinstance(rec["spec"], list) or rec.get("approx"): continue
        toks = [blk["tokens"][i] for i in rec["spec"] if i < len(blk["tokens"])]
        toks = [t for t in toks if not (t.get("ed") or t["k"] in ("gap", "note"))]
        ms = [t for t in toks if t["k"] == "m" and fnorm(expand(t["t"], M))]
        if ms:
            out.append((lid, toks)); gcount[page] += sum(1 for t in ms for s in fnorm(expand(t["t"], M)) if s.startswith("FR") and s[2].isupper())
    if out: rows[page] = out
rank = [p for p, _ in sorted(gcount.items(), key=lambda x: (-x[1], x[0]))][:12]
targets, guides = rank[0::2], rank[1::2]
print("ranking by German capitals:", rank, "| targets", targets, "| guide pool", guides)

def crop(page, lid, scale=2.2, width=1450):
    pg = Image.open(f"/project/data/pages/p{page:03d}.png").convert("L"); x0, y0, x1, y1 = RB[f"{page:03d}"]["rows"][lid]; w = x1 - x0
    parts = [(x0, x1)] if w < 760 else [(x0, x0 + int(w * 0.55)), (x0 + int(w * 0.45), x1)]; ims = []
    for u, v in parts:
        im = pg.crop((max(0, u - 12), max(0, y0 - 16), min(pg.width, v + 12), min(pg.height, y1 + 16))); sc = min(scale, width / im.width)
        ims.append(ImageOps.autocontrast(im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS), cutoff=1))
    return ims

def row_text(toks, number=True, tex=False):
    parts = []; k = 0
    for t in toks:
        if t["k"] == "m" and fnorm(expand(t["t"], M)):
            k += 1; parts.append(f"${clean(t['t'])}$" if tex else f"¤{k}")
        elif t["k"] != "m":
            parts.append(t["t"])
    s = " ".join(parts); s = re.sub(r"\s+([,.;:!?)“])", r"\1", s); return re.sub(r"([(„])\s+", r"\1", s)

# guide rows: greedy cover of letters-with-alphabet and signs, at most 10 rows
pool = [(p, lid, toks) for p in guides for lid, toks in rows[p]]
need = collections.Counter()
for p, lid, toks in pool:
    for t in toks:
        if t["k"] == "m": need.update(feats(t["t"]))
chosen, covered = [], set()
while len(chosen) < 10:
    best = max(pool, key=lambda r: (len(set().union(*[feats(t["t"]) for t in r[2] if t["k"] == "m"]) - covered) if r not in chosen else -1, -r[0], -r[1]))
    gain = set().union(*[feats(t["t"]) for t in best[2] if t["k"] == "m"]) - covered
    if not gain or best in chosen: break
    chosen.append(best); covered |= gain
chosen.sort(key=lambda r: (r[0], r[1]))
ims = [(i + 1, crop(p, lid, scale=1.5, width=1380)[0] if len(crop(p, lid)) == 1 else None, p, lid) for i, (p, lid, toks) in enumerate(chosen)]
tiles = []
for i, (p, lid, toks) in enumerate(chosen, 1):
    pg = Image.open(f"/project/data/pages/p{p:03d}.png").convert("L"); x0, y0, x1, y1 = RB[f"{p:03d}"]["rows"][lid]
    im = pg.crop((max(0, x0 - 12), max(0, y0 - 14), min(pg.width, x1 + 12), min(pg.height, y1 + 14))); sc = min(1.5, 1380 / im.width)
    tiles.append((i, ImageOps.autocontrast(im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS), cutoff=1)))
half = (len(tiles) + 1) // 2; sheets = []
for si, part in enumerate((tiles[:half], tiles[half:]), 1):
    can = Image.new("L", (1480, sum(im.height + 18 for _, im in part) + 8), 255); dr = ImageDraw.Draw(can); y = 6
    for i, im in part:
        dr.text((8, y + im.height // 2 - 10), f"N{i}", fill=0, font=f18); can.paste(im, (80, y)); dr.rectangle((78, y - 2, 81 + im.width, y + im.height + 1), outline=150); y += im.height + 18
    sheets.append(can)
notation_md = ["# Ten rows of the same writer from other pages, as an editor typed them", "",
               "The rows are on `notation_1.png` and `notation_2.png`, numbered N1 to N10.  The words are given as transcribed; what matters here is how each formula was typed.", ""]
notation_md += [f"* **N{i}**: {row_text(toks, tex=True)}" for i, (p, lid, toks) in enumerate(chosen, 1)]
print("guide rows:", [(p, lid) for p, lid, _ in chosen], "| covered", len(covered), "of", len(need), "features")

tr = [(p, lid, toks) for p in sorted(targets) for lid, toks in rows[p]]
key = {}
BRIEF_A = open("/project/config/h6/brief.md", encoding="utf-8").read()
ADD_B = open("/project/config/h6/brief_sheet.md", encoding="utf-8").read()
for arm in "ab":
    for h in (1, 2):
        d = f"{OUT}/{arm}{h}"; os.makedirs(f"{d}/rows", exist_ok=True)
        with open(f"{d}/rows.tsv", "w", encoding="utf-8") as f:
            f.write("row\ttext of the row, each formula replaced by a numbered mark\n")
            for n, (p, lid, toks) in enumerate(tr):
                if n % 2 != h - 1: continue
                rid = f"p{p:03d}.{lid:02d}"; f.write(f"{rid}\t{row_text(toks)}\n")
                for k, im in enumerate(crop(p, lid)):
                    im.save(f"{d}/rows/{rid}_{'ab'[k]}.png")
                key[rid] = [clean(t["t"]) for t in toks if t["k"] == "m" and fnorm(expand(t["t"], M))]
        open(f"{d}/BRIEF.md", "w", encoding="utf-8").write(BRIEF_A + (ADD_B if arm == "b" else ""))
        if arm == "b":
            for si, can in enumerate(sheets, 1): can.save(f"{d}/notation_{si}.png")
            open(f"{d}/notation.md", "w", encoding="utf-8").write("\n".join(notation_md) + "\n")
json.dump(dict(key=key, targets=targets, guides=guides, guide_rows=[(p, lid) for p, lid, _ in chosen]), open(f"{OUT}_key.json", "w"), ensure_ascii=False, indent=1)
json.dump(dict(targets=sorted(targets), guide_pool=sorted(guides), guide_rows=[f"p{p:03d}.{lid:02d}" for p, lid, _ in chosen],
               halves={str(h): [f"p{p:03d}.{lid:02d}" for n, (p, lid, toks) in enumerate(tr) if n % 2 == h - 1] for h in (1, 2)},
               formulas_per_row={rid: len(v) for rid, v in key.items()}), open(f"{OUT}_manifest.json", "w"), indent=1)
print("target rows", len(tr), "formulas", sum(len(v) for v in key.values()), "| per half:", [sum(1 for n in range(len(tr)) if n % 2 == h) for h in (0, 1)])
