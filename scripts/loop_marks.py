#!/usr/bin/env python3
"""Formula marks that the edition's second pass left unread (`¤`), with what a reader of the scholar loop read there.

    python scripts/loop_marks.py [OUT.json]                      the loop's readings at unread marks, from the published ledgers
    python scripts/loop_marks.py packet DEST [--readers opus,sonnet --controls 8 --seed 83]    folders for readers who type what stands at a mark
    python scripts/loop_marks.py score DEST                      hidden controls and the answers at the unread marks
    python scripts/loop_marks.py publish DEST                    what the edition prints at each mark -> annotations/gaps2930/unread_marks_blind.json, text files beside it

Reads the published files only: annotations/gaps2930/pNNN.json (rows with a mark `¤` in their text) and the ledgers of the
scholar loop, annotations/scholar_loop/ms2930/ledger/cNN/{ledger.tsv, pageNNN/changes.tsv}.  A reading is taken where a
ledger line proposes, for that row, to put something at an unread mark (`rNN.K: ¤ → …` or `unread -> …`) and says that
the ink shows it; the wording and what the reader saw come from changes.tsv.  The edition prints these as proposals
in block G (src/edition/machine.py); the mark in the text stays, because no blind reader has typed the sign.
"""
import glob, json, os, re, shutil, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AT_MARK = r"r0*{row}(?:\.\d+\+?)?: *(?:¤|unread) *(?:→|->)"


def readings(pages, ledgers, changes):
    """pages: {page: {row: marks_left}}; ledgers: {(unit, line): [columns of ledger.tsv]}; changes: {(unit, page): [[row.word,
    kind, text, certainty, seen, line]]} -> [{page, row, reading, certainty, seen, ledger, verdict}], one for each
    change that a ledger line puts at an unread mark of a row that has one and calls shown by the ink."""
    out = []
    for (unit, page), rows in sorted(changes.items()):
        for c in rows:
            m = re.match(r"r0*(\d+)", c[0])
            if not m or len(c) < 6 or c[1] != "change":
                continue
            row = int(m.group(1)); led = ledgers.get((unit, c[5]))
            if not pages.get(page, {}).get(row) or led is None or len(led) < 10:
                continue
            if re.search(AT_MARK.format(row=row), led[7]) and led[8].startswith("shown"):
                out.append(dict(page=page, row=row, reading=c[2], certainty=int(c[3]) if c[3].isdigit() else None, seen=c[4],
                                ledger=f"{unit} {c[5]}", verdict=led[9]))
    return sorted(out, key=lambda x: (x["page"], x["row"]))


def tokens(text):
    """The items of a printed row: a formula (with its doubt brackets) is one item, a word is one."""
    return re.findall(r"\[?\$[^$]*\$\??\]?|[^\s$]+", re.sub(r"<sup>\?</sup>", "", text or ""))


def proposals(texts, noted, ledgers, changes, marks):
    """What the ledgers propose in rows of the second pass beside the readings at unread marks.  texts: {page: {row:
    printed text}}; noted: {page: the page's scholar note}; marks: {(page, row)} that have a reading at a mark.
    -> [{page, row, at, kind, text, certainty, seen, ledger, wording, ink, verdict}] for every `change` or `open` line of
    a changes.tsv at such a row.  Left out: a row the page's scholar note already names; a change the row already shows
    at that item; the taking out of a word that the ledger names and the row no longer has (the row was built again
    since).  The ledger counts the items of a row in its own way, so an item number is used only where it fits."""
    out = []
    for (unit, page), rows in sorted(changes.items()):
        for c in rows:
            m = re.match(r"r0*(\d+)\.(\d+)(\+?)", c[0])
            if not m or len(c) < 6 or c[1] not in ("change", "open"):
                continue
            row, k, plus = int(m.group(1)), int(m.group(2)) - 1, bool(m.group(3)); text = texts.get(page, {}).get(row)
            if text is None or (page, row) in marks or re.search(rf"\bl{row:02d}\b|\brow {row}\b", noted.get(page, "")):
                continue
            toks = tokens(text); new = c[2].strip(); bare = lambda t: t.strip("[]?").rstrip(".,;:")
            L = re.search(r"L\d+", c[5]); led = ledgers.get((unit, L.group(0))) if L else None
            was = re.search(re.escape(c[0]) + r": *(.+?) *(?:→|->)", led[7]) if led and len(led) > 7 else None
            if (plus and any(bare(t) == bare(new) for t in toks[k + 1:k + 3])) or (not plus and new != "-" and k < len(toks) and bare(toks[k]) == bare(new)) \
                    or (new == "-" and was and not any(bare(t) == bare(was.group(1)) for t in toks)):
                continue
            out.append(dict(page=page, row=row, at=c[0], kind=c[1], text=new, certainty=int(c[3]) if c[3].isdigit() else None, seen=c[4], ledger=f"{unit} {c[5]}",
                            wording=led[7] if led and len(led) > 7 else None, ink=led[8] if led and len(led) > 8 else None, verdict=led[9] if led and len(led) > 9 else None))
    return sorted(out, key=lambda x: (x["page"], x["row"], x["at"]))


