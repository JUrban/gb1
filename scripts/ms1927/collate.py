#!/usr/bin/env python
"""Two passes after the reading chain: an editor who reads the text for sense, and a collator who checks the
reading row by row against the enlarged photograph (layout, passed-over words, formulas).

    collate.py editor-packet RUN OUT (--numbers 1-11 | --names A,B) [--sub SUB] [--map M] [--append]
    collate.py packet RUN OUT (--numbers 3,7 | --names A,B) [--editor PLACES.tsv --editor-rows ROWS.json] [--map M] [--gallery G]
                      [--notation config/notation]
    collate.py apply RUN DIR[,DIR...] --out OUT_DIR [--min 60] [--map M]
    collate.py edition RUN EDITION_DIR --applied OUT_DIR [--note FILE] [--only NAMES | --skip NAMES]     (page files of a published folder get the collated text)
    collate.py score RUN DIR[,DIR...] --blocks 3,4,7,8 [--min 60] [-v] [--map M]          (evaluator: opens the answer key)
    collate.py score-plan PLAN.json DIR[,DIR...] [--min 60]                             (evaluator: counts only, no word printed)

`editor-packet` writes OUT/text.md (the running text of the pages, one row a line with an id) and OUT_rows.json;
the editor's brief is config/editor.md; the editor writes OUT/places.tsv.  `packet` writes for each page
OUT/pageNNN/{overview.jpg, sheet_*.png, rows/rNN_a|b.png, rows.tsv} and OUT/sigla.png; the collator's brief is
config/collation.md; the collator writes OUT/pageNNN/edits.tsv.  `apply` carries the edits into the running text
through the word addresses of the layout record and writes one token list per page.  RUN is a folder of
`pipeline.py read` whose pages went through the passes (readings_corrected and its _layout_marked /
_layout_survive forms).  Nothing but `score` and `score-plan` opens a transcription.

Measured on the 1927 notebook (notes/NOTEBOOK.md, 25 December 2026, plan H): the editor's places lie at a real
disagreement three times in four; the collator repaired a fifth of the disagreements on pages with layout
trouble, left clean pages alone and read nine formulas in ten symbol for symbol.  Opus for both; Sonnet as
collator broke as much as it repaired."""
from __future__ import annotations

import argparse, collections, glob, itertools, json, os, re, sys

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(HERE, "scripts"), os.path.join(HERE, "src")]
from ms1927.running_text import HEADING, INLINE_MATH, join_punctuation, protect_math  # noqa: E402
import score1927 as S                                    # noqa: E402
from formulas import fnorm, dist, macros_of, expand, plain_letters, differ_in   # noqa: E402

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SIGLA = ("der die das den dem des ein eine einer einen und oder aber auch nicht nur noch nun so dass wenn als wie in an auf aus bei "
         "mit nach von vor zu zur zum für über unter durch ist sind war wird werden kann hat haben sei es er sie wir man sich dies "
         "diese dieser hier da dann also ja nämlich zb dh bzw etwa kein keine alle jede mehr schon sehr").split()
core = lambda t: re.sub(r"[^a-zäöü]", "", t.lower())


def page_numbers(path):
    j = json.load(open(path))
    return {**j.get("pages", {}), **j.get("recovered", {})} if "pages" in j else j


class Ctx:
    """The run being worked on; `key` is filled by the evaluator's commands only."""
    run = None; mapping = {}; names = []; ref = []; nums = []; refnc = {}; fkey = {}
    moves = frozenset(x for x in os.environ.get("GB_COLLATE_MOVES", "order,source").split(",") if x and x != "none")     # see apply


a = Ctx()


RULINGS = ("own", "ahead", "stay", "numbered")


def rulings(run):
    """{edit (folder/page:line): ruling} for this run: places where a line of a collator's list is to be placed
    otherwise than the general rule does, each with who decided and why (annotations/collation_rulings.tsv; more
    files, or `none`, in GB_COLLATE_RULINGS).  Four rulings:
      own    on an insertion: the row's own text, directly behind its word and what was inserted there before,
             in front of words moved to that word
      ahead  on a move or on new writing: in front of the row's own insertions at that word
      stay   on an insertion at a word that is moved: it stays in its row (the option `stay`, for one line)
      numbered  on a move whose words an earlier step has put out of the order of their numbers: they are
             moved in the order of their numbers (the rule moves them as they stand)."""
    files = os.environ.get("GB_COLLATE_RULINGS", f"{HERE}/annotations/collation_rulings.tsv"); R = {}
    for f in ([] if files == "none" else files.split(",")):
        if not os.path.exists(f):
            continue
        for line in open(f, encoding="utf-8"):
            p = [x.strip() for x in line.rstrip("\n").split("\t")]
            if len(p) >= 3 and not p[0].startswith("#") and p[0] == os.path.basename(run.rstrip("/")):
                assert p[2] in RULINGS, f"{f}: unknown ruling {p[2]!r}"
                R[p[1]] = p[2]
    return R


def setup(run, mapfile, key=False, lo=None, hi=None):
    a.run = run; a.mapping = page_numbers(mapfile); a.rulings = rulings(run)
    a.names = [m["name"] for m in json.load(open(f"{run}/pages.json"))]
    if key:
        a.ref, a.refnc, a.fkey = answer_key()
        a.nums = [b["page"] for b in a.ref]


def answer_key():
    """(blocks as scripts/ref1927.py makes them, their text without the words the transcription marks as cancelled,
    mixed word / formula tokens per block).  Evaluator only."""
    import ref1927
    from lmtext import toks_to_text
    from texparse import tokenize_block
    whole = open(f"{HERE}/PB-MathLog27-30.tex", encoding="utf-8").read(); macros = macros_of(whole); src = whole.split("\n")
    i0 = next(i for i, l in enumerate(src) if l.strip().startswith(r"\section*{Mathematische Logik 1927?}"))
    i1 = next(i for i, l in enumerate(src) if l.strip().startswith(r"\section*{Mathematische Logik 1929/30}"))
    body = "\n".join(src[i0 + 1:i1]); chunks, pos, page = [], 0, 1
    for m in ref1927.MARK.finditer(body):
        chunks.append((page, body[pos:m.start()])); page, pos = int(m.group(1)), m.end()
    chunks.append((page, body[pos:]))
    ref, nc, fk = [], {}, {}
    for page, chunk in chunks:
        full, keep, mixed = [], [], []
        for p in re.split(r"\\[nN]par\b", chunk):
            toks = tokenize_block(p)
            full.append(toks_to_text(toks)); keep.append(toks_to_text([t for t in toks if not t.get("cancelled")]))
            mixed += [["m", expand(t["t"], macros)] if t["k"] == "m" else ["w", t["t"]] for t in toks if not (t.get("ed") or t["k"] in ("gap", "note") or t.get("cancelled"))]
        ref.append(dict(page=page, text="\n".join(t for t in full if t))); nc[page] = "\n".join(t for t in keep if t); fk[str(page)] = mixed
    return ref, nc, fk


# ---------------------------------------------------------------------------------------------- packets

