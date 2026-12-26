#!/usr/bin/env python
"""A reader who follows the argument, on the words of a notebook that went through the second pass (notebook H29).

The reader gets a page as the whole chain left it (first reading, text pass, image pass, layout, editor, collator:
the collated word lists of scripts/ms1927/collate.py), with the formulas typed, and works in two steps:
  1. forecast, without a photograph: what the page argues, and where the reading cannot be right, with candidates;
  2. ink: the rows enlarged, cuttings of the candidate words from the gallery; keep / change / open.

    scholar_pages.py packets RUN OUT --dirs D1,D2,... --pages "2,3;8,9" [--map M] [--min 60]
    scholar_pages.py ink RUN OUT [--map M] [--gallery data/ms1927/gallery]
    scholar_pages.py score RUN OUT --dirs D1,D2,... --blocks 2,3,8,9 [--map M] [--min 60] [-v]     (evaluator: opens the key)
    scholar_pages.py fpackets | fink | fscore ...          the same three steps for the formulas (notebook H30): the
                                                           reader's files are expectations.tsv and formulas.tsv

RUN is a run folder of the notebook, D1,... the collators' packet folders whose edits make the text the reader is
given (the same list for all three commands).  `--pages`: the writer's page numbers, one group per reader.  The
reader's changes are written as one more list of edits in the collators' form (OUT/edits) and applied after
theirs, so that everything downstream of collate.py works on them unchanged.  Only `score` opens a transcription.
"""
from __future__ import annotations

import argparse, collections, json, os, re, shutil, sys, types

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(HERE, "scripts"), os.path.join(HERE, "src"), HERE, os.path.join(HERE, "scripts", "ms1927")]
import collate as C                                      # noqa: E402
import scholar_words as SW                               # noqa: E402

M = os.path.join(HERE, "annotations/ms1927/mapping.json")
NONSENSE = "qqxxqq"
PUNCT = ".,;:!?)“\""


def collated(run, mapfile, dirs, minc):
    """({page name: the words of the page after the collators' edits}, the edits)."""
    C.setup(run, mapfile); lists = C.run_lists(); ED = C.all_edits(dirs)
    out, _, _ = C.apply_pages(ED, minc)
    return {n: out.get(n, lists[n]) for n in lists}, ED


def segments(tokens, name):
    """The running text of a page as lines: runs of words that are not struck out and stand on one row of one page."""
    segs = []
    for t in tokens:
        if t["struck"]:
            continue
        key = (t.get("pg") or name, t["row"])
        if not segs or segs[-1][0] != key:
            segs.append((key, []))
        segs[-1][1].append(t)
    return segs


def marker(run):
    """t, page name -> the chain's class of the word (H, M, L, U) or None, for words of the first reading."""
    import pipeline
    from edition import machine
    from earlier_pages import marks_of
    marks = marks_of(run, machine.calibration(pipeline.defaults()["calibration"]))

    def cls(t, name):
        ws = marks(t.get("pg") or name).get(t["row"]) or []
        w = ws[t["k"] - 1] if t.get("k") and 0 < t["k"] <= len(ws) else None
        return w.get("cls") if w is not None and w["tok"] == t["text"] else None
    return cls


def shown(t, c):
    w = t["text"]
    if "$" in w or "¤" in w:
        return w
    return f"[{w}?]" if c == "U" else f"{w}?" if c == "L" else w


def page_text(num, name, tokens, cls, number_of):
    out = [f"# Page {num} of the notebook, as read", "",
           "Rows in the order of the running text.  `7:wort` is word 7 of its row; `+wort` was put in by an earlier checker and has no number;",
           "`(page N, rNN)` rows belong to another page and stand here at the writer's mark (context only).", ""]
    for (pg, row), ts in segments(tokens, name):
        own = pg == name
        parts = [(f"{t['k']}:" if own and t.get("k") else "+" if own else "") + shown(t, cls(t, name)) for t in ts]
        out.append((f"r{row:02d}" if own else f"(page {number_of.get(pg, pg)}, r{row:02d})") + "  " + " ".join(parts))
    return "\n".join(out) + "\n"


