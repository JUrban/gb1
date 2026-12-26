#!/usr/bin/env python
"""A reader who follows the argument and goes back to the ink ("scholar"): test with known answers, packets, score.

    scholar.py places OUT                  the test places on transcribed rows of 1929/30 (key in OUT/key.json)
    scholar.py packets OUT --readers N     reader folders OUT/readers/sNN (page text, row photographs, brief)
    scholar.py score OUT FOLDERS [--min C] repaired / kept / broken against the key

The test (26 Dec 2026, notebook "H26").  A blind reader (claude-sonnet-5-6, the third formula reading of
scripts/gaps2930.py) typed the formulas of 241 rows that the expert has transcribed; a second blind reader
(claude-opus-5-6) typed them again on 128 of these rows.  That gives places where the answer is known:
  E   the first reader's formula is not the transcription's and the second reader has the transcription's:
      the first reader misread (truth: the transcription's formula);
  S   both readers have the same formula, not the transcription's, and a look at the photograph bore the readers
      out: the transcription has a slip (truth: the readers' formula);
  C   the first reader has the transcription's formula (truth: that formula).
The scholar is given the page as a reader of the edition would have it: the transcription's rows, and the test rows
with the FIRST reader's formulas typed in, as if a machine had read them.  It does not see the transcription's
formulas of the test rows."""
import argparse, collections, json, os, random, re, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [f"{HERE}/scripts", f"{HERE}/scripts/ms1927", f"{HERE}/src", f"{HERE}/src/edition"]
G3, G4 = f"{HERE}/data/gaps2930/G3", f"{HERE}/data/gaps2930/G4"
A3 = ",".join(f"{HERE}/annotations/gaps2930/answers/third/t{i:02d}" for i in range(1, 6)); A4 = f"{HERE}/annotations/gaps2930/answers/recheck/o01"


def packet_form(folders, dest):
    """The published answer folders (pageNNN.edits.tsv) in the form the packet tools read (pageNNN/edits.tsv)."""
    import shutil
    out = []
    for d in folders.split(","):
        t = f"{dest}/{os.path.basename(d)}"; out.append(t)
        for f in sorted(os.listdir(d)):
            m = re.match(r"(page\d+)\.edits\.tsv$", f)
            if m:
                os.makedirs(f"{t}/{m.group(1)}", exist_ok=True); shutil.copyfile(f"{d}/{f}", f"{t}/{m.group(1)}/edits.tsv")
    return ",".join(out)


def reader_rows(run, dirs, view):
    """{(name, row): {mark: (symbols, text)}} of one blind formula reading on a run folder of gaps2930.py."""
    import gaps2930 as G
    lists, ED = G.third_lists(run, packet_form(dirs, view)); out = {}
    for r in json.load(open(f"{run}/third.json", encoding="utf-8")):
        name, lid = r["name"], r["row"]
        if name not in ED:
            continue
        mine, _ = G.repair_formula_lines([t for t in lists.get(name, []) if t["row"] == lid and (t.get("pg") or name) == name], ED[name])
        out[(name, lid)] = dict(given=r["given"], kind=r["kind"], page=r["page"], at={f[3]: (tuple(f[1]), f[2]) for f in G.row_formulas(mine) if f[3] is not None})
    return out