def load():
    pages = {}
    for f in sorted(glob.glob(f"{HERE}/annotations/gaps2930/p*.json")):
        d = json.load(open(f, encoding="utf-8")); p = int(re.search(r"p(\d+)\.json$", f).group(1))
        pages[p] = {int(r): v["text"].count("¤") for r, v in d["rows"].items() if "¤" in v["text"]}   # by the text: two marks glued to a quotation mark are not in `marks_left`
    ledgers, changes = {}, {}
    for f in sorted(glob.glob(f"{HERE}/annotations/scholar_loop/ms2930/ledger/c*/ledger.tsv")):
        unit = os.path.basename(os.path.dirname(f))
        for ln in open(f, encoding="utf-8"):
            c = ln.rstrip("\n").split("\t")
            if re.fullmatch(r"L\d+", c[0]):
                ledgers[(unit, c[0])] = c
        for g in sorted(glob.glob(f"{os.path.dirname(f)}/page*/changes.tsv")):
            p = int(re.search(r"page(\d+)", g).group(1))
            changes[(unit, p)] = [ln.rstrip("\n").split("\t") for ln in open(g, encoding="utf-8") if ln.strip()]
    return pages, ledgers, changes


RESERVED = {25, 45, 64, 85, 91, 113}              # the test pages of 1929/30: in no packet


def clean(text):
    """A row as the edition prints it, for a reader's sheet: the raised question mark as `(?)`."""
    return text.replace("<sup>?</sup>", "(?)")


def controls(rows_by_page, asked_pages, n, rng, short=lambda f: True):
    """[(page, row, k)]: up to n rows of the pages that have an asked mark, at most two a page, in which the k-th typed
    formula is taken out and a mark put in its place.  A row qualifies if it has no mark left, no doubtful formula, no
    struck text, and its typed formulas are exactly the `$…$` pieces of its text; the formula taken out must be short
    (the function `short`), as what stands at an unread mark usually is."""
    cand = []
    for p in sorted(asked_pages):
        for r, v in sorted(rows_by_page.get(p, {}).items()):
            at = v.get("at_marks") or []
            if v.get("marks_left") or v.get("doubtful_formulas") or "~~" in v["text"] or not at or re.findall(r"\$[^$]*\$", v["text"]) != at:
                continue
            ks = [k for k, f in enumerate(at) if short(f)]
            if ks:
                cand.append((p, int(r), rng.choice(ks)))
    rng.shuffle(cand); out = []; per = {}
    for p, r, k in cand:
        if len(out) < n and per.get(p, 0) < 2:
            out.append((p, r, k)); per[p] = per.get(p, 0) + 1
    return sorted(out)


CONTEXT = """
## In this folder: the rows above and below

`rows.md` also gives, for each row, the rows above and below it as they have been typed (words in the reading we
have, formulas in `$…$`).  Their ink is accounted for.  A formula that is typed in one of them, or elsewhere in the
row itself, is not what the mark stands for, even if it is the formula nearest to the place.  A `¤` in a
neighbouring row is that row's own place, not yours.  The typed words can be wrong in detail; the order counts.

Some of the marks in this folder stand where nothing is written that is not already typed.  If at the place of the
mark you find only shorthand, or only ink that the row or a neighbouring row already has, answer `nothing` and say
in the last column what stands there.
"""


def first_reading(page, cache={}):
    """{row: text} of the rows of a page that the edition prints with the first reading (block E, machine proposals)."""
    if not cache:
        import csv
        cache[0] = {}
        for r in csv.DictReader(open(f"{HERE}/transcription/machine_readings.tsv", encoding="utf-8"), delimiter="\t"):
            cache.setdefault(int(r["page"]), {})[int(r["line"])] = clean(r["proposal"])
    return cache.get(page, {})


def page_rows(page, rows_by_page, first=True):
    """{row: text} of a page as it is typed: rows of the second pass as the edition prints them, rows with a
    transcription in the transcriber's words with the formulas typed, and (first) the other rows as the first
    reading has them.  Without these a reader of a row lacks neighbours that the edition prints: 224 of 595
    first-reading rows on 61 pages, among them the words that name the operation at page 106 row 15 (the other
    worker's note 85)."""
    sys.path[:0] = [f"{HERE}/scripts/ms1927", f"{HERE}/scripts", f"{HERE}/src", HERE]
    import alignfmt, gaps2930
    from formulas import macros_of
    global _M
    if _M is None:
        _M = macros_of(open(f"{HERE}/PB-MathLog27-30.tex", encoding="utf-8").read())
    out = {int(r): clean(v["text"]) for r, v in rows_by_page.get(page, {}).items()}
    al = alignfmt.load(page) or {}; blk = alignfmt.block_of(page) if al else None
    for lid, rec in sorted(al.items()):
        if lid not in out and isinstance(rec["spec"], list):
            toks = [blk["tokens"][i] for i in rec["spec"] if i < len(blk["tokens"])]
            if toks:
                out[lid] = gaps2930.expert_text(toks, lambda tex: "$" + tex + "$", _M)
    for f in sorted(glob.glob(f"{HERE}/annotations/gaps2930/unread_marks_blind*.json")):          # what an earlier round printed at a mark
        for m in json.load(open(f, encoding="utf-8"))["marks"]:
            if m["page"] == page and m.get("printed") and m.get("old") in (None, "¤") and out.get(m["row"], "").count("¤") == 1:
                out[m["row"]] = re.sub(r"¤(\(\?\))?", lambda _: m["printed"], out[m["row"]])
    if first and page not in RESERVED:
        for r, t in first_reading(page).items():
            out.setdefault(r, t)
    return out