def plain_text(num, name, tokens):
    return f"# Page {num} of the notebook, as read (context; not your task)\n\n" + "\n".join(" ".join(t["text"] for t in ts) for _, ts in segments(tokens, name)) + "\n"


def cmd_packets(a):
    toks, _ = collated(a.run, a.map, a.dirs.split(","), a.min)
    by_number = {C.a.mapping.get(n): n for n in C.a.names if C.a.mapping.get(n) is not None}; number_of = {n: k for k, n in by_number.items()}
    cls = marker(a.run); index = []
    os.makedirs(f"{a.out}/base", exist_ok=True)
    for i, pages in enumerate([[int(x) for x in g.split(",")] for g in a.pages.split(";")], 1):
        rd = f"{a.out}/readers/s{i:02d}"; nw = 0
        for num in pages:
            name = by_number[num]; d = f"{rd}/page{num:03d}"; os.makedirs(d, exist_ok=True)
            json.dump(toks[name], open(f"{a.out}/base/{name}.json", "w", encoding="utf-8"), ensure_ascii=False)
            open(f"{d}/text.md", "w", encoding="utf-8").write(page_text(num, name, toks[name], cls, number_of))
            nw += sum(1 for t in toks[name] if not t["struck"] and (t.get("pg") or name) == name and t.get("k") and "$" not in t["text"] and "¤" not in t["text"])
            for q, fn in ((num - 1, "before.md"), (num + 1, "after.md")):
                if q in by_number and by_number[q] in toks:
                    open(f"{d}/{fn}", "w", encoding="utf-8").write(plain_text(q, by_number[q], toks[by_number[q]]))
        shutil.copyfile(f"{HERE}/config/scholar_pages.md", f"{rd}/TASK.md")
        index.append(dict(reader=f"s{i:02d}", pages=pages, names=[by_number[p] for p in pages], run=os.path.basename(os.path.abspath(a.run))))
        print(f"s{i:02d}: pages {pages} | numbered words {nw}")
    json.dump(index, open(f"{a.out}/readers/index.json", "w"), indent=1)


