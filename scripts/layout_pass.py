#!/usr/bin/env python3
"""A layout step for pages read by pipeline.py: what is struck out, which rows are insertions and where they belong.

    layout_pass.py make  RUN OUT [--sub readings_corrected] [--only NAMES] [--pages LO-HI]
    layout_pass.py apply RUN OUT [--sub readings_corrected] [--to PREFIX]

`make` writes the folder for a reader who looks at the page as a whole and changes no word (config/layout.md):
OUT/pages/pNNN.jpg (reduced page, rows framed and numbered), pNNN_top/_bottom.jpg (the halves, enlarged),
pNNN_plain.jpg, pNNN.txt (rows with numbered words of the reading in RUN/SUB), OUT/rows/pNNN/rRR.jpg (strips),
OUT/answers/.  Pages are numbered by their position in RUN/pages.json, as in the reading passes.

`apply` reads OUT/answers/pNNN.json and writes three presentations of the same words next to RUN/SUB:
    PREFIX_layers   insertions put at their targets, nothing removed
    PREFIX_nostruck struck words removed, rows left where they stand
    PREFIX_survive  struck words removed and insertions put at their targets
    PREFIX_marked   as layers, the struck words written ~~so~~ (for reports)
(default PREFIX = SUB + "_layout").  Each row keeps its `layout` entry.  Entries the reader called unsure are
kept in the record and not applied.  Moves reach across pages: an insertion whose target is another page (by the
number the writer gave it, `page_number` in that page's answers) goes to the mark recorded there, or to that
page's end.
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(HERE, "scripts"), os.path.join(HERE, "src")]
COL = [(200, 30, 30), (20, 140, 20), (30, 30, 210), (200, 120, 0), (150, 0, 150), (0, 140, 150)]
PAD_X, PAD_Y = 30, 12


def row_text(l):
    c = l.get("corrected")
    if c is not None:
        return "" if c.get("emptied") is not None else (c["text"] if c.get("text") is not None else l.get("lm_text", ""))
    return l.get("lm_text", l.get("greedy", ""))


def fingerprint(lines):
    import hashlib
    return hashlib.sha1("\n".join(f"{l['line']}|{row_text(l)}" for l in lines).encode("utf-8")).hexdigest()[:16]


def frame_print(boxes, lines):
    import hashlib
    return hashlib.sha1(json.dumps([[l["line"]] + [int(v) for v in boxes[l["line"]]] for l in lines]).encode()).hexdigest()[:16]


def chosen(run, a):
    names = [p["name"] for p in json.load(open(f"{run}/pages.json"))]
    num = {n: k for k, n in enumerate(names, 1)}
    if a.only:
        names = [n for n in names if n in set(a.only.split(","))]
    if a.pages:
        lo, hi = (int(x) for x in a.pages.split("-"))
        names = [n for n in names if lo <= num[n] <= hi]
    return [(num[n], n) for n in names]


def make(a):
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.load_default(size=44)
    for d in ("pages", "rows", "answers"):
        os.makedirs(f"{a.out}/{d}", exist_ok=True)
    meta = {}; prints = {}; frames = {}
    for k, name in chosen(a.run, a):
        f = f"{a.run}/{a.sub}/{name}.json"
        if not os.path.exists(f):
            continue
        R = json.load(open(f, encoding="utf-8"))
        boxes = {l["line"]: l["bbox"] for l in json.load(open(f"{a.run}/lines/{name}.json"))["lines"]}
        page = Image.open(f"{a.run}/pages/{name}.png").convert("RGB")
        over = page.copy(); dr = ImageDraw.Draw(over)
        os.makedirs(f"{a.out}/rows/p{k:03d}", exist_ok=True)
        txt = [f"PAGE {k:03d}", ""]
        for l in R["lines"]:
            x0, y0, x1, y1 = boxes[l["line"]]; c = COL[l["line"] % len(COL)]
            dr.rectangle((x0, y0, x1, y1), outline=c, width=3)
            lab = str(l["line"]); tw = dr.textlength(lab, font=font)
            lx = x0 - tw - 10 if x0 - tw - 10 >= 0 else x0 + 6
            dr.rectangle((lx - 4, y0 + 2, lx + tw + 4, y0 + 50), fill=(255, 255, 255))
            dr.text((lx, y0 + 2), lab, fill=c, font=font)
            page.crop((max(0, x0 - PAD_X), max(0, y0 - PAD_Y), min(page.width, x1 + PAD_X), min(page.height, y1 + PAD_Y))).save(
                f"{a.out}/rows/p{k:03d}/r{l['line']:02d}.jpg", quality=92)
            toks = row_text(l).split()
            txt.append(f"row {l['line']:02d} | " + (" ".join(f"{i}:{t}" for i, t in enumerate(toks, 1)) if toks else "(nothing read)"))
        W, H = over.size
        s = 1500 / H
        over.resize((int(W * s), 1500)).save(f"{a.out}/pages/p{k:03d}.jpg", quality=85)
        page.resize((int(W * s), 1500)).save(f"{a.out}/pages/p{k:03d}_plain.jpg", quality=85)
        s2 = min(1.0, 1560 / W)
        for tag, (u, v) in (("top", (0, int(0.56 * H))), ("bottom", (int(0.44 * H), H))):
            h = over.crop((0, u, W, v)); h.resize((int(W * s2), int((v - u) * s2))).save(f"{a.out}/pages/p{k:03d}_{tag}.jpg", quality=85)
        open(f"{a.out}/pages/p{k:03d}.txt", "w", encoding="utf-8").write("\n".join(txt) + "\n")
        meta[f"{k:03d}"] = name; prints[name] = fingerprint(R["lines"]); frames[name] = frame_print(boxes, R["lines"])
    import shutil
    shutil.copyfile(f"{HERE}/config/layout.md", f"{a.out}/INSTRUCTIONS.md")
    old = json.load(open(f"{a.out}/pages.json")) if os.path.exists(f"{a.out}/pages.json") else {}
    old.update(meta); json.dump(old, open(f"{a.out}/pages.json", "w"), indent=1)
    mf = json.load(open(f"{a.out}/made_from.json")) if os.path.exists(f"{a.out}/made_from.json") else dict(rows={})
    mf["sub"] = a.sub; mf["rows"].update(prints); mf.setdefault("frames", {}).update(frames)
    json.dump(mf, open(f"{a.out}/made_from.json", "w"), indent=1)
    print(f"layout step: {len(meta)} pages -> {a.out} (answers go to {a.out}/answers/pNNN.json)")


def used(e):
    return e.get("sure") in ("sure", "probable")


def _digits(x):
    d = "".join(ch for ch in str(x if x is not None else "") if ch.isdigit())
    return d.lstrip("0") or ("0" if d else "")


def destination_pages(pages):
    """Resolve writer numbers once for the reader's notes and the assembled text.

    The writer can reuse a cancelled leaf's number. Only row-level cancellation of
    every detected row or an explicit page flag excludes it. Do not guess from a
    low word count, free-text remarks, or which candidate was photographed first.
    """
    live, excluded = {}, set()
    for P in pages:
        number = _digits(P.get("number"))
        if not number:
            continue
        struck = {e["row"] for e in P["rows"] if e.get("struck") == "all"}
        if P.get("cancelled") is True or all(l["line"] in struck for l in P["lines"]):
            excluded.add(number)
            continue
        live.setdefault(number, []).append(P)
    problems = {n: "cancelled or empty" for n in excluded if n not in live}
    problems.update({n: "ambiguous" for n, choices in live.items() if len(choices) > 1})
    return {n: choices[0] for n, choices in live.items() if len(choices) == 1}, problems


def present_run(pages, struck, moves, sources=False):
    """One presentation of a run.  pages: [dict(name, lines, rows (applied entries), marks, number, order)], in the run's
    order.  Returns ({name: {line: text}}, notes).  Words are removed (struck) or moved (insertions, pieces); none is changed.
    struck="mark" keeps the struck words and writes them as ~~word~~.  With sources=True a third value gives, for
    every word of the result, where it stood: {name: {line: [(page name, line, word position), ...]}}.  The result is
    built from these locations and checked: every word of the reading appears exactly once, or not at all if struck.
    A move whose target row itself moves travels with that row (a block for page 12 that calls for a block from page 15).
    A move is left out, with a note, when its target does not exist, leads back to itself, or is another page that is
    not among `pages`."""
    notes = []
    toks = {(P["name"], l["line"]): row_text(l).split() for P in pages for l in P["lines"]}
    gone = {k: set() for k in toks}
    if struck:
        for P in pages:
            for e in P["rows"]:
                k = (P["name"], e.get("row"))
                if k in toks and "struck" in e:
                    gone[k] |= set(range(1, len(toks[k]) + 1)) if e["struck"] == "all" else {int(x) for x in e["struck"] if 1 <= int(x) <= len(toks[k])}
    taken = {k: set() for k in toks}                              # positions moved away from a row
    ins = {}                                                      # (name, line) -> [(after position, sequence number, move)]
    whole = {}                                                    # row that leaves as a whole -> its move
    used_marks = set()
    if moves:
        by_number, problems = destination_pages(pages)
        seq = 0
        for P in pages:
            for e in P["rows"]:
                src = (P["name"], e.get("row"))
                if e.get("role") not in ("insertion", "piece") or not isinstance(e.get("target"), dict) or src not in toks:
                    continue
                t = e["target"]
                if t.get("page") is not None and t.get("row") is None:
                    number = _digits(t["page"])
                    Q = by_number.get(number)
                    if number in problems:
                        notes.append(f"{P['name']} row {e['row']}: target page {t['page']} is {problems[number]}; left in place"); continue
                    if Q is None or Q is P:
                        notes.append(f"{P['name']} row {e['row']}: target page {t['page']} is not among the pages; left in place"); continue
                    m = next((m for i, m in enumerate(Q["marks"]) if (Q["name"], i) not in used_marks and (Q["name"], m.get("row")) in toks
                              and (m.get("from_page") is None or not P.get("number") or _digits(m["from_page"]) == _digits(P["number"]))), None)
                    if m is not None:
                        used_marks.add((Q["name"], Q["marks"].index(m))); tgt = (Q["name"], m["row"]); after = int(m.get("after_word") or 0)
                    else:
                        last = max(l["line"] for l in Q["lines"]); tgt = (Q["name"], last); after = 10 ** 6
                        notes.append(f"{P['name']} row {e['row']}: no mark found on page {t['page']}; put at its end")
                else:
                    tgt = (P["name"], t.get("row")); after = int(t.get("after_word") or 0)
                # A position or row can appear twice in a reader's list. Preserve the first
                # occurrence and the requested order. Equal spellings at distinct positions stay.
                if e.get("words"):
                    pos = [int(x) for x in e["words"] if 1 <= int(x) <= len(toks[src]) and int(x) not in taken[src]]
                    if len(set(pos)) < len(pos):
                        notes.append(f"{P['name']} row {e['row']}: repeated word position in one move; counted once")
                        pos = list(dict.fromkeys(pos))
                    mv = dict(kind="words", src=src, pos=pos, tgt=tgt, label=f"{P['name']} row {e['row']}")
                else:
                    rows = [k for k in [src] + [(P["name"], r) for r in e.get("continues") or []] if k in toks and k not in whole]
                    if len(set(rows)) < len(rows):
                        notes.append(f"{P['name']} row {e['row']}: repeated row in one move; counted once")
                        rows = list(dict.fromkeys(rows))
                    mv = dict(kind="rows", rows=rows, tgt=tgt, label=f"{P['name']} row {e['row']}")
                if tgt not in toks or tgt == src or (mv["kind"] == "rows" and (not mv["rows"] or tgt in mv["rows"])):
                    notes.append(f"{mv['label']}: target row {tgt[1]} missing or part of the moved text; left in place"); continue
                # a move whose target leaves with another move travels with it; a ring of such moves is not applied
                k, seen = tgt, set()
                while k in whole and k not in seen:
                    seen.add(k); k = whole[k]["tgt"]
                if k in whole or (mv["kind"] == "rows" and k in mv["rows"]):
                    notes.append(f"{mv['label']}: its target leads back to itself; left in place"); continue
                if mv["kind"] == "words":
                    taken[src] |= set(pos)
                else:
                    for r in mv["rows"]:
                        whole[r] = mv
                ins.setdefault(tgt, []).append((after, seq, mv)); seq += 1

    if moves:                                                     # a mark that no block answered: the record is incomplete there
        for P in pages:
            for i, m in enumerate(P["marks"]):
                if (P["name"], i) not in used_marks:
                    notes.append(f"{P['name']} row {m.get('row')}: a mark calls for text from page {m.get('from_page')}; no entry of that page supplies it")

    def keep(k, x):
        return struck == "mark" or x not in gone[k]

    def word(k, x):
        return f"~~{toks[k][x - 1]}~~" if struck == "mark" and x in gone[k] else toks[k][x - 1]

    def render(k):
        """Words of row k where they stand now, with everything that is to be read inside it."""
        pend = sorted(ins.get(k, []), key=lambda x: x[:2]); new = []
        def flush(upto):
            while pend and pend[0][0] <= upto:
                mv = pend.pop(0)[2]
                if mv["kind"] == "words":
                    new.extend((mv["src"], x) for x in mv["pos"] if keep(mv["src"], x))
                else:
                    for r in mv["rows"]:
                        new.extend(render(r))
        flush(0)
        for x, w in enumerate(toks[k], 1):
            if keep(k, x) and x not in taken[k]:
                new.append((k, x))
            flush(x)
        flush(10 ** 7)
        return new

    src = {P["name"]: {l["line"]: ([] if (P["name"], l["line"]) in whole else render((P["name"], l["line"]))) for l in P["lines"]} for P in pages}
    placed = [loc for rows in src.values() for locs in rows.values() for loc in locs]
    every = {(k, x) for k, ts in toks.items() for x in range(1, len(ts) + 1)}
    dropped = {(k, x) for k in toks for x in gone[k]} if struck is True else set()
    assert len(placed) == len(set(placed)) and set(placed) == every - dropped, "the layout step lost or doubled a word"
    out = {n: {line: " ".join(word(k, x) for k, x in locs) for line, locs in rows.items()} for n, rows in src.items()}
    if sources:
        return out, notes, {n: {line: [(k[0], k[1], x) for k, x in locs] for line, locs in rows.items()} for n, rows in src.items()}
    return out, notes


def present(lines, ans, struck, moves):
    """One page alone (tests and simple use): {line: text}."""
    return present_run([dict(name="p", lines=lines, rows=ans, marks=[], number=None, order=None)], struck, moves)[0]["p"]


def apply(a):
    pre = a.to or a.sub + "_layout"
    cnt = dict(struck_all=0, struck_part=0, insertion=0, piece=0, other_page=0, apart=0, heading=0, unsure=0, order=0, marks=0)
    pages = []; raw = {}
    for k, name in chosen(a.run, a):
        f, g = f"{a.run}/{a.sub}/{name}.json", f"{a.out}/answers/p{k:03d}.json"
        if not os.path.exists(f):
            continue
        R = json.load(open(f, encoding="utf-8"))
        A = json.load(open(g, encoding="utf-8")) if os.path.exists(g) else None
        rows = [e for e in (A or {}).get("rows", []) if isinstance(e, dict) and isinstance(e.get("row"), int)]
        for e in rows:
            if not used(e):
                cnt["unsure"] += 1; continue
            if e.get("struck") == "all": cnt["struck_all"] += 1
            elif e.get("struck"): cnt["struck_part"] += 1
            if e.get("role") in cnt: cnt[e["role"]] += 1
            cnt["other_page"] += isinstance(e.get("target"), dict) and e["target"].get("page") is not None and e["target"].get("row") is None
        marks = [m for m in (A or {}).get("marks") or [] if isinstance(m, dict) and used(m)]
        cnt["marks"] += len(marks); cnt["order"] += bool((A or {}).get("order"))
        pages.append(dict(name=name, lines=R["lines"], rows=[e for e in rows if used(e)], marks=marks, number=(A or {}).get("page_number"),
                          cancelled=(A or {}).get("cancelled") is True, order=(A or {}).get("order")))
        raw[name] = (R, A, g, {e["row"]: e for e in rows})
    done = sum(A is not None for _, A, _, _ in raw.values())
    made = json.load(open(f"{a.out}/made_from.json")) if os.path.exists(f"{a.out}/made_from.json") else {}
    stale = [P["name"] for P in pages if raw[P["name"]][1] is not None and P["name"] in made.get("rows", {})
             and made["rows"][P["name"]] != fingerprint(P["lines"])]
    if stale:
        print(f"  ! the layout record of {len(stale)} pages was made for another reading of their rows; word positions may be off: {', '.join(stale[:6])}")
    for tag, (st, mv) in (("layers", (False, True)), ("nostruck", (True, False)), ("survive", (True, True)), ("marked", ("mark", True))):
        texts, notes, srcs = present_run(pages, st, mv, sources=True)
        os.makedirs(f"{a.run}/{pre}_{tag}", exist_ok=True)
        for P in pages:
            R, A, g, by = raw[P["name"]]
            out = json.loads(json.dumps(R))
            for l in out["lines"]:
                l["corrected"] = dict(l.get("corrected") or {}, text=texts[P["name"]][l["line"]])
                l["corrected"].pop("emptied", None)
                l["layout_sources"] = srcs[P["name"]][l["line"]]          # where each word of this row stood: page, row, position
                if l["line"] in by:
                    l["layout"] = by[l["line"]]
            order = P["order"] if mv else None
            if order and sorted(order) == sorted(l["line"] for l in out["lines"]):
                pos = {r: i for i, r in enumerate(order)}
                out["lines"].sort(key=lambda l: pos[l["line"]]); out["layout_order"] = order
            out["layout"] = dict(answers=g if A is not None else None, presentation=tag)
            json.dump(out, open(f"{a.run}/{pre}_{tag}/{P['name']}.json", "w", encoding="utf-8"), ensure_ascii=False)
        if tag == "survive":
            for n in notes:
                print("  note:", n)
    print(f"layout answers for {done} of {len(pages)} pages; applied: {cnt} -> {a.run}/{pre}_layers|nostruck|survive|marked")
    return done


def shown(out, key):
    """The rows as the reader of a record was shown them: {row: [words]}, from OUT/pages/pNNN.txt."""
    rows = {}
    for ln in open(f"{out}/pages/p{key}.txt", encoding="utf-8"):
        if ln.startswith("row "):
            head, _, rest = ln.rstrip("\n").partition(" | ")
            rows[int(head.split()[1])] = [] if rest.strip() == "(nothing read)" else [t.partition(":")[2] for t in rest.split(" ") if t]
    return rows


def owners(old, new):
    """For every word of a new reading of a row, the position (from 1) of the word of the old reading that it stands
    for: equal words keep their position, a replaced stretch is divided in proportion, an added word goes with the
    word before it (with the first word at the start of the row; 0 if the old reading had no word)."""
    import difflib
    own = [0] * len(new)
    sm = difflib.SequenceMatcher(None, [t.lower() for t in old], [t.lower() for t in new], autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        for d in range(j2 - j1):
            if tag == "equal":
                own[j1 + d] = i1 + d + 1
            elif tag == "replace":
                own[j1 + d] = i1 + (d * (i2 - i1)) // (j2 - j1) + 1
            else:
                own[j1 + d] = i1 if i1 > 0 else (1 if old else 0)
    return own


def carry_record(A, old, new):
    """A layout record made on one reading of a page's rows, re-addressed to another reading of the same rows.
    old, new: {row: [words]}.  Rows, roles, page numbers, order are facts about the ink and are copied; word
    positions go through owners().  Returns (record, notes)."""
    own = {r: owners(old.get(r, []), new[r]) for r in new}
    notes = []

    def these(r, pos):                                            # the new words standing for a list of old positions
        return [j + 1 for x in dict.fromkeys(int(v) for v in pos) for j, o in enumerate(own.get(r, [])) if o == x]

    def cut(r, k):                                                # "after old word k" as a place in the new reading
        k = int(k or 0)
        return len(new.get(r, [])) if k >= len(old.get(r, [])) > 0 else sum(o <= k for o in own.get(r, []))

    B = json.loads(json.dumps(A))
    for e in B.get("rows") or []:
        if not isinstance(e, dict) or not isinstance(e.get("row"), int):
            continue
        r = e["row"]
        if isinstance(e.get("struck"), list) and e["struck"]:
            e["struck"] = sorted(these(r, e["struck"]))
        if e.get("words"):
            e["words"] = these(r, e["words"])
            if not e["words"]:                                    # without words this entry would move the whole row
                notes.append(f"row {r}: the words of this entry have no counterpart in the new reading; its move is dropped")
                e["carried_without"] = dict(role=e.pop("role", None), target=e.pop("target", None)); e.pop("words")
        t = e.get("target")
        if isinstance(t, dict) and isinstance(t.get("row"), int) and t.get("after_word") is not None:
            t["after_word"] = cut(t["row"], t["after_word"])
    for m in B.get("marks") or []:
        if isinstance(m, dict) and isinstance(m.get("row"), int) and m.get("after_word") is not None:
            m["after_word"] = cut(m["row"], m["after_word"])
    return B, notes


def carry(a):
    """layout_pass.py carry RUN NEW_OUT --from OLD_OUT --sub NEW_SUB: the records of OLD_OUT, made on another reading
    of the same pages and rows, re-addressed to RUN/NEW_SUB.  Nothing is read from the pages; no reference is used."""
    old_pages = json.load(open(f"{a.source}/pages.json"))
    old_made = json.load(open(f"{a.source}/made_from.json")) if os.path.exists(f"{a.source}/made_from.json") else {}
    key_of = {name: key for key, name in old_pages.items()}
    os.makedirs(f"{a.out}/answers", exist_ok=True); os.makedirs(f"{a.out}/pages", exist_ok=True)
    meta = {}; prints = {}; frames = {}; done = same = 0
    for k, name in chosen(a.run, a):
        f = f"{a.run}/{a.sub}/{name}.json"; key = key_of.get(name)
        if key is None or not os.path.exists(f) or not os.path.exists(f"{a.source}/answers/p{key}.json"):
            continue
        R = json.load(open(f, encoding="utf-8"))
        boxes = {l["line"]: l["bbox"] for l in json.load(open(f"{a.run}/lines/{name}.json"))["lines"]}
        fp = frame_print(boxes, R["lines"]); old = shown(a.source, key)
        new = {l["line"]: row_text(l).split() for l in R["lines"]}
        if sorted(old) != sorted(new) or old_made.get("frames", {}).get(name, fp) != fp:
            print(f"  ! {name}: the rows of this reading are not the rows the record was made on; not carried"); continue
        A = json.load(open(f"{a.source}/answers/p{key}.json", encoding="utf-8"))
        B, notes = carry_record(A, old, new)
        B["carried"] = dict(source=a.source, rows_changed=sum(old[r] != new[r] for r in new))
        json.dump(B, open(f"{a.out}/answers/p{k:03d}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        open(f"{a.out}/pages/p{k:03d}.txt", "w", encoding="utf-8").write("\n".join(
            [f"PAGE {k:03d}", ""] + [f"row {r:02d} | " + (" ".join(f"{i}:{t}" for i, t in enumerate(new[r], 1)) if new[r] else "(nothing read)")
                                     for r in (l["line"] for l in R["lines"])]) + "\n")
        meta[f"{k:03d}"] = name; prints[name] = fingerprint(R["lines"]); frames[name] = fp
        done += 1; same += old == new
        for n in notes:
            print(f"  note: {name} {n}")
    json.dump(meta, open(f"{a.out}/pages.json", "w"), indent=1)
    json.dump(dict(sub=a.sub, rows=prints, frames=frames, carried_from=a.source), open(f"{a.out}/made_from.json", "w"), indent=1)
    print(f"layout records carried for {done} pages ({same} with every row read as before) -> {a.out}/answers")
    return done


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["make", "apply", "carry"]); ap.add_argument("run"); ap.add_argument("out")
    ap.add_argument("--sub", default="readings_corrected"); ap.add_argument("--only"); ap.add_argument("--pages"); ap.add_argument("--to")
    ap.add_argument("--from", dest="source", help="carry: the folder of the records to carry over")
    a = ap.parse_args()
    dict(make=make, apply=apply, carry=carry)[a.cmd](a)


if __name__ == "__main__":
    main()