def planted(rows_by_page, pages, n, rng, taken):
    """[(page, row, text)]: up to n rows of the given pages, at most one a page, with a mark put between two words where
    the second pass found no formula.  The right answer there is `nothing`.  A row qualifies if it has no mark, no
    doubtful item, no struck text and four or more words."""
    cand = []
    for p in sorted(pages):
        for r, v in sorted(rows_by_page.get(p, {}).items()):
            if (p, int(r)) in taken or "¤" in v["text"] or v.get("doubtful_formulas") or "~~" in v["text"] or "[" in v["text"]:
                continue
            it = list(re.finditer(r"\$[^$]*\$|[^\s$]+", v["text"])); gaps = [i for i in range(1, len(it)) if "$" not in it[i - 1].group(0) and "$" not in it[i].group(0)]
            if sum("$" not in m.group(0) for m in it) >= 4 and gaps:
                i = rng.choice(gaps); cand.append((p, int(r), v["text"][:it[i].start()] + "¤ " + v["text"][it[i].start():]))
    rng.shuffle(cand); out = []; seen = set()
    for p, r, t in cand:
        if len(out) < n and p not in seen:
            out.append((p, r, t)); seen.add(p)
    return sorted(out)


def with_mark(text, k):
    """The row's text with its k-th `$…$` replaced by the mark; (text, the formula taken out)."""
    parts = list(re.finditer(r"\$[^$]*\$", text)); m = parts[k]
    return text[:m.start()] + "¤" + text[m.end():], m.group(0)


def norm(answer):
    """An answer or a formula for comparison: (`nothing` | `cannot read` | the tuple of its signs)."""
    global _M
    if _M is None:
        sys.path[:0] = [f"{HERE}/scripts/ms1927", f"{HERE}/scripts", f"{HERE}/src", HERE]
        from formulas import macros_of
        _M = macros_of(open(f"{HERE}/PB-MathLog27-30.tex", encoding="utf-8").read())
    from formulas import fnorm, expand
    w = re.sub(r"[„“”\"‚‘]", " ", answer).strip().strip("`").strip()          # a quotation mark beside the mark is in the row already
    if w.lower().rstrip(".") in ("nothing", "cannot read"):
        return w.lower().rstrip(".")
    return tuple(fnorm(expand(w.replace("$", " ").strip().rstrip("."), _M)) or ())


_M = None