def cmd_ink(a):
    from PIL import Image, ImageDraw, ImageFont, ImageOps
    index = json.load(open(f"{a.out}/readers/index.json")); font = ImageFont.truetype(C.FONT, 20)
    todo = [x for x in index if os.path.exists(f"{a.out}/readers/{x['reader']}/step1_done.txt") and not os.path.exists(f"{a.out}/readers/{x['reader']}/STEP2_READY.txt")]
    img = f"{a.out}/img"
    if todo and not os.path.exists(f"{img}_index.json"):      # the collator's images of the pages: rows enlarged, sheets, overview, frequent short words
        C.packet(types.SimpleNamespace(run=a.run, out=img, numbers=",".join(str(p) for x in index for p in x["pages"]), names=None, editor=None, editor_rows=None,
                                       map=a.map, gallery=a.gallery, notation=None))
    GIX = json.load(open(f"{a.gallery}/index.json", encoding="utf-8")); core = lambda w: re.sub(r"[^a-zäöüß]", "", w.lower())

    def cuttings(word):
        ims = []
        for f in GIX.get(core(word), [])[:3]:
            g = ImageOps.invert(Image.open(f"{a.gallery}/{f}").convert("L")); sc = min(1.6, 120 / max(g.height, 1))
            ims.append(g.resize((max(1, int(g.width * sc)), max(1, int(g.height * sc))), Image.LANCZOS))
        return ims
    for x in todo:
        rd = f"{a.out}/readers/{x['reader']}"; os.makedirs(f"{rd}/step1_frozen", exist_ok=True); nf = ns = 0
        for num in x["pages"]:
            d = f"{rd}/page{num:03d}"; fs = SW.forecasts(d)
            assert os.path.exists(f"{d}/argument.md"), f"{d}: no argument.md"
            for fn in ("argument.md", "forecasts.tsv"):
                if os.path.exists(f"{d}/{fn}"):
                    shutil.copyfile(f"{d}/{fn}", f"{rd}/step1_frozen/page{num:03d}.{fn}")
            src = f"{img}/page{num:03d}"
            for f in sorted(os.listdir(src)):
                if f == "overview.jpg" or f.startswith("sheet_"):
                    shutil.copyfile(f"{src}/{f}", f"{d}/{f}")
            if not os.path.exists(f"{d}/rows"):
                shutil.copytree(f"{src}/rows", f"{d}/rows", copy_function=shutil.copyfile)
            os.makedirs(f"{d}/checks", exist_ok=True); by_row = collections.defaultdict(list)
            for f in fs:
                by_row[f["row"]].append(f)
            for row, ff in by_row.items():                   # per row with a forecast: cuttings of the word as read and of the candidates
                cells = []
                for f in ff:
                    place = f"{f['k']}+" if f["ins"] else str(f["k"])
                    words = ([(f"word {place} as read: {f['current']}", f["current"])] if f["current"] and not f["ins"] else []) + \
                            [(f"candidate at {place}: {c}", c) for c in f["cands"] if c != "-"]
                    for label, w in words:
                        for part in w.split():
                            ims = cuttings(part); cells.append((label if len(w.split()) == 1 else f"{label} [{part}]", ims))
                H = 12 + sum(30 + (max(i.height for i in ims) if ims else 0) + 12 for _, ims in cells); W = 1300
                can = Image.new("L", (W, max(H, 60)), 255); dr = ImageDraw.Draw(can); y = 8
                for label, ims in cells:
                    dr.text((8, y), label + ("" if ims else "   (no cutting of this word in the gallery)"), fill=0, font=font); xx = 12
                    for im in ims:
                        if xx + im.width < W:
                            can.paste(im, (xx, y + 28)); xx += im.width + 18
                    y += 30 + (max(i.height for i in ims) if ims else 0) + 12
                can.save(f"{d}/checks/r{row:02d}.png"); ns += 1
            nf += len(fs)
        shutil.copyfile(f"{img}/sigla.png", f"{rd}/sigla.png")
        if not os.path.exists(f"{rd}/gallery"):
            shutil.copytree(a.gallery, f"{rd}/gallery", copy_function=shutil.copyfile)
        open(f"{rd}/STEP2_READY.txt", "w").write("Step 2: the photographs are in your page folders now.  Go on with TASK.md, step 2.\n")
        print(f"{x['reader']}: forecasts {nf} | check sheets {ns} | step 2 issued")


def as_edit(e, old=None):
    """One decision of the reader as an edit of the collators' form (row, op, where, text, cert, seen), or None."""
    if not e["verdict"].startswith("change"):
        return None
    new = " ".join(e["new"].split())
    if e["ins"]:
        return None if new in ("", "-") else dict(row=e["row"], op="insert", where=str(e["k"]), text=new, cert=e["cert"], seen=e["ink"])
    if new in ("", "-"):
        return dict(row=e["row"], op="delete", where=str(e["k"]), text="", cert=e["cert"], seen=e["ink"])
    tail = re.search(r"[" + re.escape(PUNCT) + r"]+$", old or "")
    if tail and re.search(r"[a-zäöüß0-9]$", new):            # the reader names the word; the stop after it stays
        new += tail.group(0)
    return dict(row=e["row"], op="replace", where=str(e["k"]), text=new, cert=e["cert"], seen=e["ink"])