def editor_packet(args):
    mapping = page_numbers(args.map); names = [m["name"] for m in json.load(open(f"{args.run}/pages.json"))]
    lo, hi = map(int, args.numbers.split("-")) if args.numbers else (0, -1)
    pages = sorted((n for n in names if mapping.get(n) is not None and (lo <= mapping[n] <= hi or n in (args.names or "").split(","))), key=lambda n: mapping[n])
    os.makedirs(args.out, exist_ok=True)
    rp = f"{args.out}_rows.json"
    rows = json.load(open(rp, encoding="utf-8")) if args.append and os.path.exists(rp) else []
    with open(f"{args.out}/text.md", "a" if args.append else "w", encoding="utf-8") as f:
        for n in pages:
            f.write(f"\n## Page {mapping[n]} of the notebook\n\n")
            for li, l in enumerate(json.load(open(f"{args.run}/{args.sub}/{n}.json", encoding="utf-8"))["lines"]):
                t = " ".join(S.row_text(l).split())
                if t:
                    rid = f"{mapping[n]:02d}.{li:02d}"
                    f.write(f"`{rid}` {t}\n"); rows.append(dict(id=rid, name=n, li=li, line=l["line"], text=t, run=args.run))
    json.dump(rows, open(rp, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    if os.path.exists(f"{HERE}/config/editor.md"):
        open(f"{args.out}/BRIEF.md", "w", encoding="utf-8").write(open(f"{HERE}/config/editor.md", encoding="utf-8").read())
    print(len(pages), "pages", len(rows), "rows in all,", sum(len(r["text"].split()) for r in rows), "tokens")


def doubt_address(holder, row, quote, following=""):
    """Match the quoted words from the given row, possibly continuing into the next.
    Keep the token indices for physical lookup even when punctuation stands alone."""
    tokens = S.row_text(row).split()
    sources = row.get("layout_sources") or []
    fallback = holder, row["line"], False
    phrase = [core(t) for t in quote.replace("^", " ").split() if core(t)]
    if not phrase or len(tokens) != len(sources):
        return fallback
    indices = [i for i, t in enumerate(tokens) if core(t)]
    words = [core(tokens[i]) for i in indices] + [core(t) for t in following.split() if core(t)]
    locations = {(sources[i][0], sources[i][1]) for j, i in enumerate(indices)
                 if words[j:j + len(phrase)] == phrase}
    if len(locations) == 1:
        owner, physical = locations.pop()
        return owner, physical, True
    return fallback


def word_numbers(indices):
    """Describe exactly the marked positions, compressing only contiguous runs."""
    parts = []
    first = last = indices[0]
    for k in indices[1:] + [None]:
        if k != last + 1:
            parts.append(str(first) if first == last else f"{first}-{last}")
            first = k
        last = k
    return ("word " if len(indices) == 1 else "words ") + ", ".join(parts)


def packet(args):
    from PIL import Image, ImageDraw, ImageFont, ImageOps
    mapping = page_numbers(args.map); names = [m["name"] for m in json.load(open(f"{args.run}/pages.json"))]
    want = [int(x) for x in (args.numbers or "").split(",") if x] + [mapping[n] for n in (args.names or "").split(",") if n]
    os.makedirs(args.out, exist_ok=True); f18 = ImageFont.truetype(FONT, 20); f16 = ImageFont.truetype(FONT, 17)
    doubts = collections.defaultdict(list)
    if args.editor:
        rows = {r["id"]: r for r in json.load(open(args.editor_rows, encoding="utf-8"))}
        for line in open(args.editor, encoding="utf-8"):
            f = [x.strip() for x in line.rstrip("\n").split("\t")]
            if len(f) >= 4 and f[0] in rows:
                doubts[(rows[f[0]]["name"], rows[f[0]]["li"])].append(f)
    index = []
    for num in want:
        for name in [n for n in names if mapping.get(n) == num]:
            pid = f"page{num:03d}" + ("" if sum(1 for n in names if mapping.get(n) == num) == 1 else "_" + name[-1])
            d = f"{args.out}/{pid}"; os.makedirs(f"{d}/rows", exist_ok=True)
            pg = Image.open(f"{args.run}/pages/{name}.png").convert("L")
            boxes = {l["line"]: l["bbox"] for l in json.load(open(f"{args.run}/lines/{name}.json"))["lines"]}
            rc = json.load(open(f"{args.run}/readings_corrected/{name}.json", encoding="utf-8"))["lines"]
            mk = json.load(open(f"{args.run}/readings_corrected_layout_marked/{name}.json", encoding="utf-8"))["lines"]
            sv = json.load(open(f"{args.run}/readings_corrected_layout_survive/{name}.json", encoding="utf-8"))["lines"]
            where = {}                                       # (row, word) of this page -> (row of the running text it stands in, struck)
            away = {}                                        # (row, word) of this page -> the other page in whose text it stands
            for l in mk:
                toks = S.row_text(l).split(); src = l.get("layout_sources") or []
                if len(src) == len(toks):
                    for t, s in zip(toks, src):
                        if s[0] == name:                     # the text of a page can hold rows of another page, with the same numbers
                            where[(s[1], s[2])] = (l["line"], t.startswith("~~"))
            for other in names:
                op = f"{args.run}/readings_corrected_layout_marked/{other}.json"
                if other == name or not os.path.exists(op):
                    continue
                for l in json.load(open(op, encoding="utf-8"))["lines"]:
                    toks = S.row_text(l).split(); src = l.get("layout_sources") or []
                    if len(src) == len(toks):
                        for t, s in zip(toks, src):
                            if s[0] == name:
                                where[(s[1], s[2])] = (s[1], t.startswith("~~")); away[(s[1], s[2])] = other
            ed = collections.defaultdict(list)               # the editor's doubts, at the physical row of the first word
            def file_doubts(holder, lines):
                """A doubt goes to the page and row its first word is written on: the editor read running text, and
                the text of a page can hold rows of another page."""
                for li, l in enumerate(lines):
                    for f in doubts.get((holder, li), []):
                        following = S.row_text(lines[li + 1]) if li + 1 < len(lines) else ""
                        owner, row, located = doubt_address(holder, l, f[1], following)
                        if owner == name:
                            prefix = "" if located else "[check location] "
                            ed[row].append(prefix + f"'{f[1]}': {f[2]}" + (f", expected: {f[3]}" if f[3] not in ("-", "?", "") else "") + f" ({f[5] if len(f) > 5 else ''})")
            file_doubts(name, sv)
            for other in sorted({k[0] for k in doubts} - {name}):        # doubts about this page's rows, raised where another page's text holds them
                op = f"{args.run}/readings_corrected_layout_survive/{other}.json"
                if os.path.exists(op):
                    file_doubts(other, json.load(open(op, encoding="utf-8"))["lines"])
            ov = pg.copy(); dr = ImageDraw.Draw(ov)
            for r, (x0, y0, x1, y1) in boxes.items():
                dr.rectangle((x0, y0, x1, y1), outline=110, width=2); dr.text((max(0, x0 - 46), y0 + 4), f"r{r:02d}", fill=0, font=f18)
            ov.resize((1400, int(ov.height * 1400 / ov.width)), Image.LANCZOS).save(f"{d}/overview.jpg", quality=85)
            rows_ = []
            with open(f"{d}/rows.tsv", "w", encoding="utf-8") as f:
                f.write("row\tcurrent reading, words numbered\twhat was done with the row\teditor's doubts\n")
                for l in rc:
                    r = l["line"]
                    if r not in boxes:
                        continue
                    toks = S.row_text(l).split(); out = []; moved = collections.defaultdict(list); struck = []
                    for k, t in enumerate(toks, 1):
                        w = where.get((r, k))
                        if w and w[1]:
                            struck.append(k)
                        if w and w[0] != r:
                            moved[w[0]].append(k)
                        out.append(f"{k}:" + (f"~~{t}~~" if w and w[1] else t))
                    note = []
                    if struck:
                        note.append(f"{word_numbers(struck)} taken as struck out")
                    for tr, ks in moved.items():
                        note.append(f"{word_numbers(ks)} taken as an insertion into r{tr:02d}")
                    gone = collections.defaultdict(list)
                    for k in range(1, len(toks) + 1):
                        if (r, k) in away:
                            gone[away[(r, k)]].append(k)
                    for other, ks in gone.items():
                        note.append(f"{word_numbers(ks)} taken as belonging at a mark on page {mapping.get(other)}, and read there")
                    f.write(f"r{r:02d}\t{' '.join(out) if out else '(nothing read)'}\t{'; '.join(note)}\t{' || '.join(ed.get(r, []))}\n")
                    rows_.append(r)
            for s0 in range(0, len(rows_), 4):               # sheets of four rows
                ims = []
                for r in rows_[s0:s0 + 4]:
                    x0, y0, x1, y1 = boxes[r]
                    im = pg.crop((max(0, x0 - 12), max(0, y0 - 10), min(pg.width, x1 + 12), min(pg.height, y1 + 10)))
                    sc = min(1.5, 1380 / im.width); ims.append((r, ImageOps.autocontrast(im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS), cutoff=1)))
                can = Image.new("L", (1480, sum(im.height + 16 for _, im in ims) + 8), 255); dr = ImageDraw.Draw(can); y = 6
                for r, im in ims:
                    dr.text((6, y + im.height // 2 - 10), f"r{r:02d}", fill=0, font=f18); can.paste(im, (80, y)); dr.rectangle((78, y - 2, 81 + im.width, y + im.height + 1), outline=150, width=1); y += im.height + 16
                can.save(f"{d}/sheet_{rows_[s0]:02d}-{rows_[min(s0 + 3, len(rows_) - 1)]:02d}.png")
            for r in rows_:                                  # every row enlarged, in two overlapping halves
                x0, y0, x1, y1 = boxes[r]; w = x1 - x0
                for k, (u, v) in enumerate([(x0, x1)] if w < 700 else [(x0, x0 + int(w * 0.55)), (x0 + int(w * 0.45), x1)]):
                    im = pg.crop((max(0, u - 12), max(0, y0 - 14), min(pg.width, v + 12), min(pg.height, y1 + 14)))
                    sc = min(2.4, 1450 / im.width)
                    ImageOps.autocontrast(im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS), cutoff=1).save(f"{d}/rows/r{r:02d}_{'ab'[k]}.png")
            index.append(dict(pid=pid, name=name, number=num, run=os.path.basename(os.path.abspath(args.run)), rows=len(rows_), doubts=sum(len(v) for v in ed.values())))
            print(pid, name, len(rows_), "rows,", index[-1]["doubts"], "editor's doubts")
    GIX = json.load(open(f"{args.gallery}/index.json", encoding="utf-8")); cells = []     # the writer's frequent short words
    for w in SIGLA:
        ims = []
        for f in GIX.get(w, [])[:2]:
            g = Image.open(f"{args.gallery}/{f}").convert("L"); bb = g.point(lambda v: 255 if v > 70 else 0).getbbox()
            g = ImageOps.invert(g.crop(bb) if bb else g); sc = min(1.8, 125 / max(g.width, 1), 88 / max(g.height, 1))
            ims.append(g.resize((max(1, int(g.width * sc)), max(1, int(g.height * sc))), Image.LANCZOS))
        if ims:
            cells.append((w, ims))
    CW, CH, per = 290, 130, 5
    can = Image.new("L", (CW * per, CH * -(-len(cells) // per)), 255); dr = ImageDraw.Draw(can)
    for i, (w, ims) in enumerate(cells):
        x, y = (i % per) * CW, (i // per) * CH; dr.text((x + 6, y + 4), w, fill=0, font=f16); xx = x + 8
        for e_ in ims:
            can.paste(e_, (xx, y + 30)); xx += e_.width + 14
        dr.rectangle((x, y, x + CW - 1, y + CH - 1), outline=200)
    can.save(f"{args.out}/sigla.png")
    brief = f"{HERE}/config/collation.md"
    if os.path.exists(brief):
        text = open(brief, encoding="utf-8").read()
        if args.notation:                                    # sheets of typed example rows of the same writer
            import shutil
            for f in ("notation_1.png", "notation_2.png", "notation.md"):
                shutil.copy(f"{args.notation}/{f}", args.out)
            text += open(f"{HERE}/config/collation_notation.md", encoding="utf-8").read()
        open(f"{args.out}/BRIEF.md", "w", encoding="utf-8").write(text)
    json.dump(index, open(f"{args.out}_index.json", "w"), indent=1)


# ---------------------------------------------------------------------------------------------- edits


def base(name):
    out = []
    for l in json.load(open(f"{a.run}/readings_corrected_layout_marked/{name}.json", encoding="utf-8"))["lines"]:
        toks = S.row_text(l).split(); src = l.get("layout_sources") or []
        for i, t in enumerate(toks):
            s = src[i] if len(src) == len(toks) else [name, l["line"], None]
            st = t.startswith("~~")
            out.append(dict(text=t.strip("~") if st else t, row=s[1], k=s[2], struck=st, pg=s[0]))
    return out

def read_edits(d):
    """{page name: edits} of one packet folder; the page is named by the packet's index file when there is one."""
    E = collections.defaultdict(list); ip = d.rstrip("/") + "_index.json"
    index = {e["pid"]: e["name"] for e in json.load(open(ip)) if "run" not in e or not a.run or e["run"] == os.path.basename(a.run.rstrip("/"))} if os.path.exists(ip) else {}
    other = {e["pid"] for e in json.load(open(ip))} - set(index) if os.path.exists(ip) else set()       # pages of a packet made from another run
    for f in sorted(glob.glob(f"{d}/page*/edits.tsv")):
        pid = os.path.basename(os.path.dirname(f)); num = int(re.search(r"page(\d+)", pid).group(1))
        name = index.get(pid) or next((n for n in a.names if a.mapping.get(n) == num), None)
        if pid in other or name not in a.names:              # a packet of another run
            continue
        E[name] += []                                        # collated, even if the list stays empty
        for ln, line in enumerate(open(f, encoding="utf-8")):
            p = [x.strip() for x in line.rstrip("\n").split("\t")]
            m = re.match(r"r(\d+)$", p[0]) if p else None
            if not m or len(p) < 3:
                continue
            p += [""] * (6 - len(p))
            try:
                cert = int(float(re.sub(r"[^0-9.]", "", p[4]) or 0))
            except ValueError:
                cert = 0
            E[name].append(dict(row=int(m.group(1)), op=p[1].lower(), where=p[2], text=p[3], cert=cert, seen=p[5], src=f"{os.path.basename(d)}/{os.path.basename(os.path.dirname(f))}:{ln + 1}"))
            if E[name][-1]["src"] in getattr(a, "rulings", {}):
                E[name][-1]["place"] = a.rulings[E[name][-1]["src"]]
    return E

def page_rows(name):
    """The numbers of the row frames of a page."""
    return {l["line"] for l in json.load(open(f"{a.run}/lines/{name}.json"))["lines"]}


def new_toks(text, row, cert=None):
    """Tokens of an edit's text.  Text between ~~ and ~~ is struck-out writing (the notation of rows.tsv): it is kept
    as struck tokens, so it is shown as such and never counted as text."""
    out = []
    prose, restore = protect_math(text)
    for i, seg in enumerate(prose.split("~~")):
        out += [dict(text=t, row=row, k=None, struck=bool(i % 2), new=True, cert=cert) for t in re.findall(INLINE_MATH.pattern + r"|\S+", restore(seg))]
    return out

def formula_parts(t, formula, cert):
    """Replace one mark. Neighbouring fragments still belong to the old machine word."""
    left, mark, right = t["text"].partition("¤")
    parts = [(x, True) for x in re.findall(INLINE_MATH.pattern + r"|\S+", formula)]
    if mark and left:
        parts.insert(0, (left, False))
    if mark and right:
        parts.append((right, False))
    result = []
    for x, supplied in parts:
        piece = dict(t, text=x)
        if result:
            piece.update(k=None, new=True, anchor=(t["row"], t["k"]), part=True)       # part of the numbered word: it moves when the word moves
        if supplied:
            piece.pop("fragment_of", None)
            piece["cert"] = cert
        else:
            piece.setdefault("fragment_of", dict(k=t["k"], text=t["text"]))
        result.append(piece)
    return result


MOVES = ("order", "stay", "source")


def apply(tokens, edits, rows=(), page=None, moves=None):
    """(tokens after the edits, edits that could not be applied).  `moves` (default: the run's setting, a.moves:
    order and source; the variable GB_COLLATE_MOVES or `--moves` sets another, `none` for none): how words that
    change their place are treated, any of
      order   whatever is put at one place (words moved there, insertions, new writing) stands in the order of
              the edit list.  Without it each move goes directly behind the word named and what was inserted
              there, so later moves stand before earlier ones, and an insertion always stands before words moved
              to its word (so the pages were built until 26 Dec 2026).  Where the collators' notes say which
              order the ink shows, the list order is right for several moves on all eight published pages it
              changes, and for an insertion against a move at 6 of 8 places; the two others have a ruling.
      source  the words of a `new` line belong to the row the line names, when that row is a frame of the page;
              their place in the order of reading is the one given.  Without it they get the row of that place
              (and are lost when that row is not printed: p. 48 of 1929/30).
      stay    text inserted at the edge of words that are moved (behind the last of them, or before word one when
              word one is moved) stays in its row; text inserted between two words that both move goes with them.
              Without it everything inserted at a moved word goes with it, whichever edit comes first.  NOT a
              default: right on the two-column page 119, wrong on three of four other pages it changes (the
              collator moved word one and meant the whole addition).  For a page where the ink has been asked.
    (The adviser's note 51-columns; notebook, 26 Dec 2026.)  `rows`: the row frames of the page; text for one of
    them in which nothing was read is placed after the row above.  A row that is not among them is no address.
    `page`: the page the edits speak of.  A list can hold words of several pages (the layout step puts a passage
    at its mark on another page), and row 12, word 3 of one page is not row 12, word 3 of another: with `page`,
    only words of that page are addressed, and what is inserted belongs to it."""
    T = [dict(t) for t in tokens]; skipped = []; moves = frozenset(getattr(a, "moves", ()) if moves is None else moves)
    assert moves <= set(MOVES), moves; list_order = "order" in moves; stay = "stay" in moves; source = "source" in moves
    def on(t, row):
        return t["row"] == row and (page is None or t.get("pg", page) == page)
    def put_at(t, row):                                      # a word added to stand at a place in `row` (its own row may be another: source)
        return t.get("dest", t["row"]) == row and (page is None or t.get("pg", page) == page)
    def edge(i):                                             # T[i] was moved and what follows it is not the next word of the same move
        t = T[i]; n = T[i + 1] if i + 1 < len(T) else None
        return t.get("by") == "move" and not (n is not None and n.get("by") == "move" and n.get("at") == t.get("at") and n["row"] == t["row"] and n.get("k") == (t.get("k") or 0) + 1)
    def home(row, k):
        """index after which text stays that is inserted behind word k of `row` when that word has moved away:
        behind the last word of the row before it that is still there (and what was put there), else before the
        first word of the row that is still there.  When no word of the row is left (a row that held only the
        words moved, and the text inserted is all that stands there now): behind what stayed there before, else
        behind the nearest row above of which something is left; None when there is no such row."""
        left = [i for i, t in enumerate(T) if on(t, row) and t.get("by") != "move" and t["k"] is not None]
        before = [i for i in left if T[i]["k"] < k]
        if not left:
            stayed = [i for i, t in enumerate(T) if on(t, row) and t.get("by") != "move" and t.get("new") and t.get("anchor", (None,))[0] == row]
            above = [t["row"] for t in T if t["row"] < row and on(t, t["row"]) and t.get("by") != "move"]
            return max(stayed) if stayed else max(i for i, t in enumerate(T) if on(t, max(above)) and t.get("by") != "move") if above else None
        if not before:
            return min(left) - 1
        i = max(before)
        while i + 1 < len(T) and T[i + 1].get("new") and on(T[i + 1], row) and T[i + 1].get("anchor", (None, 0))[0] == row and T[i + 1]["anchor"][1] <= k:
            i += 1
        return i
    def find(row, k):
        for i, t in enumerate(T):
            if on(t, row) and t["k"] == k:
                return i
        return None
    def after_index(row, k, mode=None):
        """index after which to insert: the token (row, k), followed by tokens already put there.  `mode` (a
        placement ruling for the line): `own`, behind the word and the row's own insertions there, in front of
        words that came from elsewhere; `ahead`, behind the word and what came from elsewhere before, in front of
        the row's own insertions."""
        if row in rows and not any(on(t, row) for t in T):      # a frame in which nothing was read: after the row above
            above = [t["row"] for t in T if t["row"] < row and on(t, t["row"])]
            if above:
                return max(i for i, t in enumerate(T) if on(t, max(above)))
            return -1 if T and page is None or any(t.get("pg", page) == page for t in T) else None
        if k == 0:
            ix = [i for i, t in enumerate(T) if on(t, row) and t["k"] is not None]
            return (min(ix) - 1) if ix else None
        k0 = k; i = find(row, k)
        while i is None and k > 1:
            k -= 1; i = find(row, k)
        if i is None:
            return None
        # past what was already put there: text inserted at this word, and words moved to it (`at`): several moves
        # to one place then stand in the order of the edit list, like several insertions (they stood in reverse)
        def came(t):                                          # words moved to this place, what was added among them, new writing put here
            return t.get("at") in ((row, k), (row, k0)) or t.get("elsewhere") and t.get("anchor") == (row, k)
        def own(t):                                           # the row's own text inserted behind this word
            return t.get("new") and put_at(t, row) and t.get("anchor") == (row, k) and not t.get("elsewhere")
        while i + 1 < len(T) and (mode != "own" and (list_order or mode == "ahead") and came(T[i + 1]) or mode != "ahead" and own(T[i + 1])
                                  or mode is None and T[i + 1].get("new") and put_at(T[i + 1], row) and T[i + 1].get("anchor") == (row, k)):
            i += 1
        return i
    for e in edits:
        r, op = e["row"], e["op"]; ints = [int(x) for x in re.findall(r"\d+", e["where"])]
        tgt = re.search(r"r(\d+)\s*[:,]\s*(\d+)", e["where"] if op == "new" else e["text"])
        if op in ("keep",) or not ints and op != "new":
            continue
        place = e.get("place")                               # a placement ruling for this line (see rulings)
        stay = "stay" in moves or place == "stay"
        if op == "insert":
            i = after_index(r, ints[0], "own" if place == "own" else None)
            if i is None:
                skipped.append(e); continue
            if stay and ints[0] > 0 and (j := find(r, ints[0])) is not None and edge(j) and home(r, ints[0]) is not None:
                i = home(r, ints[0])                         # behind the last of the words moved: it stays in the row
            elif stay and ints[0] == 0 and (j := find(r, 1)) is not None and T[j].get("by") == "move" and home(r, 1) is not None:
                i = home(r, 1)                               # before word one, which has moved: it stays in the row
            nt = new_toks(e["text"], r, e["cert"])
            for t in nt:
                t["anchor"] = (r, ints[0])
                if place == "stay":
                    t["stays"] = True                        # a later move of its word leaves it in the row
                if i >= 0 and T[i].get("at"):               # inserted into words that were moved: part of what stands at that place
                    t["at"] = T[i]["at"]
            T[i + 1:i + 1] = nt
        elif op == "new":
            if not tgt:
                skipped.append(e); continue
            i = after_index(int(tgt.group(1)), int(tgt.group(2)), "ahead" if place == "ahead" else None)
            if i is None:
                skipped.append(e); continue
            own = source and r in rows and r != int(tgt.group(1))       # the line names a frame of the page for the writing itself
            nt = new_toks(e["text"], r if own else int(tgt.group(1)), e["cert"])
            for t in nt:
                t["anchor"] = (int(tgt.group(1)), int(tgt.group(2))); t["elsewhere"] = True
                if own:
                    t["dest"] = int(tgt.group(1))
            T[i + 1:i + 1] = nt
        else:
            ks = list(range(ints[0], (ints[1] if len(ints) > 1 and ints[1] >= ints[0] else ints[0]) + 1))
            idx = [i for i in (find(r, k) for k in ks) if i is not None]
            if not idx and op == "formula" and r in rows and not any(on(t, r) for t in T) and after_index(r, 0) is not None:      # a formula row nobody had read
                i = after_index(r, 0); f = e["text"] if e["text"].startswith("$") else f"${e['text']}$"
                T[i + 1:i + 1] = [dict(text=x, row=r, k=None, struck=False, new=True, anchor=(r, 0), cert=e["cert"]) for x in re.findall(INLINE_MATH.pattern + r"|\S+", f)]
                continue
            if not idx:
                skipped.append(e); continue
            if op == "delete":
                for i in sorted(idx, reverse=True):
                    del T[i]
            elif op == "struck":
                for i in idx:
                    T[i]["struck"] = True; T[i]["by"] = "struck"
            elif op == "valid":
                for i in idx:
                    T[i]["struck"] = False; T[i]["by"] = "valid"
            elif op == "formula":
                i = idx[0]; t = T[i]; f = e["text"] if e["text"].startswith("$") else f"${e['text']}$"
                T[i:i + 1] = formula_parts(t, f, e["cert"])
            elif op == "replace":
                first = min(idx); st = T[first]["struck"]; kk = T[first]["k"]
                nt = new_toks(e["text"], r, e["cert"])
                for t in nt:
                    t["struck"] = st or t["struck"]; t["anchor"] = (r, kk); t["part"] = True      # the words of one numbered word: they move when it moves
                    if T[first].get("at"):
                        t["at"] = T[first]["at"]                # the word had been moved: its replacement stands at that place
                if nt:
                    nt[0]["k"] = kk; nt[0].pop("new", None)
                for i in sorted(idx, reverse=True):
                    del T[i]
                T[first:first] = nt
            elif op == "move":
                if not tgt:
                    skipped.append(e); continue
                before_move = T.copy()
                with_them = {i for i, t in enumerate(T) if t.get("new") and on(t, r) and t.get("anchor") and t["anchor"][0] == r and not t.get("stays")
                             and (t["anchor"][1] in (ks[:-1] if stay else ks) or t.get("part") and t["anchor"][1] in ks
                                  or t["anchor"][1] == 0 and ks[0] == 1 and not stay)}      # what was added at or inside the words moved goes with them (stay: inside only, and the parts of the last word)
                if idx != sorted(idx) and getattr(a, "out_of_order", None) is not None:   # the words the line names no longer stand in the order of their numbers: joins.py asks for these
                    a.out_of_order.append(e.get("src"))
                sel = sorted(set(idx) | with_them)
                order = sel
                if place == "numbered":                     # the words in the order of their numbers, each with what was added at it
                    added = collections.defaultdict(list)
                    for i in sorted(with_them):
                        added[T[i]["anchor"][1]].append(i)
                    order = added.pop(0, [])
                    for i in idx:
                        order = order + [i] + added.pop(T[i]["k"], [])
                    order += [i for i in sel if i not in set(order)]
                mv = [dict(T[i], by="move", at=(int(tgt.group(1)), int(tgt.group(2)))) for i in order]
                for i in reversed(sel):
                    del T[i]
                i = after_index(int(tgt.group(1)), int(tgt.group(2)), "ahead" if place == "ahead" else None)
                if i is None:
                    T = before_move
                    skipped.append(e); continue
                T[i + 1:i + 1] = mv
            else:
                skipped.append(e)
    if page is not None:
        for t in T:
            t.setdefault("pg", page)                         # what the collator added belongs to the page collated
    return T, skipped


def run_lists():
    """{page name: its words} for every page of the run, as the layout step left them."""
    if getattr(a, "lists_of", None) != a.run:
        d = f"{a.run}/readings_corrected_layout_marked"
        a.lists = {f[:-5]: base(f[:-5]) for f in sorted(os.listdir(d)) if f.endswith(".json")}; a.lists_of = a.run
        a.holders = collections.defaultdict(list)
        for n, T in a.lists.items():
            for pg in sorted({t["pg"] for t in T} - {n}):
                a.holders[pg].append(n)                       # words of page pg stand in the text of page n
    return a.lists


def apply_pages(ED, minc=0, lists=None):
    """Applies each page's edits to the words of that page wherever they stand: in its own text or in the text of
    the page that took them at a mark.  ({name: tokens} of every page collated or changed, {name: edits not
    placed}, {edit src: name of the other page in whose text it was applied})."""
    if lists is None:
        lists = run_lists()
        holders = a.holders
    else:
        holders = collections.defaultdict(list)
        for h, tokens in lists.items():
            for n in sorted({t.get("pg", h) for t in tokens} - {h, None}):
                holders[n].append(h)
    out, skipped, elsewhere = {}, collections.defaultdict(list), {}

    def crosses_lists(n, e, selected):
        # apply() edits one running list at a time. Never let a split range
        # succeed on just part of its words, or treat a destination in another
        # list as a frame where nothing was read.
        if e["op"] not in ("move", "delete", "replace", "struck", "valid"):
            return False
        indices = [int(x) for x in re.findall(r"\d+", e["where"])]
        span = len(indices) >= 2 and indices[1] > indices[0]
        dest = re.search(r"r(\d+)\s*[:,]\s*(\d+)", e["text"]) if e["op"] == "move" else None
        if not span and not dest:
            return False
        anchors, destinations = set(), set()
        for h in [n, *holders.get(n, [])]:
            for t in out.get(h, lists.get(h, [])):
                if t.get("pg", h) != n:
                    continue
                k = t["k"]
                if span and h != selected and t["row"] == e["row"] and k is not None and indices[0] <= k <= indices[1]:
                    return True
                if dest and t["row"] == int(dest[1]):
                    destinations.add(h)
                    if k == max(1, int(dest[2])):
                        anchors.add(h)
        return bool((anchors or destinations) - {selected})

    def home(n, e):
        tgt = re.search(r"r(\d+)\s*[:,]\s*(\d+)", e["where"]) if e["op"] == "new" else None
        row = int(tgt.group(1)) if tgt else e["row"]; ints = [int(tgt.group(2))] if tgt else [int(x) for x in re.findall(r"\d+", e["where"])][:1]
        # Before the first word belongs with physical word 1. A split row may
        # leave only a later word in the original page's running text.
        if e["op"] in ("new", "insert") and ints == [0]:
            ints = [1]
        cand = [n] + [h for h in holders.get(n, []) if h in lists]
        for exact in (True, False):
            for L in cand:
                if any(t.get("pg", L) == n and t["row"] == row and (not exact or not ints or ints[0] == 0 or t["k"] == ints[0]) for t in out.get(L, lists.get(L, []))):
                    return L
        return n
    for n, es in ED.items():
        if n not in lists:
            continue
        out.setdefault(n, lists[n]); groups = collections.defaultdict(list)
        for e in es:
            if e["cert"] >= minc:
                h = home(n, e)
                if crosses_lists(n, e, h):
                    skipped[n].append(e)
                    continue
                groups[h].append(e)
        for L, g in groups.items():
            out[L], sk = apply(out.get(L, lists[L]), g, page_rows(n), page=n); skipped[n] += sk
            if L != n:
                elsewhere.update({e["src"]: L for e in g if e["op"] != "keep" and e not in sk})
    return out, skipped, elsewhere

def wordlist(T):
    return S.words(" ".join(re.sub(r"\$[^$]*\$", "¤", t["text"]) for t in T if not t["struck"]))

def block_pages(b):
    k = a.nums.index(b); nxt = a.nums[k + 1] if k + 1 < len(a.nums) else b + 2
    return sorted((n for n in a.names if a.mapping.get(n) is not None and b <= a.mapping[n] < max(nxt, b + 1)), key=lambda n: a.mapping[n])

def errs(b, pagetoks, key="full"):
    r = S.words(next(x for x in a.ref if x["page"] == b)["text"] if key == "full" else a.refnc[b])
    hyp = [w for n in block_pages(b) for w in wordlist(pagetoks[n])]
    return S.pieces(r, hyp, 2, 15)[0], len(r)

def mixed_key(b):
    R = []
    for k_, t in a.fkey[str(b)]:
        if k_ == "m":
            f = fnorm(t)
            if f:
                R.append(("m", tuple(f), t))
        else:
            R += [("w", w, w) for w in S.words(t)]
    return R


def mixed_reading(pages, pagetoks, read_pages):
    """Words and formulas of the block in reading order.  The fourth field says whether the page the ink is on was
    collated: a row read into another page's text (at the writer's mark) is judged by its own page, not its holder."""
    H = []
    for n in pages:
        for t in pagetoks[n]:
            if t["struck"]:
                continue
            # The words may be read here at a layout mark but photographed on another page.
            inspected = (t.get("pg") or n) in read_pages
            for part in re.findall(r"\$[^$]*\$|[^$]+", t["text"]):
                if part.startswith("$") and len(part) > 1:
                    f = fnorm(part)
                    if f:
                        H.append(("m", tuple(f), part, inspected))
                else:
                    for piece in re.split(r"(¤)", part):
                        if piece == "¤":
                            H.append(("m", ("¤",), "¤", inspected))
                        else:
                            H += [("w", w, w, inspected) for w in S.words(piece)]
    return H


def align_mixed(R, H):
    """Pairs (i, j) of a global alignment of two lists of words and formulas; a formula against a formula costs
    the share of its symbols that differ, so that of two neighbouring formulas the nearer one is its partner."""
    def c(x, y):
        if x[0] != y[0]:
            return 2.0
        if x[0] == "w":
            return 0.0 if x[1] == y[1] else 1.0
        return 0.6 if y[1] == ("¤",) else dist(list(x[1]), list(y[1])) / max(len(x[1]), len(y[1]), 1)
    n, m = len(R), len(H); D = [[float(j) for j in range(m + 1)]]
    for i in range(1, n + 1):
        row = [float(i)] + [0.0] * m
        for j in range(1, m + 1):
            row[j] = min(D[-1][j - 1] + c(R[i - 1], H[j - 1]), D[-1][j] + 1, row[j - 1] + 1)
        D.append(row)
    i, j, pr = n, m, []
    while i or j:
        if i and j and abs(D[i][j] - (D[i - 1][j - 1] + c(R[i - 1], H[j - 1]))) < 1e-9:
            pr.append((i - 1, j - 1)); i -= 1; j -= 1
        elif j and abs(D[i][j] - (D[i][j - 1] + 1)) < 1e-9:
            pr.append((None, j - 1)); j -= 1
        else:
            pr.append((i - 1, None)); i -= 1
    return pr[::-1]


def formulas(b, pagetoks, read_pages):
    """Formulas of the key of block b against the reading.  The key's words and formula places are found in the
    reading as the word measure finds them (up to three pieces, scripts/score1927.py `pieces`, a formula counting
    as one mark); inside each piece every formula of the key gets its partner.  Counted: formulas on collated
    pages (n), symbol for symbol the same (exact), different (off; `alphabet`: the same once every letter is put
    in the plain alphabet), no formula read at that place (unread), symbols (symbols, wrong), and formulas the
    reading has at places where the key has none (extra).  Every formula of the key is counted, whether or not
    a neighbour was found: leaving a formula out cannot shorten the count."""
    if str(b) not in a.fkey:
        return None
    R = mixed_key(b); H = mixed_reading(block_pages(b), pagetoks, read_pages)
    pos = lambda X: [x[1] if x[0] == "w" else "¤" for x in X]
    st = collections.Counter(); notes = []
    for rf, rt, hf, ht, _ in S.pieces(pos(R), pos(H), 2, 15)[1]:
        for i, j in align_mixed(R[rf:rt], H[hf:ht]):
            if j is not None and H[hf + j][0] == "m" and H[hf + j][1] != ("¤",) and H[hf + j][3] and (i is None or R[rf + i][0] != "m"):
                st["extra"] += 1                                 # a formula read where the key has none
            if i is None or R[rf + i][0] != "m":
                continue
            r = R[rf + i]; h = H[hf + j] if j is not None else None
            if h is not None and not h[3]:                       # that place is on a page nobody collated
                continue
            st["n"] += 1; st["symbols"] += len(r[1])
            if h is None or h[0] != "m" or h[1] == ("¤",):
                st["unread"] += 1; st["wrong"] += len(r[1]); notes.append(f"      TeX: {r[2]}  |  read: -"); continue
            d = dist(list(r[1]), list(h[1])); st["wrong"] += d; st["exact" if d == 0 else "off"] += 1
            if d:
                st["alphabet"] += dist(plain_letters(r[1]), plain_letters(h[1])) == 0
                st["off by " + ("1" if d == 1 else "2" if d == 2 else "3 or more")] += 1
                notes.append(f"      TeX: {r[2]}  |  read: {h[2]}")
    return st, notes


# ---------------------------------------------------------------------------------------------- commands

def all_edits(dirs):
    ED = collections.defaultdict(list)
    for d in dirs:
        for n, es in read_edits(d).items():
            ED[n] += es
    return ED


def cmd_apply(args):
    setup(args.run, args.map)
    ED = all_edits(args.dirs.split(",")); os.makedirs(args.out, exist_ok=True)
    out, skipped, elsewhere = apply_pages(ED, args.min)
    for n, T in out.items():
        es = ED.get(n, [])
        json.dump(dict(page=n, collated=n in ED, min_certainty=args.min, edits=es, not_applicable=[e["src"] for e in skipped.get(n, [])],
                       applied_on_another_page={e["src"]: elsewhere[e["src"]] for e in es if e["src"] in elsewhere},
                       changed_by_the_collation_of=sorted({L for L in ED if L != n and any(elsewhere.get(e["src"]) == n for e in ED[L])}),
                       run=os.path.basename(os.path.abspath(args.run)),
                       tokens=[{k: v for k, v in dict(text=t["text"], struck=t["struck"], row=t["row"], k=t["k"], pg=t.get("pg"), new=bool(t.get("new")), cert=t.get("cert"), by=t.get("by"), fragment_of=t.get("fragment_of")).items()
                                if v not in (None, False) or k in ("text", "struck", "row", "k")} for t in T]),
                  open(f"{args.out}/{n}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
        ne = sum(1 for e in es if e["src"] in elsewhere)
        print(n, len(es), "edits,", sum(1 for e in es if e["cert"] >= args.min and e["op"] != "keep") - len(skipped.get(n, [])), "applied,", len(skipped.get(n, [])), "not applicable"
              + (f", {ne} of them in the text of another page" if ne else "") + ("" if n in ED else " (not collated itself: changed by another page's collation)"))


def tally(b, ED, minc, verbose=False):
    """One block: counts before and after (both keys), repairs and breaks of single edits, formulas."""
    lists = run_lists(); pg = block_pages(b); B0 = {n: lists[n] for n in pg}; read = [n for n in pg if n in ED]; A = dict(B0); notes = []
    rel = [n for n in ED if n in pg or any(h in pg for h in a.holders.get(n, []))]      # collated pages with words in this block's texts
    nap = collections.Counter(); out, sk, there = apply_pages({n: ED[n] for n in rel}, minc)
    A.update({n: T for n, T in out.items() if n in pg})
    for n in read:
        nap.update(e["op"] for e in sk.get(n, []))
    here = lambda n, e, th: th.get(e["src"], n) in pg            # an edit is counted in the block whose text it changes
    done = sum(1 for n in rel for e in ED[n] if e["op"] != "keep" and e["cert"] >= minc and here(n, e, there) and e not in sk.get(n, []))
    e0, N = errs(b, B0); e1, _ = errs(b, A); c0, Nc = errs(b, B0, "nocancel"); c1, _ = errs(b, A, "nocancel")
    fix = harm = 0; kinds = collections.defaultdict(collections.Counter)
    for n in rel:
        for e in ED[n]:
            if e["op"] == "keep" or e["cert"] < minc:
                continue
            alone, _, placed = apply_pages({n: [e]})
            # A source and its holder can belong to different blocks. Attribute the
            # isolated effect once, in the block whose running text contains it.
            if placed.get(e["src"], n) not in pg:
                continue
            one = dict(B0); one.update({m: T for m, T in alone.items() if m in pg}); d = errs(b, one, "nocancel")[0] - c0
            kinds[e["op"]]["repairs" if d < 0 else "breaks" if d > 0 else "no change in the count"] += 1
            fix += -d if d < 0 else 0; harm += d if d > 0 else 0
            if verbose and d:
                notes.append(f"   [{'+' if d > 0 else ''}{d}] block {b} r{e['row']:02d} {e['op']} {e['where']} '{e['text'][:60]}' ({e['cert']}) {e['seen'][:90]}")
    fs = formulas(b, A, set(ED)); f = fs[0] if fs else {}
    c = dict(e0=e0, e1=e1, N=N, c0=c0, c1=c1, Nc=Nc, fix=fix, harm=harm, pages=len(read), of=len(pg), fn=f.get("n", 0), fx=f.get("exact", 0), foff=f.get("off", 0),
             fun=f.get("unread", 0), falpha=f.get("alphabet", 0), fsym=f.get("symbols", 0), fwrong=f.get("wrong", 0), f1=f.get("off by 1", 0), f2=f.get("off by 2", 0), f3=f.get("off by 3 or more", 0),
             fextra=f.get("extra", 0), skipped=sum(nap.values()), skipped_moves=nap["move"],
             edits=done)
    return c, kinds, notes + (fs[1] if verbose and fs else [])


def line(tag, c):
    return (f"{tag}: pages collated {c['pages']}; disagreements {c['e0']} -> {c['e1']} of {c['N']} ({100 * c['e0'] / max(c['N'], 1):.1f} % -> {100 * c['e1'] / max(c['N'], 1):.1f} %); "
            f"key without cancelled words {c['c0']} -> {c['c1']} of {c['Nc']}; single edits repaired {c['fix']}, broken {c['harm']}; edits applied {c['edits']}, not applicable {c['skipped']} (moves {c['skipped_moves']}); "
            f"formulas {c['fx']} of {c['fn']} symbol for symbol, {c['foff']} off (by one symbol {c['f1']}, two {c['f2']}, more {c['f3']}; only in the alphabet of a letter {c['falpha']}), "
            f"{c['fun']} unread; symbols wrong {c['fwrong']} of {c['fsym']}; formulas read where the key has none {c['fextra']}")


def cmd_score(args):
    blocks = [int(x) for x in args.blocks.split(",")]
    setup(args.run, args.map, key=True); ED = all_edits(args.dirs.split(",")); tot = collections.Counter(); K = collections.defaultdict(collections.Counter)
    for b in blocks:
        c, kinds, notes = tally(b, ED, args.min, args.v); print(line(f"block {b}", c)); tot.update(c)
        for k, v in kinds.items():
            K[k].update(v)
        if notes:
            print("\n".join(notes))
    print(line("ALL", tot))
    for k, v in K.items():
        print(f"   {k:8s}", dict(v))


def cmd_score_plan(args):
    """PLAN.json: {block: {run, map, pages}}.  Prints sums over groups of blocks only."""
    plan = json.load(open(args.plan)); G = collections.defaultdict(collections.Counter); K = collections.defaultdict(collections.Counter)
    key = None
    for b, v in sorted(plan.items(), key=lambda x: int(x[0])):
        setup(os.path.join(HERE, "data/ms1927", v["run"]), os.path.join(HERE, v["map"]))
        if key is None:
            key = answer_key()
        a.ref, a.refnc, a.fkey = key; a.nums = [x["page"] for x in a.ref]
        c, kinds, _ = tally(int(b), all_edits([d for d in args.dirs.split(",") if d]), args.min)
        for g in (v.get("group", "blocks"), "all"):
            G[g].update(c)
        for k, x in kinds.items():
            K[k].update(x)
    for g, c in G.items():
        print(line(g, c))
    for k, v in K.items():
        print(f"   {k:8s}", dict(v))


RT_MARK = "## Running German text"
CO_MARK = "## Collated against the photograph"
NOTE_TAG = "> **Collated against the photograph"
WHAT = dict(insert="added", delete="taken out", replace="read differently", struck="struck out on the paper", valid="not struck out on the paper", formula="formula read",
            move="moved", new="added", keep="checked and left")


SECOND_FROM = 4          # symbols: from this length a formula that a second reader typed differently is printed as doubtful


def first_reading(t):
    """The first reader's formula as it stood before a later stage changed the printed one."""
    return (t.get("third") or {}).get("was") or (t.get("arbiter") or {}).get("was") or t["text"]


def settled(t):
    """A third look at single letters (scripts/ms1927/letters.py) left no difference between the two readings, or a
    third reader who saw neither typed the first reading sign for sign (scripts/ms1927/third.py), or the second
    reading has the same signs in another style of letters and the rule of scripts/ms1927/style_rule.py holds, or a
    reader who had both typings, the argument and the photograph found the first reading in the ink (arbiter.py, H99)."""
    return (bool((t.get("third") or {}).get("settles")) or bool((t.get("third_typing") or {}).get("clears"))
            or bool((t.get("second") or {}).get("style_only")) or bool((t.get("seen") or {}).get("settles")))


def kind_note(first, second):
    """A note for the table of second readings where two typings do not differ in a sign (formulas.differ_in)."""
    if not second:
        return ""
    k, n = differ_in(first, second)
    if k == "style":
        return " *(the same signs; only the style of letters differs)*"
    if k == "ends":
        return f" *(no sign differs; the {'first' if n > 0 else 'second'} reading has {abs(n)} more at an end)*"
    if k == "ends and style":
        return " *(no sign differs but for the style of letters; one reading has more at an end)*"
    return ""


def second_reading_section(A):
    """Lines for the page: what a second, independent reading of the formulas said (none if there was no such reading)."""
    sr = A.get("second_formula_reading")
    if not sr:
        return []
    cell = lambda x: str(x).replace("|", "\\|").replace("\n", " ")
    long_ = [t for t in A["tokens"] if not t["struck"] and t.get("second") is not None and len(fnorm(t["text"]) or ()) >= SECOND_FROM]
    other = [t for t in long_ if not t["second"]["same"]]; extra = sr.get("formulas_only_the_second_reader_has") or []
    looked = [t for t in other if t.get("third")]; done = [t for t in looked if settled(t)]
    typed3 = [t for t in other if (t.get("third_typing") or {}).get("clears") and t not in done]       # scripts/ms1927/third.py
    done = [t for t in done if (t.get("third") or {}).get("settles")]
    styled = [t for t in other if t["second"].get("style_only") and t not in done and t not in typed3]   # scripts/ms1927/style_rule.py
    seen = [t for t in other if (t.get("seen") or {}).get("settles") and t not in done and t not in typed3 and t not in styled]   # scripts/ms1927/arbiter.py --ink
    in_ink = (f"{len(seen)} a reader who had both typings, the argument and the photograph found in the ink as the first reader typed {'them' if len(seen) != 1 else 'it'}, and "
              f"{'they are' if len(seen) != 1 else 'it is'} printed plain (section on the reader with the argument and the photograph, below), ") if seen else ""
    sr_ = A.get("style_rule") or {}
    letters = (f"{len(styled)} differ{'s' if len(styled) == 1 else ''} from the second reading only in the style of letters (German or Latin) and "
               f"{'is' if len(styled) == 1 else 'are'} printed plain (where this notebook's draft transcription could be asked, on other pages, it had the first "
               f"reader's letter at {sr_.get('first', '?')} of {sr_.get('letters', '?')} such letters; `scripts/ms1927/style_rule.py`), ") if styled else ""
    again = (f"{len(typed3)} a third reader who saw neither typing typed as the first, sign for sign, and {'they are' if len(typed3) != 1 else 'it is'} printed plain "
             f"(section on the third typing, below), ") if typed3 else ""
    rest = (f"; the other {len(other)} are printed as doubtful in the running text, and the second reading is given here." if not looked and not typed3 and not styled and not seen else
            f"; of the other {len(other)}, " + (f"{len(done)} differ only in a letter that a third look settled (below) and are printed plain, " if looked else "") + again + letters + in_ink +
            f"{len(other) - len(done) - len(typed3) - len(styled) - len(seen)} are printed as doubtful in the running text; the second reading is given here.") if other else "."
    out = [f"**The formulas, read a second time** ({sr['by']}; `scripts/ms1927/formula_check.py`, `config/formula_reader.md`).  A second reader typed "
           f"every formula of this page from the photograph without seeing the reading above.  Of the {len(long_)} formulas of {SECOND_FROM} or more symbols "
           f"the two readings are the same, symbol for symbol, at {len(long_) - len(other)}" + rest
           + (f"  {len(extra)} formulas only the second reader has are listed below the table." if extra else ""), ""]
    parts = [t for t in A["tokens"] if not t["struck"] and (t.get("second") or {}).get("divided")]
    if parts:
        n = sum(1 for t in parts if t.get("k") is not None) or 1
        out[0] += (f"  At {n} place{'s' if n != 1 else ''} the two readers typed the same signs in the same order and divided them differently (one as a single "
                   f"formula, the other in pieces); such a place counts as the same reading.")
        out_ = sum(1 for t in parts if t.get("k") is not None and t["second"]["divided"].get("joined"))
        if out_:                                            # H107: a comma or a label that one reader typed inside the formula and the other outside it
            out[0] += (f"  At {out_} of them a comma or a label stands inside the formula for one reader and beside it for the other "
                       "(`formula_check.joined`, notebook H107); the first reader's division is printed.")
    turned = [t for t in A["tokens"] if not t["struck"] and (t.get("second") or {}).get("reordered")]
    if turned:
        out[0] += (f"  {len(turned)} formulas the two readers typed alike, sign for sign, but in another order within their row "
                   f"(formulas side by side or one above the other); these count as the same reading.")
    first = first_reading
    chosen = lambda t: ((" (printed: the reader with the argument and the photograph found it in the ink, see below)" if "photograph" in (t["arbiter"].get("by") or "") else
                         " (printed: the reader of the argument requires it, see below)") if t.get("arbiter") else "") + kind_note(first(t), t["second"]["text"])
    kinds = [differ_in(first(t), t["second"]["text"])[0] for t in other if t["second"]["text"]]
    if other and not looked:
        out += ["| row | first reading (printed" + (", unless the second is marked so" if any(t.get("arbiter") for t in other) else "") + ") | second reading |", "|---|---|---|"]
        out += [f"| l{t['row']:02d} | {cell(first(t))} | {(cell(t['second']['text']) + chosen(t)) if t['second']['text'] else 'no formula typed at this place'} |" for t in other] + [""]
    elif other:
        note = lambda t: "; ".join(f"`{k['collator']}` or `{k['second']}`: " + (f"`{k[k['judged']]}`" + ("" if k["judged"] == "collator" else ", printed so") if k.get("judged") else "not settled")
                                   for k in t["third"]["looks"]) + ("; no other difference" if settled(t) else "") if t.get("third") else ""
        out += ["| row | first reading | second reading | third look at one letter |", "|---|---|---|---|"]
        out += [f"| l{t['row']:02d} | {cell(first(t))} | {(cell(t['second']['text']) + chosen(t)) if t['second']['text'] else 'no formula typed at this place'} | {cell(note(t))} |" for t in other] + [""]
    if kinds and len(kinds) > kinds.count("signs"):
        n = len(kinds); say = lambda k, what: [f"{kinds.count(k)} {what}"] if kinds.count(k) else []
        out += [f"What the two readings differ in, at the {n} place{'s' if n != 1 else ''} with a second reading above: " + ", ".join(
            say("signs", "in a sign") + say("ends", "only in where the formula ends (no sign differs; one reader typed more)") +
            say("style", "only in the style of letters (German or Latin)") + say("ends and style", "in where it ends and the style of letters")) + ".", ""]
    if other and looked:
        tl = A.get("third_look") or {}
        for q in tl.get("questions") or []:
            if not q.get("rows"):                            # a question no row of which could be put to the judge
                out.append(f"*Third look* ({tl.get('by', '?')}; `scripts/ms1927/letters.py`): the two readings have `{q['collator']}` and `{q['second']}` at three or more places of "
                           f"this page, but in every row one of the two letters also stands at another place.  Such rows are not asked; nothing changed."); continue
            out.append(f"*Third look* ({tl.get('by', '?')}; `scripts/ms1927/letters.py`): the two readings have `{q['collator']}` and `{q['second']}` at {q['places']} places of this page.  "
                       + (f"A judge was shown the photographs of {q['rows']} rows and nothing typed about them, the two candidates without being told whose they are, and rows of other pages "
                          if q.get("blind") else
                          f"A judge was shown the {q['rows']} rows with the letter blanked, the two candidates without being told whose they are, and rows of other pages ") +
                       f"where both readers typed each ({q['references']}).  " + (f"Verdict: `{q[q['judged']]}` in {q['for']} of {q['rows']} rows; the letter is printed so." if q.get("judged") else
                       f"No verdict ({q['detail']}); nothing changed.") +
                       (f"  {q['left_out']} more row{'s' if q['left_out'] != 1 else ''} of the page, in which one of the two letters also stands at another place, "
                        f"{'were' if q['left_out'] != 1 else 'was'} not asked and keep{'s' if q['left_out'] == 1 else ''} the mark." if q.get("left_out") and q.get("rows") else ""))
        if tl.get("questions"): out.append("")
    if extra:
        out += ["Only in the second reading: " + "; ".join(f"l{x['row']:02d} {cell(x['text'])}" for x in extra) + ".", ""]
    if os.environ.get("GB_COMMA_NOTE", "1") != "0":          # 0: the page notes as before 29 Dec 2026
        cm = [t for t in A["tokens"] if not t["struck"] and commas_differ(t)]
        if cm:                                              # the comparison does not count commas (formulas.fnorm): say where they stand differently inside brackets
            out += [f"At {len(cm)} formula{'s' if len(cm) != 1 else ''} that count{'s' if len(cm) == 1 else ''} as read alike the two readers put the commas inside brackets differently "
                    "(the comparison does not count commas, so `f(a,b)` and `f(ab)` are the same signs to it); the first reading is printed:", "",
                    "| row | first reading (printed) | second reading |", "|---|---|---|"]
            out += [f"| l{t['row']:02d} | {cell(first(t))} | {cell(t['second']['text'])} |" for t in cm] + [""]
    return out


def commas_inside(text):
    """The number of commas of a typed formula that stand inside round or square brackets."""
    d = n = 0
    for c in re.sub(r"\\[a-zA-Z]+|\\.", " ", text or ""):
        if c in "([":
            d += 1
        elif c in ")]":
            d = max(0, d - 1)
        elif c == "," and d:
            n += 1
    return n


def commas_differ(t):
    """A formula that counts as read alike by two readers (formula for formula, or one of them with a label or a
    comma joined to it) whose two typings have another number of commas inside brackets: an argument list divided
    differently, which the comparison cannot see (the other worker's note 130, page 55 row 5 of 1929/30)."""
    s = t.get("second") or {}; dv = s.get("divided") or {}
    if not s.get("same") or not s.get("text") or s.get("reordered") or s.get("row") is not None or (dv and not dv.get("first") == 1 == dv.get("second")):
        return False
    return str(t["text"]).startswith("$") and commas_inside(t["text"]) != commas_inside(s["text"])


def collated_text(tokens, word_at, struck=False):
    """The running text of a collated page.  A word of the earlier reading keeps its mark; a word or formula from the
    collator is printed plain from certainty 80, as `[…?]` below; an outline seen and not read is ⟨…⟩.  A word of the
    earlier reading that the image reader looked at and called unsure is printed as doubtful whatever its class: on
    the blocks with a transcription such words were wrong far more often than their class says (notebook, 25 Dec).
    With `struck`, text struck out on the paper stands at its place as ~~…~~; without it, it is left out."""
    from edition import machine
    parts = []                                              # (piece, struck out on the paper)
    for t in tokens:
        if t["struck"] and not struck:
            continue
        x = t["text"]
        fragment = t.get("fragment_of")
        if fragment and not any(ch.isalnum() for ch in x):
            piece = x                                       # e.g. the period in ¤.
        elif t.get("cert") is not None:
            sure = t["cert"] >= 80
            if x.startswith("$"):
                second = t.get("second")                    # scripts/ms1927/formula_check.py
                if second is not None and not second["same"] and len(fnorm(x) or ()) >= SECOND_FROM and not settled(t):
                    sure = False                            # a second reader typed it otherwise, or typed none
                piece = x if sure else f"[{x} ?]"
            elif not x.strip("?.,;:!()"):
                piece = "⟨…⟩"
            else:
                piece = machine.cased(x) if sure else f"[{machine.cased(x)}?]"
        else:
            w = word_at(dict(t, **fragment) if fragment else t)
            if w is not None and fragment:
                w = dict(w, tok=x)                          # inherit the original class only
            if w is not None and str(w.get("source") or "").endswith("| unsure") and w.get("cls") in ("H", "M"):
                w = dict(w, cls="L")                        # the reader who looked at the outline said so
            piece = machine.for_translation([w]) if w is not None else ("¤" if x == "¤" else machine.cased(x))
        if piece and not (piece == "⟨…⟩" and parts and parts[-1] == ("⟨…⟩", bool(t["struck"]))):
            parts.append((piece, bool(t["struck"])))
    runs = []
    for gone, group in itertools.groupby(parts, key=lambda p: p[1]):
        run = join_punctuation(" ".join(p[0] for p in group))
        runs.append(f"~~{run}~~" if gone else run)
    return join_punctuation(" ".join(runs))


def cmd_edition(args):
    """Carry the pages of APPLIED (collate.py apply) into the published folder DIR: every such page of DIR/pages.json
    gets a section that lists what the collator did, and its running text is replaced by the collated one."""
    sys.path.insert(0, HERE)
    import pipeline
    from edition import machine
    cal = machine.calibration(pipeline.defaults()["calibration"]); run = os.path.basename(os.path.abspath(args.run))
    note = open(args.note, encoding="utf-8").read().strip() if args.note else ""
    pages = json.load(open(f"{args.dir}/pages.json")); rows_of = {}; n = 0
    only = set((args.only or "").split(",")) - {""}; skip = set((args.skip or "").split(",")) - {""}       # pages collated with another packet carry another note

    def marks(pg):
        if pg not in rows_of:
            rows, bp = {}, f"{args.run}/readings_corrected/{pg}.json"
            R = json.load(open(bp, encoding="utf-8")) if os.path.exists(bp) else {"lines": []}
            for l in R["lines"]:
                l["_heldout"] = R.get("heldout")
                toks, c = S.row_text(l).split(), l.get("corrected") or {}
                ws = machine.words_of(l, cal) if (c.get("words") or (not c and l.get("nbest"))) else None
                rows[l["line"]] = ws if ws is not None and [w["tok"] for w in ws] == toks else [dict(tok=t, cls="M") for t in toks]
            rows_of[pg] = rows
        return rows_of[pg]

    for e in pages:
        ap = f"{args.applied}/{e['name']}.json"
        if e.get("run") != run or not os.path.exists(ap) or (only and e["name"] not in only) or e["name"] in skip:
            continue
        A = json.load(open(ap, encoding="utf-8"))
        assert A.get("run", run) == run, f"{ap} was made from run {A.get('run')}"
        if not A.get("collated", True):                         # only changed by the collation of a page whose rows it took in
            print(f"{e['file']}: not collated itself yet, left as it is"); continue
        there = A.get("applied_on_another_page", {}); link = lambda name: next((f"[page {x['page']}]({x['file']})" for x in pages if x["name"] == name), name)

        def word_at(t, name=e["name"]):
            ws = marks(t.get("pg") or name).get(t["row"]) or []
            w = ws[t["k"] - 1] if t.get("k") and 0 < t["k"] <= len(ws) else None
            return w if w is not None and w["tok"] == t["text"] else None

        text = collated_text(A["tokens"], word_at, struck=True)
        na = set(A.get("not_applicable", [])); mn = A.get("min_certainty", 60); cnt = collections.Counter(); table = []
        for ed in A["edits"]:
            st = "left as it was" if ed["op"] == "keep" else "could not be placed" if ed["src"] in na else "doubt only, not applied" if ed["cert"] < mn else "applied"
            cnt[(ed["op"], st)] += 1
            cell = lambda x: str(x).replace("|", "\\|").replace("\n", " ")
            table.append(f"| l{ed['row']:02d} | {WHAT.get(ed['op'], ed['op'])} | {cell(ed['where'])} | {cell(ed['text']) if ed['text'] else ''} | {ed['cert']} | {cell(ed['seen'])} | "
                         f"{st + (', in the text of ' + link(there[ed['src']]) if st == 'applied' and ed['src'] in there else '')} |")
        applied = sum(v for (op, st), v in cnt.items() if st == "applied"); fm = cnt[("formula", "applied")]
        left = sum(1 for t in A["tokens"] if not t["struck"] and "¤" in t["text"])
        sec = [f"{CO_MARK} (editor and collator passes)", "",
               f"A reader of the text alone listed the places that cannot be right as they stand; a second reader then went through every row of this page with the enlarged photograph, "
               f"the reading and those doubts, and wrote down what the paper shows otherwise (`scripts/ms1927/collate.py`, `config/editor.md`, `config/collation.md`).  "
               f"{applied} changes were applied, {fm} of them formulas read in place of a formula mark" + (f"; {left} formula marks are left unread" if left else "") + ".  "
               f"Changes below certainty {mn} are listed as doubts and not applied.  Rows and word positions are those of the list at the top of this page (`r08:13` in a target is word 13 of row l08)."
               + (f"  {sum(1 for x in A['edits'] if x['src'] in there)} of the changes are in rows that the writer's mark puts into the text of {', '.join(sorted({link(v) for v in there.values()}))}: "
                  f"they show in the running text there." if there else "")
               + (f"  The running text below also holds rows of {', '.join(link(x) for x in A['changed_by_the_collation_of'])}, taken in at the writer's mark, with the changes of that page's collation."
                  if A.get("changed_by_the_collation_of") else ""), "",
               "| row | what | where | text | certainty | what the collator saw | |", "|---|---|---|---|---|---|---|"] + table + [""] + second_reading_section(A)
        if A.get("marks_read"):                                 # scripts/ms1927/marks.py: the marks left went before two blind readers
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            import marks as MK
            sec += MK.marks_section(A)
        if A.get("arbiter"):                                    # scripts/ms1927/arbiter.py: two typed formulas at one place before a reader of the argument
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            import arbiter as AR
            sec += AR.arbiter_section(A)
        if A.get("arbiter_ink"):                                # the same before a reader who had the photographs too (H99)
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            import arbiter as AR
            sec += AR.arbiter_section(A, ink=True)
            for rec in A.get("arbiter_ink_more") or []:         # the page has places of a further round too (H100)
                sec += AR.arbiter_section(A, ink=True, rec=rec)
        if A.get("third_typing"):                               # scripts/ms1927/third.py: such formulas typed a third time by a reader who saw neither typing
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            import third as TH
            sec += TH.third_section(A)
        path = f"{args.dir}/{e['file']}"; doc = open(path, encoding="utf-8").read()
        heading = HEADING.search(doc)
        if not heading:
            raise ValueError(f"{path} lacks the running text heading")
        head = doc[:heading.start()]
        if CO_MARK in head:
            head = head[:head.index(CO_MARK)]
        if note:                                                # one more paragraph in the statement on top of the page
            lines = head.split("\n"); i0 = next((i for i, ln in enumerate(lines) if NOTE_TAG in ln), None)
            if i0 is not None:                                  # an earlier form of the note is replaced
                i1 = i0
                while i1 < len(lines) and lines[i1].startswith(">"):
                    i1 += 1
                del lines[i0:i1]
            last = max(i for i, ln in enumerate(lines[:12]) if ln.startswith(">"))
            lines[last + 1:last + 1] = ["> " + ln if ln.strip() else ">" for ln in note.split("\n")]
            head = "\n".join(lines)
        tail = [f"{RT_MARK} (machine reading, collated against the photograph; unreliable words left out as ⟨…⟩)", "",
                "In the writer's order, with the collator's changes of the section above: formulas as the collator typed them (`$…$`, LaTeX), `¤` for a formula not read, "
                "`[…?]` for a word or formula read with less certainty (also a word the image reader looked at and called unsure), "
                "text struck out on the paper at its place as ~~struck~~ (the running text of the whole notebook, `text.md`, leaves it out).", "", text, ""]
        open(path, "w", encoding="utf-8").write(head.rstrip("\n") + "\n\n" + "\n".join(sec) + "\n" + "\n".join(tail))
        e["collated"] = dict(applied=applied, formulas=fm, formula_marks_left=left, doubts=sum(v for (op, st), v in cnt.items() if st == "doubt only, not applied"),
                             not_placed=sum(v for (op, st), v in cnt.items() if st == "could not be placed"))
        e.pop("formulas_second", None)
        if A.get("second_formula_reading"):                      # scripts/ms1927/formula_check.py
            lf = [t["second"]["same"] for t in A["tokens"] if not t["struck"] and t.get("second") is not None and len(fnorm(t["text"]) or ()) >= SECOND_FROM]
            st = sum(1 for t in A["tokens"] if not t["struck"] and t.get("second") is not None and not t["second"]["same"] and len(fnorm(t["text"]) or ()) >= SECOND_FROM and settled(t))
            e["formulas_second"] = dict(by=A["second_formula_reading"]["by"], compared=len(lf), same=sum(lf), doubtful=len(lf) - sum(lf) - st)
            sty = sum(1 for t in A["tokens"] if not t["struck"] and (t.get("second") or {}).get("style_only") and not (t.get("third") or {}).get("settles") and not (t.get("third_typing") or {}).get("clears"))
            dvd = sum(1 for t in A["tokens"] if not t["struck"] and (t.get("second") or {}).get("divided") and t.get("k") is not None)
            ink = sum(1 for t in A["tokens"] if not t["struck"] and (t.get("seen") or {}).get("settles") and not (t.get("second") or {}).get("same", True))
            e["formulas_second"].update(**(dict(plain_by_the_rule_on_letter_style=sty) if sty else {}), **(dict(same_signs_divided_differently=dvd) if dvd else {}),
                                        **(dict(first_reading_found_in_the_ink=ink) if ink else {}))
            if A.get("third_look"):
                e["formulas_second"]["settled_by_third_look"] = st; e["formulas_third"] = dict(by=A["third_look"].get("by"), questions=len(A["third_look"].get("questions") or []))
        # Keep the original denominator even when upgrading an already collated
        # manifest. The running text can include several tokens inside one formula.
        if all(k in e for k in "HMLU"):
            e["confidence_words"] = sum(e[k] for k in "HMLU")
        e["words"] = len(text.split()); n += 1
        print(f"{e['file']}: {applied} changes applied ({fm} formulas), {e['collated']['doubts']} doubts, {left} formula marks left")
    json.dump(pages, open(f"{args.dir}/pages.json", "w"), indent=1, ensure_ascii=False)
    readme = f"{args.dir}/README.md"; A0, A1 = "<!-- collated pages: written by scripts/ms1927/collate.py edition -->", "<!-- /collated pages -->"
    if os.path.exists(readme) and A0 in open(readme, encoding="utf-8").read():
        doc = open(readme, encoding="utf-8").read(); co = [e for e in pages if e.get("collated")]
        rows = ["| page | no. | changes applied | of them formulas read | formula marks left | doubts listed, not applied |", "|---|---|---|---|---|---|"]
        rows += [f"| [{e['page']}]({e['file']}) | {e['number'] if e.get('number') is not None else ''} | {e['collated']['applied']} | {e['collated']['formulas']} | {e['collated']['formula_marks_left']} | {e['collated']['doubts']} |"
                 for e in sorted(co, key=lambda e: (e.get("number") is None, e.get("number") or 0, e["page"]))]
        tot = lambda k: sum(e["collated"][k] for e in co)
        block = [A0, f"{len(co)} of the {len(pages)} pages are collated so far: {tot('applied')} changes applied, {tot('formulas')} of them formulas read; "
                     f"{tot('formula_marks_left')} formula marks left unread; {tot('doubts')} doubts listed and not applied.", ""] + rows + [A1]
        open(readme, "w", encoding="utf-8").write(doc[:doc.index(A0)] + "\n".join(block) + doc[doc.index(A1) + len(A1):])
    print(n, "pages of", args.dir, "carry the collated text")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True); M = os.path.join(HERE, "annotations/ms1927/mapping.json")
    p = sub.add_parser("editor-packet"); p.add_argument("run"); p.add_argument("out"); p.add_argument("--numbers"); p.add_argument("--names")
    p.add_argument("--sub", default="readings_corrected_layout_survive"); p.add_argument("--map", default=M); p.add_argument("--append", action="store_true"); p.set_defaults(f=editor_packet)
    p = sub.add_parser("packet"); p.add_argument("run"); p.add_argument("out"); p.add_argument("--numbers"); p.add_argument("--names"); p.add_argument("--editor"); p.add_argument("--editor-rows")
    p.add_argument("--map", default=M); p.add_argument("--gallery", default=os.path.join(HERE, "data/ms1927/gallery"))
    p.add_argument("--notation", help="folder with notation_1.png, notation_2.png, notation.md (config/notation): added to the packet with a paragraph of the brief"); p.set_defaults(f=packet)
    p = sub.add_parser("apply"); p.add_argument("run"); p.add_argument("dirs"); p.add_argument("--out", required=True); p.add_argument("--min", type=int, default=60); p.add_argument("--map", default=M)
    p.add_argument("--moves", help="how moved words are treated: any of order,stay,source, or none (see apply); default order,source"); p.set_defaults(f=cmd_apply)
    p = sub.add_parser("edition"); p.add_argument("run"); p.add_argument("dir"); p.add_argument("--applied", required=True); p.add_argument("--note")
    p.add_argument("--only", help="page names, comma-separated: only these pages"); p.add_argument("--skip", help="page names, comma-separated: all but these"); p.set_defaults(f=cmd_edition)
    p = sub.add_parser("score"); p.add_argument("run"); p.add_argument("dirs"); p.add_argument("--blocks", required=True); p.add_argument("--min", type=int, default=60)
    p.add_argument("-v", action="store_true"); p.add_argument("--map", default=M); p.add_argument("--moves"); p.set_defaults(f=cmd_score)
    p = sub.add_parser("score-plan"); p.add_argument("plan"); p.add_argument("dirs"); p.add_argument("--min", type=int, default=60); p.set_defaults(f=cmd_score_plan)
    args = ap.parse_args()
    if getattr(args, "moves", None) is not None:
        a.moves = frozenset(x for x in args.moves.split(",") if x and x != "none")
    assert a.moves <= set(MOVES), f"--moves: any of {MOVES}, or none"; args.f(args)


if __name__ == "__main__":
    main()