def cmd_places(a):
    import alignfmt
    from formulas import fnorm, macros_of, expand
    M = macros_of(open(f"{HERE}/PB-MathLog27-30.tex", encoding="utf-8").read())
    R3 = reader_rows(G3, A3, f"{a.out}/_answers"); R4 = reader_rows(G4, A4, f"{a.out}/_answers")
    looked = {}                                  # what a look at the places where two readers agree against the transcription showed
    for d in json.load(open(f"{HERE}/annotations/gaps2930/answers/recheck/looked_at.json", encoding="utf-8")):
        looked[(d["page"], d["row"], d.get("mark"))] = d
    places = []; T = collections.Counter()
    for (name, lid), r in sorted(R3.items()):
        if r["kind"] != "transcribed":
            continue
        al = alignfmt.load(r["page"]); blk = alignfmt.block_of(r["page"])
        key = [expand(t["t"], M) for t in (blk["tokens"][i] for i in al[lid]["spec"] if isinstance(i, int) and i < len(blk["tokens"])) if t["k"] == "m" and not t.get("cancelled")]
        marks = [k for k, w in enumerate(r["given"].split(), 1) if "¤" in w]
        if len(marks) != len(key):
            T["rows left out (marks do not match the transcription's formulas)"] += 1; continue
        second = (R4.get((name, lid)) or {}).get("at")
        for k, tex in zip(marks, key):
            sym = tuple(fnorm(tex) or ()); f = r["at"].get(k); g = second.get(k) if second is not None else None
            if f is None:
                st = "first reader has none"
            elif f[0] == sym:
                st = "C"
            elif second is None:
                st = "first differs, no second reader"
            elif g is None:
                st = "first differs, second has none"
            elif g[0] == sym:
                st = "E"
            elif g[0] == f[0]:
                d = looked.get((r["page"], lid, k)) or looked.get((r["page"], lid, None)) or {}
                st = "S" if (d.get("kind") or "").startswith("photograph: the readers") else "both readers alike, not the transcription's: " + (d.get("kind") or "not sorted")
            else:
                st = "three readings"
            n = len(sym); T[(st, "4+" if n >= 4 else "1-3")] += 1
            places.append(dict(page=r["page"], name=name, row=lid, mark=k, status=st, symbols=n, transcription=tex, first=f[1] if f else None, second=g[1] if g else None))
    os.makedirs(a.out, exist_ok=True)
    json.dump(places, open(f"{a.out}/key.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump({f"{n}|{l}": dict(page=r["page"], given=r["given"], at={str(k): v[1] for k, v in r["at"].items()}) for (n, l), r in R3.items() if r["kind"] == "transcribed"},
              open(f"{a.out}/first_reader_rows.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for k, v in sorted(T.items(), key=str):
        print(k if isinstance(k, str) else " | ".join(k), v)
    by = collections.defaultdict(collections.Counter)
    for p in places:
        by[p["page"]][p["status"][:1] if p["status"] in "CES" else "other"] += 1
    pages = sorted(p for p, c in by.items() if c["E"] or c["S"])
    print(f"pages with an E or S place: {len(pages)}:", " ".join(f"{p}(E{by[p]['E']} S{by[p]['S']} C{by[p]['C']} o{by[p]['other']})" for p in pages))


def page_rows(page, listed):
    """[(row, kind, text)] of a page in reading order.  listed: {row: text} of the rows under review (kind '*');
    the other rows as the expert transcribed them ('t') or as the edition's machine pass printed them ('m')."""
    import alignfmt, gaps2930 as G
    from formulas import macros_of
    M = page_rows.M = getattr(page_rows, "M", None) or macros_of(open(f"{HERE}/PB-MathLog27-30.tex", encoding="utf-8").read())
    al = alignfmt.load(page) or {}; blk = alignfmt.block_of(page) if al else None
    ap = f"{HERE}/annotations/gaps2930/p{page:03d}.json"
    machine = {int(k): v["text"] for k, v in json.load(open(ap, encoding="utf-8"))["rows"].items()} if os.path.exists(ap) else {}
    boxes = {l["line"]: l["bbox"] for l in json.load(open(f"{HERE}/data/lines/p{page:03d}/lines.json"))["lines"]} if os.path.exists(f"{HERE}/data/lines/p{page:03d}/lines.json") else {}
    rows = []
    for lid in sorted(set(al) | set(machine) | set(listed)):
        if lid in listed:
            rows.append((lid, "*", listed[lid]))
        elif lid in machine:
            rows.append((lid, "m", " ".join(machine[lid].replace("<sup>?</sup>", "").split())))
        else:
            rec = al.get(lid) or {}
            toks = [blk["tokens"][i] for i in rec["spec"] if isinstance(i, int) and i < len(blk["tokens"])] if isinstance(rec.get("spec"), list) else []
            text = G.expert_text(toks, lambda tex: "$" + " ".join(tex.split()) + "$", M) if toks else ""
            if text:
                rows.append((lid, "t", text))
    return rows


def cmd_packets(a):
    """OUT/readers/<arm>NN: page folders for the readers.  Pages are dealt in order of their number of marked rows,
    so that the readers get like loads; the key stays in OUT/key.json."""
    import shutil
    from PIL import Image, ImageDraw, ImageFont, ImageOps
    key = json.load(open(f"{a.out}/key.json", encoding="utf-8")) if not a.edition else []
    first = json.load(open(f"{a.out}/first_reader_rows.json", encoding="utf-8")) if not a.edition else {}
    pages = sorted({p["page"] for p in key if p["status"] in ("E", "S")}) if not a.pages else [int(x) for x in a.pages.split(",")]
    font = lambda n: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", n)
    loads = []; index = []
    if a.edition:                                        # the edition's machine-read rows: every row of the pages named that holds a formula picked by --rows
        pick = json.load(open(a.rows, encoding="utf-8")) if a.rows else None
        for page in pages:
            name = f"p{page:03d}"; listed = {}; numbers = {}
            rows = json.load(open(f"{HERE}/annotations/gaps2930/{name}.json", encoding="utf-8"))["rows"]
            for lid, r in rows.items():
                if not r.get("formulas") or (pick is not None and int(lid) not in pick.get(name, [])):
                    continue
                text = " ".join(re.sub(r"\[(\$[^$]*\$)\?\]", r"\1", r["text"].replace("<sup>?</sup>", "")).split())
                fl = [(j, j, m) for j, m in enumerate(re.findall(r"\$[^$]*\$", text), 1)]
                if fl:
                    listed[int(lid)] = text; numbers[int(lid)] = fl
            if listed:
                loads.append((len(listed), page, page_rows(page, listed), listed, numbers))
        pages = []
    for page in pages:
        name = f"p{page:03d}"; listed = {}; numbers = {}
        for k, r in first.items():
            n, lid = k.split("|"); lid = int(lid)
            if n != name or not any(p["name"] == name and p["row"] == lid for p in key):
                continue
            words = r["given"].split(); marks = [i for i, w in enumerate(words, 1) if "¤" in w]; fl = []
            for j, m in enumerate(marks, 1):
                f = r["at"].get(str(m))
                if f is not None:
                    words[m - 1] = words[m - 1].replace("¤", f, 1); fl.append((j, m, f))
            listed[lid] = " ".join(words); numbers[lid] = fl
        rows = page_rows(page, listed); loads.append((len(listed), page, rows, listed, numbers))
    loads.sort(reverse=True); N = a.readers
    for i, (n, page, rows, listed, numbers) in enumerate(loads):
        rd = f"{a.out}/readers/{a.arm}{i % N + 1:02d}"; d = f"{rd}/page{page:03d}"; os.makedirs(d, exist_ok=True)
        with open(f"{d}/text.md", "w", encoding="utf-8") as f:
            f.write(f"# Page {page}\n\nRows marked `*` are yours; `t` = the expert's transcription, `m` = another machine reading (context).\n\n")
            for lid, kind, text in rows:
                f.write(f"r{lid:02d} {kind}  {text}\n")
                if kind == "*":
                    for j, m, tex in numbers[lid]:
                        f.write(f"        r{lid:02d}.{j} = {tex}\n")
            f.write("\n")
        index.append(dict(reader=os.path.basename(rd), page=page, rows=sorted(listed), formulas=[f"r{lid:02d}.{j}" for lid in sorted(numbers) for j, _, _ in numbers[lid]],
                          marks={f"r{lid:02d}.{j}": m for lid in numbers for j, m, _ in numbers[lid]}))
        shutil.copyfile(f"{HERE}/config/{'scholar_sense_only' if a.no_ink else 'scholar'}.md", f"{rd}/TASK.md")
        if a.no_ink:
            continue
        bp = next(f"{g}/lines/p{page:03d}.json" for g in (G3, f"{HERE}/data/gaps2930/G1", f"{HERE}/data/gaps2930/G2") if os.path.exists(f"{g}/lines/p{page:03d}.json"))
        boxes = {l["line"]: l["bbox"] for l in json.load(open(bp))["lines"]}
        im = Image.open(f"{HERE}/data/pages/p{page:03d}.png").convert("L"); W, H = im.size
        sc = 1200 / W; ov = im.resize((1200, int(H * sc)), Image.LANCZOS).convert("RGB"); dr = ImageDraw.Draw(ov)
        for lid, (x0, y0, x1, y1) in sorted(boxes.items()):
            if lid in listed:
                dr.rectangle((x0 * sc - 3, y0 * sc - 2, x1 * sc + 3, y1 * sc + 2), outline=(200, 0, 0), width=2)
            if any(lid == r[0] for r in rows):
                dr.text((max(0, x0 * sc - 34), (y0 + y1) / 2 * sc - 9), f"{lid}", fill=(200, 0, 0) if lid in listed else (0, 0, 200), font=font(15))
        ov.save(f"{d}/overview.jpg", quality=88)
        cuts = []
        for lid in sorted(listed):
            x0, y0, x1, y1 = boxes[lid]; h = y1 - y0
            box = (max(0, x0 - 30), max(0, y0 - int(0.45 * h) - 6), min(W, x1 + 30), min(H, y1 + int(0.45 * h) + 6)); c = im.crop(box)
            k = min(2.4, 1900 / c.width); c = ImageOps.autocontrast(c.resize((int(c.width * k), int(c.height * k)), Image.LANCZOS), cutoff=0.5); cuts.append((lid, c))
        for s0 in range(0, len(cuts), 3):
            part = cuts[s0:s0 + 3]; Wd = max(c.width for _, c in part) + 20; Ht = sum(c.height + 44 for _, c in part)
            can = Image.new("L", (Wd, Ht), 255); dc = ImageDraw.Draw(can); y = 4
            for lid, c in part:
                dc.text((8, y), f"r{lid:02d}", fill=0, font=font(26)); y += 34; can.paste(c, (10, y)); y += c.height + 10
            can.save(f"{d}/rows_{s0 // 3 + 1}.png")
        if not os.path.isdir(f"{d}/notation"):
            shutil.copytree(f"{HERE}/config/notation", f"{d}/notation")
    json.dump(index, open(f"{a.out}/readers/{a.arm}_index.json", "w"), indent=1)
    for i in range(N):
        mine = [x for x in index if x["reader"] == f"{a.arm}{i + 1:02d}"]
        print(f"{a.arm}{i + 1:02d}: pages {[x['page'] for x in mine]} | marked rows {sum(len(x['rows']) for x in mine)} | formulas {sum(len(x['formulas']) for x in mine)}")


def read_answers(folders):
    out = {}
    for d in folders:
        for pd in sorted(os.listdir(d)):
            m = re.match(r"page(\d+)$", pd); f = f"{d}/{pd}/formulas.tsv"
            if not m or not os.path.exists(f):
                continue
            for line in open(f, encoding="utf-8"):
                p = [x.strip() for x in line.rstrip("\n").split("\t")]
                mm = re.match(r"r(\d+)\.(\d+)$", p[0]) if p else None
                if not mm or len(p) < 4:
                    continue
                c = re.sub(r"[^0-9.]", "", p[3]); out[(int(m.group(1)), int(mm.group(1)), int(mm.group(2)))] = dict(verdict=p[1].lower(), formula=p[2], cert=int(float(c)) if c else 0, note=" | ".join(p[4:6]))
    return out


def cmd_score(a):
    """The readers' answers against the key.  A formula counts as changed when the answer says change, its certainty
    is at least --min and its formula is not the first reader's symbol for symbol."""
    from formulas import fnorm, macros_of, expand
    import formula_check as FC
    key = json.load(open(f"{a.out}/key.json", encoding="utf-8")); index = json.load(open(f"{a.out}/readers/{a.arm}_index.json"))
    ans = read_answers([d for d in a.folders.split(",") if d]); T = collections.Counter(); lines = []
    num = {}                                             # (page, row, mark) -> number of the formula in its row
    for x in index:
        for tag, m in x["marks"].items():
            mm = re.match(r"r(\d+)\.(\d+)$", tag); num[(x["page"], int(mm.group(1)), m)] = int(mm.group(2))
    sy = lambda t: tuple(FC.symbols(t) or ()) if t else ()
    for p in key:
        j = num.get((p["page"], p["row"], p["mark"]))
        if j is None or p["first"] is None:
            continue
        cl = p["status"] if p["status"] in ("C", "E", "S") else "S2" if "garbled" in p["status"] else "X" if p["status"] == "three readings" else "open"
        size = "4+" if p["symbols"] >= 4 else "1-3"
        an = ans.get((p["page"], p["row"], j))
        if an is None:
            T[(cl, size, "no answer")] += 1; continue
        first = sy(p["first"]); truth = tuple(fnorm(p["transcription"]) or ()) if cl in ("C", "E", "X") else first if cl in ("S", "S2") else None
        changed = an["verdict"].startswith("change") and an["cert"] >= a.min and sy(an["formula"]) != first
        final = sy(an["formula"]) if changed else first
        if cl in ("E", "X"):
            st = "repaired" if final == truth else "changed, not to the key" if changed else "left as it was"
        elif cl == "open":
            st = "changed" if changed else "left as it was"
        else:
            st = "broken" if changed else "kept"
        T[(cl, size, st)] += 1; T[(cl, size, "all")] += 1
        if changed or cl in ("E", "X"):
            lines.append(dict(page=p["page"], row=p["row"], n=j, cl=cl, st=st, cert=an["cert"], first=p["first"], answer=an["formula"], key=p["transcription"] if cl in ("C", "E", "X") else None, note=an["note"]))
    names = {"C": "first reader right (as the transcription)", "S": "first reader right (the transcription slips; photograph looked at)", "S2": "first reader right (the transcription's formula garbled as typed)",
             "E": "first reader wrong, a second blind reader had the transcription's", "X": "first reader wrong, a second blind reader wrong too", "open": "not decided earlier, or another way of typing"}
    for cl in ("E", "X", "C", "S", "S2", "open"):
        for size in ("4+", "1-3"):
            if T[(cl, size, "all")] or T[(cl, size, "no answer")]:
                print(f"{names[cl]:72s} {size:4s}", {k[2]: v for k, v in sorted(T.items()) if k[:2] == (cl, size)})
    json.dump(lines, open(f"{a.out}/score_{a.arm}_{a.min}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def pair_third(text, entries):
    """The formulas of a printed row and, for each third reading of the row, which of them it belongs to:
    (formulas, {number of the formula, from 0: entry}).  A formula whose spelling stands more than once in the row
    is told apart by the entry's place among the row's tokens (`token_index`): the nearest free one is taken."""
    toks = re.findall(r"\$[^$]*\$[^\s$]*|\S+", text); at = [i for i, t in enumerate(toks) if t.startswith("$")]
    fs = [re.match(r"\$[^$]*\$", toks[i]).group(0) for i in at]; used = {}
    for e in entries:
        free = [j for j, f in enumerate(fs) if j not in used and f == e["text"]]
        if free:
            k = e.get("token_index")
            used[min(free, key=lambda j: (abs(at[j] - k) if k is not None else 0, j))] = e
    return fs, used


def edition_places(out, arm="d"):
    """The formulas of the edition packets with the three earlier readings of those that two readers typed
    differently: [{page, row, n, first, second, third, same_as, mark}] (n = number of the formula in its row)."""
    R = json.load(open(f"{HERE}/annotations/gaps2930/answers/third/third_readings.json", encoding="utf-8"))["pages"]; places = []
    for x in json.load(open(f"{out}/readers/{arm}_index.json")):
        name = f"p{x['page']:03d}"; rows = {int(k): v for k, v in json.load(open(f"{HERE}/annotations/gaps2930/{name}.json", encoding="utf-8"))["rows"].items()}
        for lid in x["rows"]:
            raw = rows[lid]["text"]; text = " ".join(re.sub(r"\[(\$[^$]*\$)\?\]", r"\1", raw.replace("<sup>?</sup>", "")).split())
            fs, used = pair_third(text, R.get(name, {}).get(f"{lid:02d}", []))
            for j, f in enumerate(fs):
                e = used.get(j)
                places.append(dict(page=x["page"], row=lid, n=j + 1, first=f, second=e["second"] if e else None, third=e["third"] if e else None,
                                   same_as=e["same_as"] if e else "never doubtful", mark=("[" + f + "?]") in raw))
    return places


BAR_OFF = "the bar is the ruled line of the inference: formula as typed, printed without a doubt mark"
BAR_NOTE = "the bar is the ruled line of the inference: formula and mark as before"


def without_bar(tex):
    r"""`$\overline{X}$` with the bar over the whole formula -> `$X$`; None for anything else (a barred single letter too)."""
    m = re.fullmatch(r"\$\s*\\overline\{(.*)\}\s*\$", tex or "")
    if not m:
        return None
    d = 0
    for ch in m.group(1):
        d += (ch == "{") - (ch == "}")
        if d < 0:
            return None
    x = m.group(1).strip()
    return None if d or len(x) < 2 or re.fullmatch(r"\\?[A-Za-z]+", x) else f"${x}$"


def verdict_and_act(p, an, minimum=60, bar_pages=(), sy=None, line_noted=False):
    """The registered rules (notebook H26b, H26c) for one formula: p = the place with the three earlier readings,
    an = the scholar's answer {verdict, formula, cert}.  Returns (what the scholar did, what is done in print).
    A formula changes in print only where a blind reader had typed the scholar's formula symbol for symbol (H26b),
    or where, on the pages of the syllogisms, the scholar takes a bar over the whole formula for the ruled line of
    the inference (H26c: every reader saw that stroke; the argument chooses what it is)."""
    f1, f2, f3, fs = sy(p["first"]), sy(p["second"]), sy(p["third"]), sy(an["formula"])
    if an["verdict"].startswith("change") and not fs:
        # A missing third reading and a blank proposal cannot corroborate each other.
        raise ValueError(f"Empty scholar change on page {p['page']}, row {p['row']}, formula {p['n']}")
    if an["verdict"].startswith("open"):
        v = "open"
    elif not an["verdict"].startswith("change") or fs == f1 or an["cert"] < minimum:
        v = "keeps the printed formula"
    elif fs == f2 and fs == f3:
        v = "changes to the formula of both other readers"
    elif fs == f2:
        v = "changes to the second reader's formula"
    elif fs == f3:
        v = "changes to the third reader's formula"
    else:
        v = "changes to a formula no reader typed"
    changed = v.startswith("changes"); plain = without_bar(p["first"])
    if p["page"] in bar_pages and plain and ((changed and fs == sy(plain)) or line_noted):
        # H26c (rule fixed after the readers' notes were read; see the notebook): on the pages of the syllogisms a bar
        # over a whole conclusion is the ruled line between premises and conclusion, typed so by the transcription
        # itself (p. 50, l. 20).  It is another way of typing the same ink, so nothing changes in the formula.  The
        # doubt mark comes off where every reader who typed the place has the same signs under the stroke.
        alike = all(x in (f1, sy(plain)) for x in (f2, f3) if x is not None) and (f3 is not None or p["same_as"] == "never doubtful")
        return ("says that the bar over the formula is the ruled line of the inference", BAR_OFF if alike else BAR_NOTE)
    if changed and p["same_as"] in ("collator", "never doubtful"):
        act = "set the doubt mark, the scholar's formula to block G"      # against two blind readings: the printed formula stays, with a mark
    elif v == "changes to the formula of both other readers":
        act = "print the scholar's formula, no mark"
    elif v in ("changes to the second reader's formula", "changes to the third reader's formula"):
        act = "print the scholar's formula with the doubt mark"
    elif changed:
        act = "block G only"
    elif v == "open":
        act = "note in block G"
    else:
        act = "nothing"
    return v, act


def cmd_edition_score(a):
    """The scholar's answers on the edition's rows against the three earlier readings of each formula.  Writes
    OUT/edition_score.json: every formula with the scholar's verdict and what the registered rule does with it.
    --bar-pages: pages where a bar over a whole formula is taken as the ruled line of an inference when the reader says so (H26c)."""
    import formula_check as FC
    sy = lambda t: tuple(FC.symbols(t) or ()) if t else None
    bar_pages = tuple(int(x) for x in a.bar_pages.split(",")) if a.bar_pages else ()
    ans = read_answers([d for d in a.folders.split(",") if d]); T = collections.Counter(); out = []
    names = {"second": "second and third reader alike, the printed formula another", "collator": "third reader as the printed formula (mark taken off earlier)",
             "neither": "three readers, three formulas", "none": "third reader typed none", "never doubtful": "two readers alike from the start (control)"}
    for p in edition_places(a.out, a.arm):
        an = ans.get((p["page"], p["row"], p["n"])); cl = names[p["same_as"]]
        if an is None:
            T[(cl, "no answer")] += 1; continue
        # a `keep` that says in words that the stroke is the line (or rule) of the inference
        noted = not an["verdict"].startswith(("change", "open")) and bool(re.search(r"inference line|rule of inference|line of the inference", an["note"]))
        v, act = verdict_and_act(p, an, a.min, bar_pages, sy, line_noted=noted); answer = an["formula"]
        if act in (BAR_OFF, BAR_NOTE):
            answer = without_bar(p["first"])
        T[(cl, v)] += 1; T[(cl, "all")] += 1; T[("what is done", act)] += 1
        out.append(dict(p, verdict=v, act=act, cert=an["cert"], answer=answer, note=an["note"]))
    for cl in names.values():
        if T[(cl, "all")] or T[(cl, "no answer")]:
            print(f"{cl:66s}", {k[1]: v for k, v in sorted(T.items()) if k[0] == cl})
    print({k[1]: v for k, v in sorted(T.items()) if k[0] == "what is done"})
    json.dump(out, open(a.save or f"{a.out}/edition_score.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def main():
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("edition-score"); p.add_argument("out"); p.add_argument("folders"); p.add_argument("--arm", default="d"); p.add_argument("--min", type=int, default=60); p.add_argument("--bar-pages", help="pages where a bar over a whole formula may be the ruled line of an inference (H26c)")
    p.add_argument("--save", help="write here in place of OUT/edition_score.json"); p.set_defaults(f=cmd_edition_score)
    p = sub.add_parser("places"); p.add_argument("out"); p.set_defaults(f=cmd_places)
    p = sub.add_parser("packets"); p.add_argument("out"); p.add_argument("--readers", type=int, default=4); p.add_argument("--arm", default="d"); p.add_argument("--no-ink", action="store_true")
    p.add_argument("--pages"); p.add_argument("--edition", action="store_true", help="rows of annotations/gaps2930 (the edition's machine-read rows) in place of the test rows")
    p.add_argument("--rows", help="with --edition: JSON {page name: [rows]} of the rows to mark; default every row with a formula"); p.set_defaults(f=cmd_packets)
    p = sub.add_parser("score"); p.add_argument("out"); p.add_argument("folders"); p.add_argument("--arm", default="d"); p.add_argument("--min", type=int, default=60); p.set_defaults(f=cmd_score)
    a = ap.parse_args(); a.f(a)


if __name__ == "__main__":
    main()