def write_edits(out):
    """The readers' decisions as packet folders of edits (OUT/edits/sNN, sNN_index.json); returns the folders."""
    dirs = []
    for x in json.load(open(f"{out}/readers/index.json")):
        ed = f"{out}/edits/{x['reader']}"; idx = []
        for num, name in zip(x["pages"], x["names"]):
            base = {(t["row"], t["k"]): t["text"] for t in json.load(open(f"{out}/base/{name}.json", encoding="utf-8")) if (t.get("pg") or name) == name and t.get("k")}
            os.makedirs(f"{ed}/page{num:03d}", exist_ok=True)
            with open(f"{ed}/page{num:03d}/edits.tsv", "w", encoding="utf-8") as f:
                for e in SW.decisions(f"{out}/readers/{x['reader']}/page{num:03d}"):
                    g = as_edit(e, base.get((e["row"], e["k"])))
                    if g:
                        f.write("\t".join([f"r{g['row']:02d}", g["op"], g["where"], g["text"], str(g["cert"]), g["seen"].replace("\t", " ")]) + "\n")
            idx.append(dict(pid=f"page{num:03d}", name=name, number=num, run=x["run"]))
        json.dump(idx, open(f"{ed}_index.json", "w"), indent=1); dirs.append(ed)
    return dirs


def block_state(b, ED, minc):
    """(word differences to the key without its cancelled words, words of the key, the block's word lists, edits not placed)."""
    lists = C.run_lists(); pg = C.block_pages(b)
    rel = [n for n in ED if n in pg or any(h in pg for h in C.a.holders.get(n, []))]
    out, sk, _ = C.apply_pages({n: ED[n] for n in rel}, minc)
    A = {n: lists[n] for n in pg}; A.update({n: T for n, T in out.items() if n in pg})
    e, N = C.errs(b, A, "nocancel")
    return e, N, A, sk


def cmd_score(a):
    C.setup(a.run, a.map, key=True); dirs = a.dirs.split(","); index = json.load(open(f"{a.out}/readers/index.json"))
    edirs = write_edits(a.out); ED0 = C.all_edits(dirs); EDS = C.all_edits(edirs); T = collections.Counter(); changes = []
    block_of = lambda name: max(b for b in C.a.nums if b <= C.a.mapping[name])
    with_ = lambda extra: {n: list(ED0.get(n, [])) + list(extra.get(n, [])) for n in set(ED0) | set(extra)}
    probe = lambda name, row, op, where, text: dict(row=row, op=op, where=where, text=text, cert=100, seen="", src=f"probe:{name}:{row}:{where}:{text}")
    for b in [int(x) for x in a.blocks.split(",")]:
        e0, N, A0, _ = block_state(b, ED0, a.min); e1, _, A1, sk = block_state(b, with_(EDS), a.min)
        f0 = (C.formulas(b, A0, set(ED0)) or [{}])[0]; f1 = (C.formulas(b, A1, set(ED0) | set(EDS)) or [{}])[0]
        print(f"block {b}: words that differ from the draft {e0} -> {e1} of {N}; formulas symbol for symbol {f0.get('exact', 0)} -> {f1.get('exact', 0)} of {f0.get('n', 0)}")
        T["words of the draft"] += N; T["differences before"] += e0; T["differences after"] += e1
        for x in index:
            for num, name in zip(x["pages"], x["names"]):
                if block_of(name) != b:
                    continue
                d = f"{a.out}/readers/{x['reader']}/page{num:03d}"; have = {(t["row"], t["k"]) for t in A0.get(name, []) if (t.get("pg") or name) == name and t.get("k")}
                # A word is "required by the score" when putting a nonsense word in its place costs one more: every best
                # alignment used it.  "Not required" means some best alignment charges or skips it; with a word that the
                # reading has twice both copies can come out so (the adviser's 57-probes), so it is a bound, not a verdict.
                for f in SW.forecasts(d):                    # step 1, by itself: is the place wrong, is a candidate the draft's word?
                    T["forecasts"] += 1
                    if not f["ins"] and (f["row"], f["k"]) not in have:
                        T["forecasts at a place that is no numbered word"] += 1; continue
                    if f["ins"]:
                        T["forecasts of a missing word"] += 1
                        hit = any(block_state(b, with_({name: [probe(name, f["row"], "insert", str(f["k"]), c)]}), a.min)[0] < e0 for c in f["cands"] if c != "-")
                        T["   a candidate is a word the draft has there"] += hit
                        continue
                    T["forecasts at a word"] += 1
                    wrong = block_state(b, with_({name: [probe(name, f["row"], "replace", str(f["k"]), NONSENSE)]}), a.min)[0] == e0
                    T["   the word as read is not required by the score at that place"] += wrong
                    if wrong:
                        hit = [c for c in f["cands"] if (block_state(b, with_({name: [probe(name, f["row"], "delete" if c == "-" else "replace", str(f["k"]), "" if c == "-" else c)]}), a.min)[0] < e0)]
                        T["      and a candidate is the draft's word"] += bool(hit); T["      and the first candidate is"] += bool(hit) and hit[0] == f["cands"][0]
                ds = SW.decisions(d)
                for e in ds:
                    v = "change" if e["verdict"].startswith("change") else "open" if e["verdict"].startswith("open") else "keep"
                    T[f"decision: {v}"] += 1
                    if v != "change" and not e["ins"] and (e["row"], e["k"]) in have:
                        wrong = block_state(b, with_({name: [probe(name, e["row"], "replace", str(e["k"]), NONSENSE)]}), a.min)[0] == e0
                        T[f"   {v} at a word that the score " + ("does not require" if wrong else "requires")] += 1
                for g in EDS.get(name, []):                  # each change alone, on top of the collators' text
                    if g["cert"] < a.min:
                        T["changes below the certainty, not applied"] += 1; continue
                    if g in sk.get(name, []):
                        T["changes that could not be placed"] += 1; continue
                    dlt = block_state(b, with_({name: [g]}), a.min)[0] - e0
                    res = "repaired" if dlt < 0 else "broken" if dlt > 0 else "no change in the count"
                    T[f"change alone: {res}"] += 1; changes.append(dict(page=num, row=g["row"], op=g["op"], where=g["where"], text=g["text"], cert=g["cert"], result=res, delta=dlt))
                    if a.v:
                        print(f"   [{dlt:+d}] page {num} r{g['row']:02d} {g['op']} {g['where']} '{g['text']}' ({g['cert']})")
    for k, v in T.items():
        print(f"{k}: {v}")
    json.dump(dict(counts=dict(T), changes=changes), open(f"{a.out}/score_{a.min}.json", "w"), indent=1, ensure_ascii=False)