def cmd_packet(a):
    """packet DEST: folders for readers who type what stands at a mark.  Every unread mark of the edition outside the
    test pages, and hidden controls: rows of the same pages with one typed formula replaced by a mark."""
    import random
    from PIL import Image, ImageDraw
    import letter_locate as LL
    rng = random.Random(a.seed); rows_by_page = {}
    for f in sorted(glob.glob(f"{HERE}/annotations/gaps2930/p*.json")):
        p = int(re.search(r"p(\d+)\.json$", f).group(1))
        if p not in RESERVED:
            rows_by_page[p] = json.load(open(f, encoding="utf-8"))["rows"]
    without = set(filter(None, (a.without or "").split(",")))
    only = set(filter(None, (a.only or "").split(",")))
    asked = sorted((p, int(r)) for p, rows in rows_by_page.items() for r, v in rows.items() if v["text"].count("¤") == 1 and f"p{p:03d}_l{int(r):02d}" not in without
                   and (not only or f"p{p:03d}_l{int(r):02d}" in only))
    extra = json.load(open(a.extra, encoding="utf-8")) if a.extra else []
    for e in extra:                                  # a typed item of a row asked about as if it were a mark
        assert rows_by_page[e["page"]][f"{e['row']:02d}"]["text"].count(e["old"]) == 1 and e["page"] not in RESERVED, e
    taken = set(asked) | {(e["page"], e["row"]) for e in extra}
    ctl = [c for c in controls(rows_by_page, {p for p, _ in taken}, a.controls + len(extra), rng, short=lambda f: 1 <= len(norm(f)) <= 6) if c[:2] not in taken][:a.controls]
    places = [dict(page=p, row=r, name=f"p{p:03d}_l{r:02d}", kind="asked", text=clean(rows_by_page[p][f"{r:02d}"]["text"]), key=None) for p, r in asked]
    for e in extra:
        places.append(dict(page=e["page"], row=e["row"], name=f"p{e['page']:03d}_l{e['row']:02d}", kind="asked", key=None, old=e["old"], loop=e.get("loop"),
                           text=clean(rows_by_page[e["page"]][f"{e['row']:02d}"]["text"].replace(e["old"], "¤"))))
    for p, r, k in ctl:
        t, key = with_mark(rows_by_page[p][f"{r:02d}"]["text"], k)
        places.append(dict(page=p, row=r, name=f"p{p:03d}_l{r:02d}", kind="control", text=clean(t), key=key))
    for p, r, t in (planted(rows_by_page, {p for p, _ in taken}, a.planted, rng, taken | {c[:2] for c in ctl}) if a.planted else []):
        places.append(dict(page=p, row=r, name=f"p{p:03d}_l{r:02d}", kind="control", text=clean(t), key="nothing", planted=True))
    places.sort(key=lambda x: (x["page"], x["row"])); os.makedirs(a.dest, exist_ok=False); names = a.readers.split(",")
    shown = {(x["page"], x["row"]): x["text"] for x in places}; typed = {}
    md = ["# The rows", ""]
    for x in places:
        img = Image.open(f"{HERE}/data/pages/p{x['page']:03d}.png")
        box, (ry0, ry1) = LL.band(f"{HERE}/data/lines/p{x['page']:03d}.json", x["row"], img.size, above=a.above, below=a.below)
        f = 1500 / img.size[0]; ov = img.crop(box).convert("RGB").resize((1500, max(1, round((box[3] - box[1]) * f))), Image.LANCZOS); d = ImageDraw.Draw(ov)
        y0, y1 = (ry0 - box[1]) * f, (ry1 - box[1]) * f
        for xs in ((0, 16, 0), (1500, 1484, 1500)):                      # two wedges at each edge: the band of the row
            d.polygon([(xs[0], y0 - 9), (xs[1], y0), (xs[2], y0 + 9)], fill="black"); d.polygon([(xs[0], y1 - 9), (xs[1], y1), (xs[2], y1 + 9)], fill="black")
        ts = LL.tiles(img.size[0]); pics = {f"{x['name']}_overview.png": ov}
        for t, (tx0, tx1) in enumerate(ts, 1):
            pics[f"{x['name']}_t{t}.png"] = LL.draw_tile(img, (tx0, box[1], tx1, box[3]), [], False)
        for n in names:
            os.makedirs(f"{a.dest}/{n}", exist_ok=True)
            for fn, im in pics.items():
                im.save(f"{a.dest}/{n}/{fn}")
        if a.context:
            if x["page"] not in typed:
                typed[x["page"]] = page_rows(x["page"], rows_by_page)
            near = lambda rr: [f"    l{r:02d}: {shown.get((x['page'], r), typed[x['page']][r])}" for r in rr if r in typed[x["page"]]]
            up, down = near(range(x["row"] - a.context, x["row"])), near(range(x["row"] + 1, x["row"] + a.context + 1))
            md += [f"## {x['name']}", ""] + (["The rows above, as typed:", ""] + up + [""] if up else []) + ["The row asked about (`¤` is the place):", "", f"    l{x['row']:02d}: {x['text']}", ""] \
                + (["The rows below, as typed:", ""] + down + [""] if down else [])
        else:
            md += [f"## {x['name']}", "", "The row as typed (`¤` is the place asked about):", "", f"    {x['text']}", ""]
        md += [
               f"Pictures: `{x['name']}_overview.png`; tiles " + ", ".join(f"`{x['name']}_t{t}.png` (x {x0} to {x1})" for t, (x0, x1) in enumerate(ts, 1)) + ".",
               f"The row's own ink lies between about y = {ry0} and y = {ry1}; the pictures show from y = {box[1]} to y = {box[3]}.", ""]
    for n in names:
        open(f"{a.dest}/{n}/rows.md", "w", encoding="utf-8").write("\n".join(md) + "\n")
        open(f"{a.dest}/{n}/TASK.md", "w", encoding="utf-8").write(open(f"{HERE}/config/unread_mark.md", encoding="utf-8").read() + (CONTEXT if a.context else ""))
        for fn in ("notation.md", "notation_1.png", "notation_2.png"):
            shutil.copy(f"{HERE}/config/notation/{fn}", f"{a.dest}/{n}/{fn}")
    json.dump(dict(seed=a.seed, places=places), open(f"{a.dest}/host-only.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    kinds = [("planted" if x.get("planted") else "formula") for x in places if x["kind"] == "control"]
    print(f"places: {len(places)} (asked {len(asked) + len(extra)}, hidden controls {len(kinds)}" + (f": {kinds.count('formula')} with a formula taken out, {kinds.count('planted')} with a mark where "
          f"nothing stands; asked: {len(asked)} marks, {len(extra)} typed items" if a.planted or extra else "") + f") on {len({x['page'] for x in places})} pages; readers: {len(names)}; pictures a place: {len(pics)}")


def read_answers(path, names):
    out = {}
    if os.path.exists(path):
        for ln in open(path, encoding="utf-8"):
            c = ln.rstrip("\n").split("\t")
            if len(c) >= 2 and c[0].strip() in names:
                out[c[0].strip()] = (c[1].strip(), c[2].strip() if len(c) > 2 else "", c[3].strip() if len(c) > 3 else "")
    return out


def cmd_score(a):
    """score DEST: for each reader the hidden controls typed as the edition has them; for each asked mark the readers'
    answers, whether they are the same, and whether they are the reading of the scholar loop (unread_marks.json)."""
    host = json.load(open(f"{a.dest}/host-only.json", encoding="utf-8")); places = host["places"]; names = {x["name"] for x in places}
    readers = sorted(n for n in os.listdir(a.dest) if os.path.isdir(f"{a.dest}/{n}"))
    ans = {n: read_answers(f"{a.dest}/{n}/answers.tsv", names) for n in readers}
    loop = {(x["page"], x["row"]): x for x in json.load(open(f"{HERE}/annotations/scholar_loop/ms2930/unread_marks.json", encoding="utf-8"))["readings"]}
    score = dict(readers={}, asked=[])
    for n in readers:
        ctl = [x for x in places if x["kind"] == "control"]
        right = [x["name"] for x in ctl if x["name"] in ans[n] and norm(ans[n][x["name"]][0]) == norm(x["key"])]
        pl = [x for x in ctl if x.get("planted")]; plr = [x["name"] for x in pl if x["name"] in right]
        kinds = [("nothing" if norm(v[0]) == "nothing" else "cannot read" if norm(v[0]) == "cannot read" else "typed") for k, v in ans[n].items()]
        score["readers"][n] = dict(answers=len(ans[n]), controls=len(ctl), controls_right=len(right), controls_missed=sorted(set(x["name"] for x in ctl) - set(right)),
                                   formula_controls=len(ctl) - len(pl), formula_controls_right=len(right) - len(plr), planted_controls=len(pl), planted_controls_right=len(plr),
                                   typed=kinds.count("typed"), nothing=kinds.count("nothing"), cannot_read=kinds.count("cannot read"))
        if pl:
            print(f"{n}: formula taken out, typed as the edition has it: {len(right) - len(plr)} of {len(ctl) - len(pl)}; mark where nothing stands, answered nothing: {len(plr)} of {len(pl)}")
        print(f"{n}: answers {len(ans[n])} of {len(places)}; hidden controls typed as the edition has them: {len(right)} of {len(ctl)}; typed {kinds.count('typed')}, nothing {kinds.count('nothing')}, cannot read {kinds.count('cannot read')}")
    inks = {}
    for x in places:
        if x["kind"] != "asked":
            continue
        got = {n: ans[n].get(x["name"], ("", "", "")) for n in readers}; nn = {n: norm(v[0]) if v[0] else None for n, v in got.items()}
        typed = [v for v in nn.values() if isinstance(v, tuple) and v]; lp = dict(reading=x["loop"]) if x.get("loop") else loop.get((x["page"], x["row"]))
        spots = [place_of(v[2]) for v in got.values()]
        if x["page"] not in inks:
            inks[x["page"]] = page_ink(x["page"])
        row = dict(name=x["name"], answers={n: dict(answer=v[0], certainty=v[1]) for n, v in got.items()},
                   same_place=same_place(spots[0], spots[1], inks[x["page"]]) if len(spots) == 2 else None,
                   readers_alike=len(typed) == len(readers) and len(set(typed)) == 1, loop=lp["reading"] if lp else None,
                   as_the_loop=sorted(n for n, v in nn.items() if lp and v == norm(lp["reading"])))
        score["asked"].append(row)
        print(f"{x['name']}: " + "; ".join(f"{n} {v[0] or '-'} ({v[1] or '-'})" for n, v in got.items()) + f" | alike: {'yes' if row['readers_alike'] else 'no'}"
              + ("" if row["same_place"] is not False else " | NOT AT THE SAME INK")
              + (f" | the row has {x['old']}" if x.get("old") else "")
              + (f" | loop {lp['reading']}: as the loop {', '.join(row['as_the_loop']) or 'none'}" if lp else " | no loop reading"))
    json.dump(score, open(f"{a.dest}/score.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)


MODELS = {"opus": "claude-opus-5-6", "sonnet": "claude-sonnet-5-6"}


def place_of(note):
    """The place a reader names at the head of a note, `(x, y)` with numbers or ranges `a-b`: (x0, y0, x1, y1), or None."""
    m = re.match(r"\s*\(\s*(\d{1,4})(?:\s*[-–]\s*(\d{1,4}))?\s*,\s*(\d{1,4})(?:\s*[-–]\s*(\d{1,4}))?", note or "")
    if not m:
        return None
    x0, x1, y0, y1 = int(m.group(1)), int(m.group(2) or m.group(1)), int(m.group(3)), int(m.group(4) or m.group(3))
    return (min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))


def ink_at(mask_stats, box, reach=30):
    """The piece of ink a place lies on: the label of the connected piece nearest to the middle of the place, within
    `reach` pixels of it; None if there is none.  mask_stats = (labels, stats) of the page's ink."""
    import numpy as np
    lab, st = mask_stats
    cx, cy = (box[0] + box[2]) // 2, (box[1] + box[3]) // 2
    y0, y1, x0, x1 = max(0, cy - reach), min(lab.shape[0], cy + reach + 1), max(0, cx - reach), min(lab.shape[1], cx + reach + 1)
    win = lab[y0:y1, x0:x1]
    ys, xs = np.nonzero(win)
    if not len(ys):
        return None
    k = int(np.argmin((ys + y0 - cy) ** 2 + (xs + x0 - cx) ** 2))
    return int(win[ys[k], xs[k]])


POINT_DX, POINT_DY = 25, 35


def same_place(a, b, mask_stats=None, pad=40):
    """Do two readers' places name the same ink?  None if a place is not given.  Two single places (x, y): True if
    they lie within 25 pixels across and 35 down, and nothing else counts, since neighbouring letters of a formula
    lie some 60 pixels apart and a cancelling stroke can join four lines into one piece of ink (the other worker's
    note 99, measured against hand-set centres on pages 122 and 123).  A place given as a range: True if the two,
    each widened by `pad`, meet, or (with the page's ink) both lie on one piece of ink; not tested on its own yet.
    Two answers are two readings of one sign only if this holds: at page 67 row 1 the readers of H84 typed two
    letters at two signs 125 pixels apart, and the second was the next word (note 86)."""
    if a is None or b is None:
        return None
    point = lambda q: q[0] == q[2] and q[1] == q[3]
    if point(a) and point(b):                                 # two single places: the tolerance of the letter locator, whatever the ink
        return abs(a[0] - b[0]) <= POINT_DX and abs(a[1] - b[1]) <= POINT_DY
    if a[0] - pad <= b[2] + pad and b[0] - pad <= a[2] + pad and a[1] - pad <= b[3] + pad and b[1] - pad <= a[3] + pad:
        return True
    if mask_stats is not None:
        ia, ib = ink_at(mask_stats, a), ink_at(mask_stats, b)
        return ia is not None and ia == ib
    return False


def page_ink(page):
    """(labels, stats) of the connected pieces of ink of a page of 1929/30, or None without the page picture."""
    path = f"{HERE}/data/pages/p{page:03d}.png"
    if not os.path.exists(path):
        return None
    import cv2
    sys.path[:0] = [f"{HERE}/src", HERE]
    from ink import darkness, ink_mask
    n, lab, st, _ = cv2.connectedComponentsWithStats(ink_mask(darkness(cv2.cvtColor(cv2.imread(path), cv2.COLOR_BGR2RGB))), connectivity=8)
    return lab, st


def within(run, seq):
    """Is `run` a contiguous part of `seq` (tuples of signs)?"""
    return any(tuple(seq[i:i + len(run)]) == tuple(run) for i in range(len(seq) - len(run) + 1))


def decide(answers, loop, near, counting):
    """What the edition does at an unread mark after the round.  answers {reader: answer}; loop: what a reader of the
    scholar loop read there with the ink, or None; near: for the row itself, the row above and the row below, the signs
    of the formulas the edition has typed there, in order (one tuple a row); counting: the readers who passed the
    hidden controls.  -> (decision, what is printed at the mark or None, why).
    A mark the loop read: printed if all counting readers (two or more) typed the same, doubtful if one did.  Another
    mark: doubtful if all typed the same, unless that is a run of four or more signs the edition already has in the
    same or a neighbouring row (the readers typed that row's ink)."""
    typed = {n: norm(answers.get(n) or "nothing") for n in counting}
    typed = {n: v for n, v in typed.items() if isinstance(v, tuple) and v}
    if loop:
        same = sorted(n for n, v in typed.items() if v == norm(loop))
        text = loop if loop.startswith("$") else loop.strip().rstrip(".").strip()
        if len(counting) >= 2 and len(same) == len(counting):
            return "printed", text, "both readers typed what the reader of the loop read"
        if same:
            return "printed as doubtful", f"[{text}?]", "one of the two readers typed what the reader of the loop read"
        return "the mark stays", None, "neither reader typed what the reader of the loop read"
    if len(counting) >= 2 and len(typed) == len(counting) and len(set(typed.values())) == 1:
        run = next(iter(typed.values()))
        if len(run) >= 4 and any(within(run, seq) for seq in near):
            return "the mark stays", None, "both readers typed a formula that the edition already has in this row or in the row above or below"
        return "printed as doubtful", f"[{answers[sorted(counting)[0]].strip()}?]", "both readers typed it; no reader who had the argument has read this mark"
    return "the mark stays", None, "the two readers did not type the same"


def decide2(answers, loop, now, near, counting, same_ink=None):
    """The rule of the round in which the readers also had the typed rows above and below (H84).  now: what the row
    prints at the place, or None for an unread mark; loop: what a reader of the scholar loop read there, `-` if that
    reader found nothing of the row's own, None if there is no proposal.  -> (decision, printed or None, why);
    printed is "" where the item is taken out."""
    vals = {n: norm(answers.get(n) or "cannot read") for n in counting}
    typed = {n: v for n, v in vals.items() if isinstance(v, tuple) and v}; two = len(counting) >= 2
    nothing = two and all(v == "nothing" for v in vals.values())
    alike = two and len(typed) == len(counting) and len(set(typed.values())) == 1
    stays = "the row stays as it is" if now is not None else "the mark stays"
    if same_ink is False:                                     # before any action: two alike answers at two places are not two readings of one sign
        return stays, None, "the two readers did not look at the same ink: to be asked again with the place given"
    if loop == "-":
        return ("taken out", "", "both readers found nothing of the row's own at the place, as the reader of the loop had") if nothing else \
               (stays, None, "the readers did not both find nothing of the row's own there")
    if loop:
        loop = loop.strip().lstrip("„“”\"‚‘")
        same = sorted(n for n, v in typed.items() if v == norm(loop)); text = loop if loop.startswith("$") else loop.strip().rstrip(".").strip()
        if two and len(same) == len(counting):
            return "printed", text, "both readers typed what the reader of the loop read"
        if now is None and same:
            return "printed as doubtful", f"[{text}?]", "one of the two readers typed what the reader of the loop read"
        if now is not None and alike and next(iter(typed.values())) == norm(now):
            return stays, None, "both readers typed what the row has"
        return stays, None, "one of the two readers typed what the reader of the loop read" if same else "neither reader typed what the reader of the loop read"
    if nothing:
        return "taken out", "", "both readers found nothing of the row's own at the mark"
    if alike:
        run = next(iter(typed.values()))
        if len(run) >= 4 and any(within(run, seq) for seq in near):
            return stays, None, "both readers typed a formula that the edition already has in this row or in the row above or below"
        return "printed as doubtful", f"[{answers[sorted(counting)[0]].strip()}?]", "both readers typed it; no reader who had the argument has read this mark"
    return stays, None, "the two readers did not answer the same"


INTRO_H84 = ("Two readers ({models}), each alone, got the row with a mark at the place asked about, the rows above and below as typed, and the photograph of the row; they had no "
             "ledger and no argument, and typed what stands at the place or answered `nothing` (only shorthand, or ink that is already typed).  Hidden controls among their rows: "
             "{controls}.  A place where a reader of the scholar loop had read something is printed so if both typed the same (an unread mark also, as doubtful, if one did); "
             "where that reader found nothing of the row's own, the item is taken out if both answered `nothing`.  An unread mark without such a reading is printed as doubtful "
             "if both typed the same and that is not a formula of a neighbouring row, and taken out if both answered `nothing`.  Otherwise nothing changes.")


def cmd_publish(a):
    """publish DEST: the round's outcome for the edition (annotations/gaps2930/unread_marks_blind.json) and its text
    files (no pictures) under annotations/gaps2930/unread_marks_NAME/."""
    host = json.load(open(f"{a.dest}/host-only.json", encoding="utf-8")); score = json.load(open(f"{a.dest}/score.json", encoding="utf-8"))
    names = {x["name"] for x in host["places"]}; readers = sorted(score["readers"])
    h84 = a.rule == "h84"
    passed = lambda v: (v["formula_controls_right"] >= a.min_controls and v["planted_controls_right"] >= a.min_planted) if h84 else v["controls_right"] >= a.min_controls
    counting = [n for n in readers if passed(score["readers"][n])]
    ans = {n: read_answers(f"{a.dest}/{n}/answers.tsv", names) for n in readers}
    loop = {(x["page"], x["row"]): x for x in json.load(open(f"{HERE}/annotations/scholar_loop/ms2930/unread_marks.json", encoding="utf-8"))["readings"]}
    marks = []; tally = {}
    for x in host["places"]:
        if x["kind"] != "asked":
            continue
        rows = json.load(open(f"{HERE}/annotations/gaps2930/p{x['page']:03d}.json", encoding="utf-8"))["rows"]
        near = [sum((norm(f) for f in re.findall(r"\$[^$]*\$", rows[k]["text"])), ()) for k in (f"{x['row'] + d:02d}" for d in (-1, 0, 1)) if k in rows]
        lp = dict(reading=x["loop"], certainty=None, ledger=None) if x.get("loop") else loop.get((x["page"], x["row"]))
        if h84:
            located = {q["name"]: q.get("same_place") for q in score.get("asked", [])}       # as `score` found it: score again if a note changes
            decision, printed, why = decide2({n: ans[n].get(x["name"], ("",))[0] for n in readers}, lp["reading"] if lp else None, x.get("old"), near, counting,
                                             same_ink=located.get(x["name"]) if len(counting) == 2 else None)
        else:
            decision, printed, why = decide({n: ans[n].get(x["name"], ("",))[0] for n in readers}, lp["reading"] if lp else None, near, counting)
        tally[decision] = tally.get(decision, 0) + 1
        marks.append(dict(page=x["page"], row=x["row"], **(dict(old=x.get("old") or "¤", now=x.get("old")) if h84 else {}),
                          loop=dict(reading=lp["reading"], certainty=lp["certainty"], ledger=lp["ledger"]) if lp else None,
                          answers={n: dict(zip(("answer", "certainty", "note"), ans[n].get(x["name"], ("", "", "")))) for n in readers},
                          decision=decision, printed=printed, why=why))
    name = os.path.basename(os.path.normpath(a.dest)); pub = f"{HERE}/annotations/gaps2930/unread_marks_{name}"
    for n in readers:
        os.makedirs(f"{pub}/{n}", exist_ok=True)
        for fn in ("answers.tsv", "done.txt"):
            shutil.copy(f"{a.dest}/{n}/{fn}", f"{pub}/{n}/{fn}")
    shutil.copy(f"{a.dest}/{readers[0]}/rows.md", f"{pub}/rows.md"); shutil.copy(f"{a.dest}/score.json", f"{pub}/score.json")
    json.dump(dict(what="which rows were asked and which were hidden controls, with the formula the edition has at a control's mark (kept from the readers during the round)",
                   seed=host["seed"], places=[{k: x[k] for k in ("name", "kind", "key", "old", "loop", "planted") if k in x} for x in host["places"]]), open(f"{pub}/places.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    out = dict(what="The formula marks that the second pass of the edition of 1929/30 left unread, as two readers typed them who had the row as printed with its mark and the "
                    "photograph of the row, and neither the argument nor the reading of the scholar loop; with what the edition prints at each mark.",
               written_by="scripts/loop_marks.py publish", notebook=a.notebook, brief="config/unread_mark.md", files=os.path.relpath(pub, HERE), file=os.path.basename(a.out),
               readers={n: MODELS.get(n, n) for n in readers}, counting=counting,
               controls={n: [score["readers"][n]["controls_right"], score["readers"][n]["controls"]] for n in readers},
               **(dict(intro=INTRO_H84.format(models=", ".join(MODELS.get(n, n) for n in readers), controls="; ".join(
                   f"{MODELS.get(n, n)} typed {score['readers'][n]['formula_controls_right']} of {score['readers'][n]['formula_controls']} formulas that had been taken out as the edition has "
                   f"them and answered `nothing` at {score['readers'][n]['planted_controls_right']} of {score['readers'][n]['planted_controls']} marks put where nothing stands" for n in readers)))
                  if h84 else {}),
               rule="decide2 in scripts/loop_marks.py (see intro)" if h84 else "A mark that a reader of the scholar loop read with the ink (annotations/scholar_loop/ms2930/unread_marks.json): printed as that reader read it if both "
                    "readers typed the same, as doubtful if one did.  Another mark: printed as doubtful if both typed the same, unless what they typed is a run of four or "
                    "more signs that the edition already has in the same row or in the row above or below.  Otherwise the mark stays.", marks=marks)
    json.dump(out, open(a.out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"marks: {len(marks)}; " + ", ".join(f"{k}: {v}" for k, v in sorted(tally.items())) + f"; counting readers: {', '.join(counting)} -> {os.path.relpath(a.out, HERE)}, {os.path.relpath(pub, HERE)}/")
    for m in marks:
        print(f"  p{m['page']:03d} l{m['row']:02d}: {m['decision']}" + (f" {m['printed']}" if m["printed"] else "") + f" ({m['why']})")


def main():
    import argparse
    if len(sys.argv) > 1 and sys.argv[1] in ("packet", "score", "publish"):
        ap = argparse.ArgumentParser(); sub = ap.add_subparsers()
        p = sub.add_parser("packet"); p.add_argument("dest"); p.add_argument("--readers", default="opus,sonnet"); p.add_argument("--controls", type=int, default=8)
        p.add_argument("--seed", type=int, default=83); p.add_argument("--above", type=int, default=120); p.add_argument("--below", type=int, default=120)
        p.add_argument("--only", help="ask only these rows with a mark, comma-separated names pNNN_lLL")
        p.add_argument("--extra", help="JSON list of {page, row, old, loop}: a typed item `old` of a second-pass row asked about as if it were a mark; loop: what the scholar loop proposes there (`-`: nothing)")
        p.add_argument("--planted", type=int, default=0, help="hidden controls with a mark where nothing stands")
        p.add_argument("--context", type=int, default=0, help="show this many typed rows above and below each row")
        p.add_argument("--without", help="rows with a mark that are not asked, comma-separated names pNNN_lLL (H83 was built before two marks glued to a quotation mark were found: p103_l15,p106_l15)")
        p.set_defaults(f=cmd_packet)
        p = sub.add_parser("score"); p.add_argument("dest"); p.set_defaults(f=cmd_score)
        p = sub.add_parser("publish"); p.add_argument("dest"); p.add_argument("--out", default=f"{HERE}/annotations/gaps2930/unread_marks_blind.json")
        p.add_argument("--min-controls", type=int, default=6); p.add_argument("--notebook", default="H83")
        p.add_argument("--rule", default="h83", choices=("h83", "h84")); p.add_argument("--min-planted", type=int, default=3); p.set_defaults(f=cmd_publish)
        a = ap.parse_args(); return a.f(a)
    pages, ledgers, changes = load(); got = readings(pages, ledgers, changes)
    out = sys.argv[1] if len(sys.argv) > 1 else f"{HERE}/annotations/scholar_loop/ms2930/unread_marks.json"
    json.dump(dict(what="formula marks the edition's second pass left unread, as a reader of the scholar loop read them",
                   written_by="scripts/loop_marks.py", reader="claude-opus-5-6, stage 6 of the scholar loop (the computed ledger; annotations/scholar_loop/ms2930/ledger/PROVENANCE.json): "
                   "a reader who had the unit's pages, the lecture account and a checker, and went to the ink for every change", checked_blind=False,
                   sources=["annotations/gaps2930/pNNN.json", "annotations/scholar_loop/ms2930/ledger/cNN/ledger.tsv", "annotations/scholar_loop/ms2930/ledger/cNN/pageNNN/changes.tsv"],
                   marks_left=sum(sum(v.values()) for v in pages.values()), readings=got), open(out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"unread formula marks: {sum(sum(v.values()) for v in pages.values())} on {sum(bool(v) for v in pages.values())} pages; read by the loop with the ink: {len(got)} "
          f"({', '.join('p%d l%02d' % (x['page'], x['row']) for x in got)}) -> {os.path.relpath(out, HERE)}")
    texts, noted = {}, {}
    for f in sorted(glob.glob(f"{HERE}/annotations/gaps2930/p*.json")):
        d = json.load(open(f, encoding="utf-8")); p = int(re.search(r"p(\d+)\.json$", f).group(1))
        if p not in RESERVED:
            texts[p] = {int(r): v["text"] for r, v in d["rows"].items()}; noted[p] = " ".join(d.get("scholar") or [])
    more = proposals(texts, noted, ledgers, changes, {(x["page"], x["row"]) for x in got})
    asked = set()                                    # typed items that have since gone before readers without the argument: the edition shows those in the round's table
    for f in sorted(glob.glob(f"{HERE}/annotations/gaps2930/unread_marks_blind*.json")):
        asked |= {(m["page"], m["row"], (m.get("loop") or {}).get("reading")) for m in json.load(open(f, encoding="utf-8"))["marks"] if m.get("now")}
    n_all = len(more); more = [x for x in more if (x["page"], x["row"], x["text"]) not in asked]
    out2 = f"{os.path.dirname(out)}/second_pass_proposals.json"
    json.dump(dict(what="what the ledgers of the scholar loop propose in rows of the edition's second pass (rows without transcription), beside the readings at unread marks: "
                        "changes the reader says the ink shows, and places the reader left open with the readings that remain",
                   written_by="scripts/loop_marks.py", reader="claude-opus-5-6, stage 6 of the scholar loop (annotations/scholar_loop/ms2930/ledger/PROVENANCE.json)",
                   applied=False, checked_blind=False, proposals=more), open(out2, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    kinds = {k: sum(x["kind"] == k for x in more) for k in ("change", "open")}
    print(f"other proposals in rows of the second pass: {len(more)} ({kinds['change']} changes, {kinds['open']} left open) in {len({(x['page'], x['row']) for x in more})} rows of "
          f"{len({x['page'] for x in more})} pages ({', '.join(sorted({'p%d' % x['page'] for x in more}, key=lambda t: int(t[1:])))}); {n_all - len(more)} more have gone before "
          f"readers without the argument -> {os.path.relpath(out2, HERE)}")


if __name__ == "__main__":
    main()