# ---------------------------------------------------------------------------------------------- formulas (H30)

is_formula = lambda t: "$" in t["text"] or "¤" in t["text"]
PROBE_FORMULA = "$Q^{9}_{9} \\equiv 9$"


def formula_text(num, name, tokens, number_of):
    """(text.md of a page with its formulas numbered F1, F2, ... in the order of the running text, {number: index in the list})."""
    out = [f"# Page {num} of the notebook, as read", "",
           "Rows in the order of the running text.  `F7:$…$` is formula 7 of the page as an earlier reader typed it; `F7:¤` a formula nobody read.",
           "`(page N, rNN)` rows belong to another page and stand here at the writer's mark (context only).", ""]
    at = {id(t): i for i, t in enumerate(tokens)}; fmap = {}
    for (pg, row), ts in segments(tokens, name):
        own = pg == name; parts = []
        for t in ts:
            if own and is_formula(t):
                fmap[len(fmap) + 1] = at[id(t)]; parts.append(f"F{len(fmap)}:{t['text']}")
            else:
                parts.append(t["text"])
        out.append((f"r{row:02d}" if own else f"(page {number_of.get(pg, pg)}, r{row:02d})") + "  " + " ".join(parts))
    return "\n".join(out) + "\n", fmap


def put_formula(old, new):
    """The token with its formula replaced: an unread mark is filled, a typed formula exchanged; what follows it stays."""
    new = new.strip()
    new = new if new.startswith("$") else f"${new}$"
    if "¤" in old:
        return old.replace("¤", new, 1)
    m = re.match(r"^(\$[^$]*\$)(.*)$", old, re.S)
    return new + (m.group(2) if m else "")


def formula_answers(d):
    """pageNNN/formulas.tsv: F7, keep|change|open, formula, certainty, ink, argument."""
    out = []
    if os.path.exists(f"{d}/formulas.tsv"):
        for ln in open(f"{d}/formulas.tsv", encoding="utf-8"):
            c = [x.strip() for x in ln.rstrip("\n").split("\t")]; m = re.fullmatch(r"F(\d+)", c[0]) if c else None
            if m and len(c) >= 4:
                cert = re.sub(r"[^0-9]", "", c[3])
                out.append(dict(n=int(m.group(1)), verdict=c[1].lower(), formula=c[2], cert=int(cert) if cert else 0, ink=c[4] if len(c) > 4 else "", argument=c[5] if len(c) > 5 else ""))
    return out


def doubts(d):
    """pageNNN/expectations.tsv of step 1: F7, what the argument needs, reason."""
    out = []
    if os.path.exists(f"{d}/expectations.tsv"):
        for ln in open(f"{d}/expectations.tsv", encoding="utf-8"):
            c = [x.strip() for x in ln.rstrip("\n").split("\t")]; m = re.fullmatch(r"F(\d+)", c[0]) if c else None
            if m:
                out.append(dict(n=int(m.group(1)), expected=c[1] if len(c) > 1 else "", reason=c[2] if len(c) > 2 else ""))
    return out


def cmd_fpackets(a):
    toks, _ = collated(a.run, a.map, a.dirs.split(","), a.min)
    by_number = {C.a.mapping.get(n): n for n in C.a.names if C.a.mapping.get(n) is not None}; number_of = {n: k for k, n in by_number.items()}
    index = []; os.makedirs(f"{a.out}/base", exist_ok=True); os.makedirs(f"{a.out}/fmap", exist_ok=True)
    for i, pages in enumerate([[int(x) for x in g.split(",")] for g in a.pages.split(";")], 1):
        rd = f"{a.out}/readers/f{i:02d}"; nf = nu = 0
        for num in pages:
            name = by_number[num]; d = f"{rd}/page{num:03d}"; os.makedirs(d, exist_ok=True)
            text, fmap = formula_text(num, name, toks[name], number_of)
            json.dump(toks[name], open(f"{a.out}/base/{name}.json", "w", encoding="utf-8"), ensure_ascii=False); json.dump(fmap, open(f"{a.out}/fmap/{name}.json", "w"))
            open(f"{d}/text.md", "w", encoding="utf-8").write(text); nf += len(fmap); nu += sum("¤" in toks[name][i_]["text"] for i_ in fmap.values())
            for q, fn in ((num - 1, "before.md"), (num + 1, "after.md")):
                if q in by_number and by_number[q] in toks:
                    open(f"{d}/{fn}", "w", encoding="utf-8").write(plain_text(q, by_number[q], toks[by_number[q]]))
        shutil.copyfile(f"{HERE}/config/scholar_formulas.md", f"{rd}/TASK.md")
        index.append(dict(reader=f"f{i:02d}", pages=pages, names=[by_number[p] for p in pages], run=os.path.basename(os.path.abspath(a.run))))
        print(f"f{i:02d}: pages {pages} | formulas {nf}, of them unread marks {nu}")
    json.dump(index, open(f"{a.out}/readers/index.json", "w"), indent=1)


def cmd_fink(a):
    index = json.load(open(f"{a.out}/readers/index.json"))
    todo = [x for x in index if os.path.exists(f"{a.out}/readers/{x['reader']}/step1_done.txt") and not os.path.exists(f"{a.out}/readers/{x['reader']}/STEP2_READY.txt")]
    img = f"{a.out}/img"
    if todo and not os.path.exists(f"{img}_index.json"):
        C.packet(types.SimpleNamespace(run=a.run, out=img, numbers=",".join(str(p) for x in index for p in x["pages"]), names=None, editor=None, editor_rows=None,
                                       map=a.map, gallery=a.gallery, notation=None))
    for x in todo:
        rd = f"{a.out}/readers/{x['reader']}"; os.makedirs(f"{rd}/step1_frozen", exist_ok=True); nd = 0
        for num in x["pages"]:
            d = f"{rd}/page{num:03d}"
            assert os.path.exists(f"{d}/argument.md"), f"{d}: no argument.md"
            for fn in ("argument.md", "expectations.tsv"):
                if os.path.exists(f"{d}/{fn}"):
                    shutil.copyfile(f"{d}/{fn}", f"{rd}/step1_frozen/page{num:03d}.{fn}")
            nd += len(doubts(d)); src = f"{img}/page{num:03d}"
            for f in sorted(os.listdir(src)):
                if f == "overview.jpg" or f.startswith("sheet_"):
                    shutil.copyfile(f"{src}/{f}", f"{d}/{f}")
            if not os.path.exists(f"{d}/rows"):
                shutil.copytree(f"{src}/rows", f"{d}/rows", copy_function=shutil.copyfile)
        os.makedirs(f"{rd}/notation", exist_ok=True)
        for f in ("notation_1.png", "notation_2.png", "notation.md"):
            shutil.copyfile(f"{HERE}/config/notation/{f}", f"{rd}/notation/{f}")
        open(f"{rd}/STEP2_READY.txt", "w").write("Step 2: the photographs are in your page folders now.  Go on with TASK.md, step 2.\n")
        print(f"{x['reader']}: expectations {nd} | step 2 issued")


def cmd_fscore(a):
    C.setup(a.run, a.map, key=True); ED0 = C.all_edits(a.dirs.split(",")); index = json.load(open(f"{a.out}/readers/index.json")); T = collections.Counter(); changes = []
    block_of = lambda name: max(b for b in C.a.nums if b <= C.a.mapping[name]); read = set(ED0)
    count = lambda b, A: C.formulas(b, A, read)[0]
    def with_text(A, name, i, text):
        B = dict(A); B[name] = [dict(t) for t in A[name]]; B[name][i]["text"] = text
        return B
    for b in [int(x) for x in a.blocks.split(",")]:
        e0, N, A0, _ = block_state(b, ED0, a.min); f0 = count(b, A0); A1 = {n: [dict(t) for t in L] for n, L in A0.items()}
        for x in index:
            for num, name in zip(x["pages"], x["names"]):
                if block_of(name) != b:
                    continue
                d = f"{a.out}/readers/{x['reader']}/page{num:03d}"; fmap = {int(k): v for k, v in json.load(open(f"{a.out}/fmap/{name}.json")).items()}
                base = json.load(open(f"{a.out}/base/{name}.json", encoding="utf-8"))
                assert [t["text"] for t in base] == [t["text"] for t in A0[name]], f"{name}: the lists are not those of the packet"
                was_exact = lambda i: count(b, with_text(A0, name, i, put_formula(A0[name][i]["text"], PROBE_FORMULA)))["exact"] < f0["exact"]
                T["formulas of the pages"] += len(fmap); dd = doubts(d); T["step 1: formulas doubted"] += len(dd)
                for q in dd:
                    if q["n"] in fmap:
                        i = fmap[q["n"]]; un = "¤" in A0[name][i]["text"]
                        T["   an unread mark" if un else "   typed as the draft has it" if was_exact(i) else "   not as the draft has it"] += 1
                ans = formula_answers(d); T["formulas answered"] += len({q["n"] for q in ans if q["n"] in fmap})
                for q in ans:
                    if q["n"] not in fmap:
                        T["answers with a number the page does not have"] += 1; continue
                    i = fmap[q["n"]]; old = A0[name][i]["text"]; un = "¤" in old
                    v = "change" if q["verdict"].startswith("change") else "open" if q["verdict"].startswith("open") else "keep"
                    if un and v == "keep" and q["formula"].strip() not in ("", "¤", "$¤$"):
                        v = "change"                                 # a formula typed at an unread mark is a change
                    T[f"decision: {v}"] += 1
                    if v != "change":
                        T[f"   {v}: " + ("an unread mark" if un else "typed as the draft has it" if was_exact(i) else "not as the draft has it")] += 1
                        continue
                    if q["cert"] < a.min:
                        T["changes below the certainty, not applied"] += 1; continue
                    new = put_formula(old, q["formula"]); fx = count(b, with_text(A0, name, i, new))
                    res = ("repaired" if fx["exact"] > f0["exact"] else "broken" if fx["exact"] < f0["exact"] else
                           "nearer the draft" if fx["wrong"] < f0["wrong"] else "farther from the draft" if fx["wrong"] > f0["wrong"] else "no change in the count")
                    T[f"change alone ({'at an unread mark' if un else 'of a typed formula'}): {res}"] += 1; A1[name][i]["text"] = new
                    changes.append(dict(page=num, n=q["n"], was=old, now=new, cert=q["cert"], result=res))
                    if a.v:
                        print(f"   [{res}] page {num} F{q['n']} ({q['cert']}): {old}  ->  {new}")
        f1 = count(b, A1); e1 = C.errs(b, A1, "nocancel")[0]
        print(f"block {b}: formulas symbol for symbol {f0['exact']} -> {f1['exact']} of {f0['n']}; unread {f0['unread']} -> {f1['unread']}; symbols wrong {f0['wrong']} -> {f1['wrong']} of {f0['symbols']}; "
              f"read where the draft has none {f0['extra']} -> {f1['extra']}; words that differ {e0} -> {e1} of {N}")
        for k in ("n", "exact", "unread", "wrong", "symbols"):
            T[f"draft formulas: {k} before"] += f0[k]; T[f"draft formulas: {k} after"] += f1[k]
    for k, v in T.items():
        print(f"{k}: {v}")
    json.dump(dict(counts=dict(T), changes=changes), open(f"{a.out}/fscore_{a.min}.json", "w"), indent=1, ensure_ascii=False)


def main():
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("fpackets"); p.add_argument("run"); p.add_argument("out"); p.add_argument("--dirs", required=True); p.add_argument("--pages", required=True)
    p.add_argument("--map", default=M); p.add_argument("--min", type=int, default=60); p.set_defaults(f=cmd_fpackets)
    p = sub.add_parser("fink"); p.add_argument("run"); p.add_argument("out"); p.add_argument("--map", default=M)
    p.add_argument("--gallery", default=os.path.join(HERE, "data/ms1927/gallery")); p.set_defaults(f=cmd_fink)
    p = sub.add_parser("fscore"); p.add_argument("run"); p.add_argument("out"); p.add_argument("--dirs", required=True); p.add_argument("--blocks", required=True)
    p.add_argument("--map", default=M); p.add_argument("--min", type=int, default=60); p.add_argument("-v", action="store_true"); p.set_defaults(f=cmd_fscore)
    p = sub.add_parser("packets"); p.add_argument("run"); p.add_argument("out"); p.add_argument("--dirs", required=True); p.add_argument("--pages", required=True)
    p.add_argument("--map", default=M); p.add_argument("--min", type=int, default=60); p.set_defaults(f=cmd_packets)
    p = sub.add_parser("ink"); p.add_argument("run"); p.add_argument("out"); p.add_argument("--map", default=M)
    p.add_argument("--gallery", default=os.path.join(HERE, "data/ms1927/gallery")); p.set_defaults(f=cmd_ink)
    p = sub.add_parser("score"); p.add_argument("run"); p.add_argument("out"); p.add_argument("--dirs", required=True); p.add_argument("--blocks", required=True)
    p.add_argument("--map", default=M); p.add_argument("--min", type=int, default=60); p.add_argument("-v", action="store_true"); p.set_defaults(f=cmd_score)
    a = ap.parse_args(); a.f(a)


if __name__ == "__main__":
    main()
