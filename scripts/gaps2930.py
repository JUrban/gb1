#!/usr/bin/env python
"""The rows of the 1929/30 manuscript that have no expert transcription, put through the chain's second pass.

Of the 2,650 text rows of the manuscript 1,310 have no transcription: 635 rows of shorthand (kind U; the edition
shows a machine reading with `¤` where a formula stands) and 675 rows that hold formulas only (kind F; the edition
says "formula, not transcribed").  This script makes, from the edition's own data, a run folder in the form that
`scripts/ms1927/collate.py` works on, so that the collator, the second formula reader and the letter judge of the
chain can be used on these rows unchanged:

    gaps2930.py run OUT [--pages 12,13,...] [--controls 2] [--seed 30]
        OUT/pages.json, map.json, pages/, lines/ (all rows of a page, the edition's row numbers),
        readings_corrected*/ (only the rows to be worked on), context/pNNN.tsv (the expert's transcription of the
        other rows, for the readers), controls.json (the evaluator's: which rows are controls)
    gaps2930.py groups OUT [--rows 45] [--max-pages 4]      pages grouped into packets, as --numbers lists
    gaps2930.py context OUT PACKET [PACKET ...]             context.tsv into every page folder of a packet made by
                                                            `collate.py packet`, and the paragraph into its BRIEF.md
    gaps2930.py score OUT APPLIED                           the controls: words before and after the second pass,
                                                            formulas symbol for symbol, by what a second reader has
    gaps2930.py publish OUT APPLIED DEST                    DEST/pNNN.json for the edition builder (annotations/gaps2930):
                                                            every worked row as the second pass left it, the
                                                            collator's table and the second reading, without the controls

Rows to be worked on: every U row with the reading the edition has for it, every F row as one `¤` (or as many as
the earlier reading saw).  Controls: on every page that is not a test page, up to --controls transcribed rows with
a formula are given to the readers in the same form as the others and are left out of the context: on pages of the
cross-validation folds 0 to 2 with the reading the chain made of them blind (recogniser trained without that
page, text and image pass), elsewhere with the expert's words and `¤` for each formula.  The readers are not told
which rows these are.  The rows of the six test pages are never used as controls.
"""
from __future__ import annotations

import argparse, collections, json, os, random, re, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(HERE, "scripts", "ms1927"), os.path.join(HERE, "scripts"), os.path.join(HERE, "src"), HERE]

TEST = {25, 45, 64, 85, 91, 113}
PARAGRAPH = """
## This packet: rows an expert left out

These pages come from a manuscript most of whose rows an expert has transcribed.  **Your rows are only those listed
in `rows.tsv`**: rows the expert left out (shorthand with formulas, or formulas alone; a row that holds only a
formula stands in `rows.tsv` as a bare `¤`, and may hold more than one formula).  Every page folder also has
`context.tsv`: the expert's transcription of the other rows of the page, by row number, with the formulas typed.
It is there so that you know what the text around your rows says and how this writer's formulas on this page look
when typed (which letters are in play, how the brackets go).  Do not check or change the rows of `context.tsv`,
and write no line about them.  Use it as a reader would use the rest of the page, and nothing more: what you type
for your rows is what stands in the ink of those rows, also where it differs from what the context would lead you
to expect.  The frames in `overview.jpg` are numbered for all rows of the page, yours and the expert's.
"""


def name_of(page):
    return f"p{page:03d}"


def blind_readings():
    """{(page, row): the chain's reading made without that page} for the cross-validation folds 0, 1, 2."""
    import cv
    from look_again import load_answers
    L = cv.arm_lines("a1_lmb"); out = {}
    for k in (0, 1, 2):
        a1, _ = load_answers([f"{HERE}/data/correct/a1_lmb/text_v1_opus/f{k}"]); a2, _ = load_answers([f"{HERE}/data/correct/a1_lmb/look_v1_opus/f{k}"])
        for key, r in L[k][1].items():
            k2 = (int(key[0]), int(key[1])); v1, v2 = a1.get(k2) or {}, a2.get(k2)
            now = v1.get("strict") or r.get("lm_text") or ""
            fin = v2["final"] if v2 and (v2.get("final") or "").strip() else None
            out[k2] = " ".join((fin if fin is not None else now).split())
    return out


def expert_text(toks, formulas, M):
    """The transcription's tokens of a row as text; formulas(tex) gives what stands for a formula."""
    from formulas import expand
    out, pre = [], ""
    for t in toks:
        if t.get("cancelled"):
            continue
        if t["k"] == "m":
            out.append(pre + formulas(expand(t["t"], M))); pre = ""
        elif t["k"] == "p":
            if t["t"] in "(„\"‚[" and len(t["t"]) == 1:
                pre += t["t"]
            elif out:
                out[-1] += t["t"]
            else:
                out.append(t["t"])
        elif t["k"] == "w":
            out.append(pre + t["t"]); pre = ""
        elif t["k"] == "gap":
            out.append("[…]")
    return " ".join(out)


def cmd_run(a):
    import alignfmt
    from edition.build import image_formulas, line_kinds, page_data
    from edition import machine
    from formulas import fnorm, macros_of, expand
    from lmtext import toks_to_text
    M = macros_of(open(f"{HERE}/PB-MathLog27-30.tex", encoding="utf-8").read())
    man = {m["page"]: m for m in json.load(open(f"{HERE}/annotations/pages_manifest.json"))}
    want = [int(x) for x in a.pages.split(",")] if a.pages else sorted(man)
    blind = blind_readings()
    for sub in ("pages", "lines", "context", "readings_corrected", "readings_corrected_layout_marked", "readings_corrected_layout_survive"):
        os.makedirs(f"{a.out}/{sub}", exist_ok=True)
    names, mapping, controls, summary = [], {}, [], []
    for page in want:
        d = page_data(page, man); kinds = line_kinds(d, image_formulas(page))
        got = machine.load_page(page, a.readings); lines = got[0] if got else {}
        work = {}; no_ink = 0
        for lid, k in sorted(kinds.items()):
            l = lines.get(lid)
            if k == "U":
                if l and (l.get("corrected") or {}).get("emptied"):
                    no_ink += 1; continue                  # the chain's image reader found no text of the row's own: the edition has no proposal there
                work[lid] = " ".join(w["tok"] for w in machine.words_of(l, None, page, untranscribed=True)) if l else ""
            elif k == "F":
                seen = (l.get("corrected") or {}).get("text") or l.get("lm_text") or "" if l else ""
                work[lid] = " ".join(["¤"] * max(1, seen.count("¤")))
        if not work:
            continue
        al = alignfmt.load(page) or {}; blk = alignfmt.block_of(page) if al else None
        trans = {}
        for lid, rec in sorted(al.items()):
            if isinstance(rec["spec"], list):
                toks = [blk["tokens"][i] for i in rec["spec"] if i < len(blk["tokens"])]
                if toks:
                    trans[lid] = (toks, bool(rec.get("approx")))
        cands = []
        if page not in TEST:
            for lid, (toks, approx) in trans.items():
                if approx or any(t.get("ed") or t.get("cancelled") or t["k"] not in ("w", "p", "m") for t in toks):
                    continue
                fs = [fnorm(expand(t["t"], M)) or () for t in toks if t["k"] == "m"]
                if fs and sum(t["k"] == "w" for t in toks) >= 1:
                    cands.append((lid, max(len(f) for f in fs)))
        rnd = random.Random(a.seed * 1000 + page); rnd.shuffle(cands)
        cands.sort(key=lambda c: c[1] < 4)                   # rows with a formula of four or more symbols first
        name = name_of(page); chosen = {}
        for lid, longest in cands[:a.controls]:
            toks = trans[lid][0]
            given = blind.get((page, lid))
            kind = "the chain's blind reading" if given else "the expert's words, formulas as marks"
            given = given or toks_to_text(toks)              # lower case with marks, the form of the machine readings
            chosen[lid] = given
            controls.append(dict(page=page, name=name, row=lid, kind=kind, given=given, longest_formula=longest))
        rows = {**work, **chosen}
        with open(f"{a.out}/context/{name}.tsv", "w", encoding="utf-8") as f:
            f.write("row\tthe expert's transcription (not your task)\n")
            for lid, (toks, _) in sorted(trans.items()):
                if lid not in chosen:
                    f.write(f"r{lid:02d}\t{expert_text(toks, lambda tex: '$' + tex + '$', M)}\n")
        src = f"{HERE}/data/pages/{name}.png"; dst = f"{a.out}/pages/{name}.png"
        if not os.path.lexists(dst):
            os.symlink(src, dst)
        json.dump(dict(lines=[dict(line=l["line"], bbox=[int(v) for v in l["bbox"]]) for l in d["lines"]]), open(f"{a.out}/lines/{name}.json", "w"))
        out_lines = []
        for lid, text in sorted(rows.items()):
            n = len(text.split())
            out_lines.append(dict(line=lid, lm_text=text, layout_sources=[[name, lid, k] for k in range(1, n + 1)]))
        for sub in ("readings_corrected", "readings_corrected_layout_marked", "readings_corrected_layout_survive"):
            json.dump(dict(lines=out_lines), open(f"{a.out}/{sub}/{name}.json", "w", encoding="utf-8"), ensure_ascii=False)
        names.append(dict(name=name)); mapping[name] = page
        summary.append(dict(page=page, name=name, starting_text=a.readings, rows_without_ink_of_their_own=no_ink,
                            U=sum(kinds[l] == "U" for l in work), F=sum(kinds[l] == "F" for l in work), controls=len(chosen),
                            marks=sum(t.count("¤") for t in work.values()), context_rows=len(trans) - len(chosen)))
    json.dump(names, open(f"{a.out}/pages.json", "w")); json.dump(dict(pages=mapping), open(f"{a.out}/map.json", "w"))
    json.dump(controls, open(f"{a.out}/controls.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(summary, open(f"{a.out}/summary.json", "w"), indent=1)
    c = collections.Counter(x["kind"] for x in controls)
    print(f"{len(summary)} pages | rows to work on: U {sum(s['U'] for s in summary)}, F {sum(s['F'] for s in summary)}, formula marks {sum(s['marks'] for s in summary)} | "
          f"controls {len(controls)} ({', '.join(f'{k}: {v}' for k, v in sorted(c.items()))}) | context rows {sum(s['context_rows'] for s in summary)}")


def cmd_groups(a):
    S = json.load(open(f"{a.out}/summary.json")); groups, cur, n = [], [], 0
    done = {int(x) for x in (a.skip or "").split(",") if x}
    for s in S:
        if s["page"] in done:
            continue
        r = s["U"] + s["F"] + s["controls"]
        if cur and (n + r > a.rows or len(cur) >= a.max_pages):
            groups.append((cur, n)); cur, n = [], 0
        cur.append(s["page"]); n += r
    if cur:
        groups.append((cur, n))
    if a.packets:                                   # exactly so many packets of neighbouring pages, the largest as small as can be
        P = [(s["page"], s["U"] + s["F"] + s["controls"]) for s in S if s["page"] not in done]; N = len(P); K = min(a.packets, N)
        pre = [0]
        for _, r in P:
            pre.append(pre[-1] + r)
        INF = float("inf"); best = [[INF] * (N + 1) for _ in range(K + 1)]; cut = [[0] * (N + 1) for _ in range(K + 1)]; best[0][0] = 0
        for k in range(1, K + 1):
            for j in range(k, N + 1):
                for i in range(k - 1, j):
                    v = max(best[k - 1][i], pre[j] - pre[i])
                    if v < best[k][j]:
                        best[k][j], cut[k][j] = v, i
        groups, j = [], N
        for k in range(K, 0, -1):
            i = cut[k][j]; groups.append(([q for q, _ in P[i:j]], pre[j] - pre[i])); j = i
        groups.reverse()
    for i, (g, n) in enumerate(groups, 1):
        print(f"g{i:02d}\t{','.join(map(str, g))}\t{n} rows")
    print(len(groups), "packets,", sum(n for _, n in groups), "rows")


def cmd_context(a):
    import shutil
    for pk in a.packets:
        n = 0
        for d in sorted(os.listdir(pk)):
            m = re.fullmatch(r"page(\d+)", d)
            if m:
                shutil.copyfile(f"{a.out}/context/{name_of(int(m.group(1)))}.tsv", f"{pk}/{d}/context.tsv"); n += 1
        brief = open(f"{pk}/BRIEF.md", encoding="utf-8").read()
        if "## This packet: rows an expert left out" not in brief:
            open(f"{pk}/BRIEF.md", "w", encoding="utf-8").write(brief.rstrip("\n") + "\n" + PARAGRAPH)
        print(pk, n, "pages with context")


def cmd_score(a):
    import editdistance, alignfmt
    import collate as C
    from formulas import fnorm, macros_of, expand, dist
    from lmtext import toks_to_text
    S = C.S
    M = macros_of(open(f"{HERE}/PB-MathLog27-30.tex", encoding="utf-8").read())
    controls = json.load(open(f"{a.out}/controls.json", encoding="utf-8"))
    W = collections.defaultdict(collections.Counter); F = collections.Counter(); E = collections.Counter(); seen = 0
    cls = lambda n: "1-3" if n <= 3 else "4-10" if n <= 10 else "11+"
    for c in controls:
        p = f"{a.applied}/{c['name']}.json"
        if not os.path.exists(p):
            continue
        A = json.load(open(p, encoding="utf-8"))
        if not A.get("collated"):
            continue
        seen += 1
        toks = [t for t in A["tokens"] if t["row"] == c["row"] and (t.get("pg") or c["name"]) == c["name"] and not t["struck"]]
        al = alignfmt.load(c["page"]); blk = alignfmt.block_of(c["page"])
        spec = [i for i in al[c["row"]]["spec"] if i < len(blk["tokens"])]
        key = [t for t in (blk["tokens"][i] for i in spec) if not t.get("cancelled")]
        # Words of the transcription that the alignment put on no row at all (written under the last row of a page, between
        # the lines) belong to one of their neighbours.  The row's key is tried without them and with those that follow
        # or precede it directly; the reading is counted against the key it is nearest to, before and after alike.
        placed = {i for r in al.values() if isinstance(r["spec"], list) for i in r["spec"]}
        def loose(i, step):
            out = []
            while 0 <= i < len(blk["tokens"]) and i not in placed and blk["tokens"][i]["k"] in ("w", "p"):
                out.append(blk["tokens"][i]); i += step
            return out[::step]
        tail = loose(max(spec) + 1, 1) if spec else []; head = loose(min(spec) - 1, -1) if spec else []
        keys = [key] + ([key + tail] if tail else []) + ([head + key] if head else [])
        before = S.words(c["given"]); after = C.wordlist(toks)
        ref = S.words(toks_to_text(key)); g = c["kind"]
        W[g]["rows"] += 1; W[g]["words"] += len(ref)
        W[g]["before"] += min(editdistance.eval(S.words(toks_to_text(k)), before) for k in keys)
        W[g]["after"] += min(editdistance.eval(S.words(toks_to_text(k)), after) for k in keys)
        W[g]["rows with loose words beside them"] += bool(tail or head)
        R = []
        for t in key:
            if t["k"] == "m":
                f = fnorm(expand(t["t"], M))
                if f:
                    R.append(("m", tuple(f), t["t"]))
            elif t["k"] == "w":
                R += [("w", w, w) for w in S.words(t["t"])]
        H = []
        for t in toks:
            several = len(re.findall(r"\$[^$]+\$", t["text"])) > 1          # the second reading is the token's, not each formula's
            for part in re.findall(r"\$[^$]*\$|[^$]+", t["text"]):
                if part.startswith("$") and len(part) > 1:
                    f = fnorm(part)
                    if f:
                        H.append(("m", tuple(f), part, True, t.get("second"), t.get("third"), several))
                else:
                    for piece in re.split(r"(¤)", part):
                        if piece == "¤":
                            H.append(("m", ("¤",), "¤", True, None, None))
                        else:
                            H += [("w", w, w, True, None, None) for w in S.words(piece)]
        nkey = sum(r[0] == "m" for r in R); F["formulas of the transcription on the control rows"] += nkey
        pairs = C.align_mixed(R, [h[:4] for h in H])
        # The other side of the same count (the adviser's note 54-gaps): every formula the readers produced on a control
        # row, by its own length, against the formula of the transcription at its place, if there is one.  The table below
        # counts at the places of the transcription and cannot see a formula that both readers typed and the key lacks.
        for i, j in pairs:
            if j is None or H[j][0] != "m" or H[j][1] == ("¤",):
                continue
            h = H[j]; sec = h[4]
            st = ("in a token with several formulas" if h[6] else "no second reading" if sec is None else "two readings the same" if sec["same"] else
                  "second reader has another" if sec["text"] else "second reader has none")
            how = ("no formula of the transcription at its place" if i is None or R[i][0] != "m" else
                   "exact" if R[i][1] == h[1] else "differs")
            E[(cls(len(h[1])), st, how)] += 1
        for i, j in pairs:
            if i is None or R[i][0] != "m":
                continue
            k = cls(len(R[i][1]))
            if j is None or H[j][0] != "m":
                F[(k, "no formula typed", "off")] += 1; continue
            h = H[j]
            if h[1] == ("¤",):
                F[(k, "mark left unread", "off")] += 1; continue
            sec = h[4]
            st = "no second reading" if sec is None else "two readings the same" if sec["same"] else "second reader has another" if sec["text"] else "second reader has none"
            F[(k, st, "exact" if dist(list(R[i][1]), list(h[1])) == 0 else "off")] += 1
    print(f"control rows on collated pages: {seen} of {len(controls)}")
    for g, c in sorted(W.items()):
        print(f"  words, {g}: rows {c['rows']}, words {c['words']}, errors before the second pass {c['before']} ({100 * c['before'] / max(1, c['words']):.1f} %), after {c['after']} ({100 * c['after'] / max(1, c['words']):.1f} %)"
              f"; rows beside words of the transcription that lie on no row: {c['rows with loose words beside them']}")
    print("  formulas of the transcription on these rows:", F["formulas of the transcription on the control rows"])
    for k in ("1-3", "4-10", "11+"):
        for st in ("two readings the same", "second reader has another", "second reader has none", "no second reading", "mark left unread", "no formula typed"):
            e, o = F[(k, st, "exact")], F[(k, st, "off")]
            if e + o:
                print(f"   {k:5s} symbols | {st:26s} | {e + o:4d} | symbol for symbol as the transcription {e:4d} | not {o:4d}")
    print("  formulas the readers produced on these rows, by their own length:", sum(E.values()))
    HOW = ("exact", "differs", "no formula of the transcription at its place")
    for k in ("1-3", "4-10", "11+"):
        for st in ("two readings the same", "second reader has another", "second reader has none", "no second reading", "in a token with several formulas"):
            n = [E[(k, st, h)] for h in HOW]
            if sum(n):
                print(f"   {k:5s} symbols | {st:32s} | {sum(n):4d} | as the transcription {n[0]:4d} | differs {n[1]:4d} | the transcription has no formula there {n[2]:4d}")
    n = [sum(E[(k, "two readings the same", h)] for k in ("4-10", "11+")) for h in HOW]
    print(f"  agreed formulas of four or more symbols that the readers produced: {sum(n)}; as the transcription {n[0]}"
          + (f" ({100 * n[0] / sum(n):.1f} %, counting every other one as wrong until it is looked at)" if sum(n) else " (none: no evidence)"))


def formula_doubt(t):
    """A formula from the second pass is printed `[$…$?]`: the collator's certainty is under 80, or a second reader
    typed a formula of four or more symbols otherwise (or none) and no third look settled it.  The chain's rule."""
    import collate as C
    x = t["text"]
    if not x.startswith("$") or t.get("cert") is None:
        return False
    act = (t.get("scholar") or {}).get("act") or ""    # a reader who followed the page's argument and went back to the ink (scripts/scholar.py)
    if act == "print the scholar's formula, no mark":  # its formula is the one two blind readers typed: three looks against one
        return False
    if act in ("print the scholar's formula with the doubt mark", "set the doubt mark, the scholar's formula to block G"):
        return True
    if act.endswith("printed without a doubt mark"):   # the bar over a conclusion is the ruled line of the inference and every reader has the same signs under it
        return False
    th = t.get("third_reading") or {}
    if th.get("same_as") == "collator" and not th.get("kept"):            # a third, blind reader typed the collator's formula symbol for symbol
        return False                                                      # ("kept": a look at the photograph found a reason to keep the mark)
    if t.get("uncompared"):                            # typed again from the collator's line (`repair_formula_lines`): no second reading belongs to it
        return t["cert"] < 80 or len(C.fnorm(x) or ()) >= C.SECOND_FROM
    sec = t.get("second")
    return t["cert"] < 80 or (sec is not None and not sec["same"] and len(C.fnorm(x) or ()) >= C.SECOND_FROM and not C.settled(t))


def split_formula_line(text):
    """A collator's formula line that holds more than one formula: a label before it, a struck part `~~…~~`, several
    formulas.  -> [(piece, struck)], formulas as `$…$`, anything else word by word."""
    out, struck = [], False
    for part in re.split(r"(~~)", text):
        if part == "~~":
            struck = not struck; continue
        out += [(m.group(0), struck) for m in re.finditer(r"\$[^$]*\$|[^\s$]+", part)]
    return out


def repair_formula_lines(toks, edits):
    """`collate.py apply` puts a formula line between `$` as a whole; a line that carries a label or `~~` of its own
    then comes out with broken marks (`$1) $ a_{k+n} …$$`).  Such a run of tokens is typed again from the collator's
    line.  A formula that had come through whole keeps its second reading; the others have none attached any more and
    count as not compared.  -> tokens, runs repaired"""
    squeeze = lambda x: re.sub(r"[\s$~]", "", x)
    out, i, n = [], 0, 0
    while i < len(toks):
        t = toks[i]; j = i + 1
        if t.get("cert") is not None:
            while j < len(toks) and toks[j].get("k") is None and toks[j].get("cert") == t["cert"] and toks[j]["row"] == t["row"]:
                j += 1
        run = toks[i:j]
        if any("$" in x["text"] and not re.fullmatch(r"\$[^$~]+\$", x["text"]) for x in run):      # a `$` that does not close a whole formula
            key = squeeze("".join(x["text"] for x in run))
            ed = [e for e in edits if e["row"] == t["row"] and e["cert"] == t["cert"] and e.get("text") and squeeze(e["text"]) == key]
            if ed:
                base = {k: v for k, v in t.items() if k not in ("text", "struck", "second", "third", "k", "fragment_of")}
                # The two runs have the same squeezed text. A repeated expression
                # can have a different comparison at each occurrence. Match its
                # offset in that text as well as its original spelling.
                whole, offset = {}, 0
                for x in run:
                    if re.fullmatch(r"\$[^$~]+\$", x["text"]) and squeeze(x["text"]):
                        whole[offset, x["text"]] = x
                    offset += len(squeeze(x["text"]))
                offset = 0
                for m, (piece, struck) in enumerate(split_formula_line(ed[0]["text"])):
                    original = whole.get((offset, piece))
                    offset += len(squeeze(piece))
                    if original is not None and not struck:
                        out.append(dict(original, k=t.get("k") if m == 0 else None)); continue
                    out.append(dict(base, text=piece, struck=struck or t["struck"], k=t.get("k") if m == 0 else None, **({"uncompared": True} if piece.startswith("$") else {})))
                n += 1; i = j; continue
        out += run; i = j
    return out, n


def row_text(tokens, words):
    """One row after the second pass, in the markup of the edition's machine proposals: a word of the earlier
    reading keeps its class (`[Wort?]` doubtful, `⟨Wort?⟩` very doubtful), a word from the collator is plain from
    certainty 80 and `[Wort?]` below, a formula is `$…$`, or `[$…$?]` when the collator was unsure of it or a
    second reader typed a formula of four or more symbols otherwise; struck text stands as ~~…~~."""
    import itertools
    import collate as C
    from edition import machine
    from ms1927.running_text import join_punctuation
    parts = []
    for t in tokens:
        x = t["text"]; fragment = t.get("fragment_of")
        if fragment and not any(ch.isalnum() for ch in x):
            piece = x                                       # the full stop after a formula, split from it
        elif t.get("cert") is not None:
            sure = t["cert"] >= 80
            if x.startswith("$"):
                piece = f"[{x} ?]" if formula_doubt(t) else x
            elif not x.strip("?.,;:!()"):
                piece = "⟨…⟩" if "?" in x else x            # a sign seen and not read; a bare full stop is a full stop
            else:
                piece = machine.cased(x) if sure else f"[{machine.cased(x)}?]"
        else:
            k = (fragment or t).get("k")
            w = words[k - 1] if k and 0 < k <= len(words) and (fragment or words[k - 1]["tok"] == x) else None
            if w is not None and fragment:
                w = dict(w, tok=x)                          # a piece of a word of the earlier reading keeps that word's class
            piece = machine.markup([w]) if w is not None else ("¤" if x == "¤" else machine.cased(x))
        parts.append((piece, bool(t["struck"])))
    runs = []
    for gone, group in itertools.groupby(parts, key=lambda q: q[1]):
        run = join_punctuation(" ".join(q[0] for q in group))
        runs.append(f"~~{run}~~" if gone else run)
    return join_punctuation(" ".join(runs))


NORM = lambda x: x.lower().strip(".,;:!?()[]„“\"'»«-")
EDITION = "readings_a1c"          # the reading the edition's pages are built from (the chain of 25 Dec)


def chain_words(page, lid, cache={}):
    """The edition's own reading of a row without transcription: ("ok", words with their classes), ("no ink", None)
    where the chain's image reader found no text of the row's own, ("none", None) where it has no proposal."""
    from edition import machine
    if page not in cache:
        got = machine.load_page(page, EDITION); cache[page] = got[0] if got else {}
    l = cache[page].get(lid)
    if l is None:
        return "none", None
    if (l.get("corrected") or {}).get("emptied"):
        return "no ink", None
    if machine.proposal(l, machine.calibration(), page) is None:
        return "none", None
    return "ok", machine.words_of(l, machine.calibration(), page, untranscribed=True)


def align_rows(E, Q):
    """Monotone alignment of two rows given as lists of ("m",) (a formula place) or ("w", word): pairs (i | None, j | None).
    A formula place pairs only with a formula place, a word only with a word (equal 0, different 1); a word left over
    costs 1, a formula place 1.5."""
    n, m = len(E), len(Q); gap = lambda x: 1.5 if x[0] == "m" else 1.0
    D = [[0.0] * (m + 1) for _ in range(n + 1)]; B = [[None] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        D[i][0] = D[i - 1][0] + gap(E[i - 1]); B[i][0] = "d"
    for j in range(1, m + 1):
        D[0][j] = D[0][j - 1] + gap(Q[j - 1]); B[0][j] = "i"
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            e, q = E[i - 1], Q[j - 1]
            sub = (0.0 if e[0] == "m" or e[1] == q[1] else 1.0) if e[0] == q[0] else 9.0
            D[i][j], B[i][j] = min((D[i - 1][j - 1] + sub, "s"), (D[i - 1][j] + gap(e), "d"), (D[i][j - 1] + gap(q), "i"), key=lambda x: (x[0], "sdi".index(x[1])))
    out, i, j = [], n, m
    while i or j:
        b = B[i][j]
        if b == "s":
            out.append((i - 1, j - 1)); i -= 1; j -= 1
        elif b == "d":
            out.append((i - 1, None)); i -= 1
        else:
            out.append((None, j - 1)); j -= 1
    return out[::-1]


def merge_row(words, toks, leads=None):
    """A row with shorthand whose packet started from another reading than the edition's: the edition's words stay,
    the formulas of the second pass go to the edition's formula marks by an alignment of the two rows.  A formula the
    edition has no mark for is put between the words where the alignment has it.  Where the collator, who never saw
    the edition's word, wrote another word, the edition's word is printed as doubtful and the place is listed.
    `leads`, if a list is given, gets for every mark the opening quotation mark or bracket put before its formula."""
    from edition import machine
    from ms1927.running_text import join_punctuation
    live = [t for t in toks if not t["struck"] and (t["text"].startswith("$") or t["text"] == "¤" or NORM(t["text"]))]
    # a word that the second pass typed inside a formula of this row (\text{falsch}): a mark with that word glued to it is that formula
    inside = {NORM(x) for t in live if t["text"].startswith("$") for x in re.findall(r"\\text\{([^}]*)\}", t["text"])} - {""}
    mark = lambda tok: "¤" in tok and (not NORM(tok.replace("¤", "")) or NORM(tok.replace("¤", "")) in inside)   # a formula mark, also one inside quotation marks or before a full stop
    OPEN = {"„": "“”\"", "»": "«", "‚": "‘", "(": ")", "[": "]"}
    def lead_of(t):
        """The opening quotation mark or bracket that the collator wrote directly before a formula of this row."""
        i = next((n for n, x in enumerate(toks) if x is t), 0)
        while i > 0:
            i -= 1
            if not toks[i]["struck"]:
                x = toks[i]["text"]
                return x if toks[i].get("row") == t.get("row") and x and all(c in OPEN for c in x) else ""
        return ""
    def at_mark(tok, f, shown, lead="", after=""):
        """The edition's token with the formula in place of its mark: a word that stands inside the formula is not
        repeated behind it (p. 12 l13), nor a colon, full stop or comma with which the formula ends (p. 13 l24).  An
        opening quotation mark or bracket that the collator wrote before the formula is put there if the edition's
        token, or the marks that follow it (`after`), close it and do not open it (p. 47 l08)."""
        head, tail = tok.split("¤", 1)
        if NORM(tok.replace("¤", "")) in inside:
            head, tail = re.sub(r"\w+", "", head), re.sub(r"\w+", "", tail)
        if tail[:1] and tail[0] in ":.,;" and f.rstrip("$ ").endswith(tail[0]):
            tail = tail[1:]
        put = ""
        for c in lead:
            if c not in head and any(x in tail + after for x in OPEN[c]):
                put += c; st["opening marks of the collator put before a formula"] += 1
        if leads is not None:
            leads.append(put)
        return head + put + shown + tail
    ei = [k for k, w in enumerate(words) if mark(w["tok"]) or NORM(w["tok"])]
    E = [("m",) if mark(words[k]["tok"]) else ("w", NORM(words[k]["tok"])) for k in ei]
    Q = [("m",) if t["text"].startswith("$") or t["text"] == "¤" else ("w", NORM(t["text"])) for t in live]
    pieces, diffs, at_marks = {}, [], []; before = collections.defaultdict(list); st = collections.Counter(); last = -1
    for i, j in align_rows(E, Q):
        t = live[j] if j is not None else None
        if i is None:
            if t["text"].startswith("$"):
                before[last + 1].append(f"[{t['text']} ?]" if formula_doubt(t) else t["text"]); st["formulas put between words"] += 1
                st["formulas"] += 1; st["doubtful formulas"] += formula_doubt(t)
            elif t.get("cert") is not None:
                diffs.append(("", t["text"], t["cert"]))                         # a word only the second pass has
            continue
        k = ei[i]; w = words[k]; last = k
        if mark(w["tok"]):
            if t is not None and t["text"].startswith("$"):
                pieces[k] = at_mark(w["tok"], t["text"], f"[{t['text']} ?]" if formula_doubt(t) else t["text"], lead_of(t),
                                     words[k + 1]["tok"] if k + 1 < len(words) and not NORM(words[k + 1]["tok"]) and "¤" not in words[k + 1]["tok"] else ""); at_marks.append(None if formula_doubt(t) else t["text"])
                st["formulas at a mark of the edition"] += 1; st["formulas"] += 1; st["doubtful formulas"] += formula_doubt(t)
            else:
                pieces[k] = "¤" if w["tok"] == "¤" else None; at_marks.append(None); st["marks left"] += 1
                if leads is not None:
                    leads.append("")
            continue
        if t is not None and t.get("cert") is not None and not t["text"].startswith("$"):
            if NORM(t["text"]) == NORM(w["tok"]):
                st["words the collator wrote that are the edition's"] += 1
            else:
                diffs.append((machine.cased(w["tok"]), t["text"], t["cert"])); st["words the collator wrote otherwise"] += 1
                if w["cls"] in ("H", "M"):
                    pieces[k] = f"[{machine.cased(w['tok'])}?]"; st["words of the edition now printed as doubtful"] += 1
    out = []
    for k, w in enumerate(words):
        out += before.get(k, [])
        out.append(pieces.get(k) or machine.markup([w]))
    out += before.get(len(words), [])
    return join_punctuation(" ".join(out)), st, diffs, at_marks


def cmd_publish(a):
    """APPLIED (collate.py apply, then formula_check.py and letters.py) -> DEST/pNNN.json for the edition builder: the
    rows without transcription after the second pass.  Control rows are left out everywhere.  Rows with shorthand keep
    the edition's words where the packet started from another reading (`merge_row`); where it started from the
    edition's reading the collator's changes apply to it as in the chain (`row_text`)."""
    import collate as C
    from edition.build import image_formulas, line_kinds, page_data
    from edition import machine
    man = {m["page"]: m for m in json.load(open(f"{HERE}/annotations/pages_manifest.json"))}
    controls = collections.defaultdict(set)
    for c in json.load(open(f"{a.out}/controls.json", encoding="utf-8")):
        controls[c["name"]].add(c["row"])
    os.makedirs(a.dest, exist_ok=True); T = collections.Counter()
    cell = lambda x: str(x).replace("|", "\\|").replace("\n", " ")
    third = json.load(open(a.third, encoding="utf-8")) if a.third else dict(pages={}, by=None)
    for k in json.load(open(a.third_keep, encoding="utf-8")) if getattr(a, "third_keep", None) else []:      # formulas whose mark is kept after a look at the photograph
        for e in (third["pages"].get(k["name"]) or {}).get(k["row"], []):
            if e["text"] == k["text"]:
                e["kept"] = k["reason"]
    tsv = lambda path: dict(l.rstrip("\n").split("\t")[:2] for l in open(path, encoding="utf-8") if "\t" in l) if path else {}
    en = tsv(a.english)
    en_by = {l.split("\t")[0]: l.rstrip("\n").split("\t")[2] for l in open(a.english, encoding="utf-8") if l.count("\t") >= 2 and l.rstrip("\n").split("\t")[2]} if a.english else {}    # a third column: the translator of that row, where it is not --english-by
    scholar = collections.defaultdict(list)             # (page, row) -> the scholar's answers on the formulas of that row
    for p_ in json.load(open(a.scholar, encoding="utf-8")) if getattr(a, "scholar", None) else []:
        scholar[(p_["page"], p_["row"])].append(p_)
    for s in json.load(open(f"{a.out}/summary.json")):
        page, name = s["page"], s["name"]; p = f"{a.applied}/{name}.json"; start = s.get("starting_text", "readings")
        if not os.path.exists(p):
            continue
        A = json.load(open(p, encoding="utf-8"))
        if not A.get("collated"):
            continue
        d = page_data(page, man); kinds = line_kinds(d, image_formulas(page))
        # The words of a row and their confidence classes come from one reading (`chain_words`): the edition's.  For a
        # packet that started from it (starting_text) that is also the reading the collator's word numbers refer to;
        # for the first run folder, which started from the older reading, the rows are merged (`merge_row`).
        ctl = controls.get(name, set()); rows = {}; differences = []; tlines = collections.defaultdict(list); slines = collections.defaultdict(list)
        own = [t for t in A["tokens"] if (t.get("pg") or name) == name and t["row"] not in ctl]
        for lid in sorted({t["row"] for t in own}):
            if kinds.get(lid) not in ("U", "F"):
                continue
            toks, fixed = repair_formula_lines([t for t in own if t["row"] == lid], A.get("edits") or []); live = [t for t in toks if not t["struck"]]
            T["formula lines of the collator typed again because they held a label or struck part"] += fixed
            votes = (third["pages"].get(name) or {}).get(f"{lid:02d}", [])
            if votes:
                apply_third(toks, votes, name, lid)
                tlines[lid].extend(votes)
            if scholar.get((page, lid)):
                slines[lid].extend(apply_scholar(toks, scholar[(page, lid)], name, lid))
            fs = [t for t in live if t["text"].startswith("$")]
            state, words = chain_words(page, lid) if kinds[lid] == "U" else ("formula row", None)
            r = dict(kind=kinds[lid])
            if state == "no ink":                       # the edition says so and gives no proposal; nothing is put there
                T["rows the chain found without ink of their own: left as they are"] += 1
                T["   of these, rows where the second pass typed a formula"] += bool(fs)
                continue
            if state == "ok" and start != EDITION:
                leads = []
                text, st, diffs, at = merge_row(words, toks, leads)
                r.update(how="the edition's words, formulas from the second pass", text=text, formulas=st["formulas"], doubtful_formulas=st["doubtful formulas"],
                         marks_left=st["marks left"], at_marks=at if not st["formulas put between words"] else None, words_changed=False)
                if any(leads) and not st["formulas put between words"]:
                    r["lead_marks"] = leads              # the English gets the same opening marks (machine.second_pass_english)
                differences += [f"| l{lid:02d} | {cell(x) or '(no word)'} | {cell(y)} | {c} |" for x, y, c in diffs]
                for k, v in st.items():
                    T[k] += v
                T["rows merged"] += 1; T["   with every formula at a mark of the edition"] += not st["formulas put between words"] and not st["marks left"]
                if not st["formulas"] and not st["marks left"] and not st["words of the edition now printed as doubtful"]:
                    T["   without a formula and without a doubt: the edition's row stays as it is"] += 1; continue
            elif state == "ok":
                assert sum(len(w["tok"].split()) for w in words) == len(words), (page, lid)
                changed = any(t.get("cert") is not None and not t["text"].startswith("$") for t in toks) or any(t["struck"] and t.get("cert") is None for t in toks) \
                          or [NORM(t["text"]) for t in live if t.get("cert") is None and t["text"] != "¤"] != [NORM(w["tok"]) for w in words if w["tok"] != "¤"]
                marks = [t for t in live if t["text"].startswith("$") or t["text"] == "¤"]
                fits = not changed and len(marks) == sum(w["tok"] == "¤" for w in words)
                r.update(how="the edition's reading with the collator's changes", text=row_text(toks, words), formulas=len(fs), doubtful_formulas=sum(map(formula_doubt, fs)),
                         marks_left=sum(t["text"] == "¤" for t in live), words_changed=bool(changed),
                         at_marks=[None if t["text"] == "¤" or formula_doubt(t) else t["text"] for t in marks] if fits else None)
                T["rows with the collator's changes on the edition's reading"] += 1; T["   of these with a word changed, struck or added"] += bool(changed)
                T["   words kept from the edition's reading"] += sum(t.get("cert") is None and t["text"] != "¤" and not t.get("fragment_of") for t in toks)
                T["   of these not the edition's word of that number, so printed without its class"] += sum(
                    t.get("cert") is None and t["text"] != "¤" and not t.get("fragment_of") and not (t.get("k") and 0 < t["k"] <= len(words) and words[t["k"] - 1]["tok"] == t["text"]) for t in toks)
                if not changed and not fs and not r["marks_left"]:
                    T["   without a formula and unchanged: the edition's row stays as it is"] += 1; continue
            else:                                       # formula rows, and rows where the chain has marks only or nothing
                keep = [t for t in toks if t.get("cert") is not None or t["text"] == "¤" or t["text"].startswith("$")]
                only = all(t["text"].startswith("$") or t["text"] == "¤" or not NORM(t["text"]) for t in keep)
                if not any(t["text"].startswith("$") or t.get("cert") is not None for t in keep):
                    T["rows with a formula mark and nothing read: left as they are"] += 1; continue
                r.update(how="formulas read from the photograph" if only else "formulas and words read from the photograph", text=row_text(keep, []), formulas=len(fs),
                         doubtful_formulas=sum(map(formula_doubt, fs)), marks_left=sum(t["text"] == "¤" for t in live), formulas_only=only)
                T["formula rows" if only else "rows without a proposal of the edition where the second pass read words"] += 1
            if not r["text"].strip():
                T["rows left empty by the second pass (struck or moved): not shown"] += 1; continue
            rid = f"{name}_l{lid:02d}"
            if rid in en:                               # English from the translator of this pass, for a row whose words changed
                g = FOR_MT(r["text"]); e = en[rid]
                for sc in slines.get(lid, []):          # a formula the scholar's pass put in print stands in the English as well
                    if sc["act"].startswith("print the scholar's formula"):
                        e = e.replace(sc["was"], sc["formula"])
                        if f"[{sc['formula']}?]" in g and f"[{sc['formula']}?]" not in e:
                            e = e.replace(sc["formula"], f"[{sc['formula']}?]", 1)
                for f in re.findall(r"\$[^$]*\$", g):
                    if f"[{f}?]" not in g:
                        e = e.replace(f"[{f}?]", f)     # a formula that is no longer doubtful
                if MT_FEATS(g) == MT_FEATS(e):
                    r["english"] = e; T["rows with English from the translator of this pass"] += 1
                    if rid in en_by:
                        r["english_by"] = en_by[rid]; T["   of these by a translator named in the file's third column"] += 1
                else:
                    T["   English of a row dropped by the structural check"] += 1
            rows[f"{lid:02d}"] = r
            T["rows"] += 1; T["formulas typed"] += r["formulas"]; T["   printed as doubtful"] += r["doubtful_formulas"]; T["marks left unread"] += r["marks_left"]
        table, cnt = [], collections.Counter(); skipped = set(A.get("not_applicable") or [])
        for ed in A.get("edits") or []:
            if ed["row"] in ctl:
                continue
            stt = "left as it was" if ed["op"] == "keep" else "could not be placed" if ed["src"] in skipped else "doubt only, not applied" if ed["cert"] < A.get("min_certainty", 60) else "applied"
            cnt[stt] += 1
            if ed["op"] != "keep" and start == EDITION:
                table.append(f"| l{ed['row']:02d} | {C.WHAT.get(ed['op'], ed['op'])} | {cell(ed['where'])} | {cell(ed['text']) if ed['text'] else ''} | {ed['cert']} | {cell(ed['seen'])} | {stt} |")
        was = lambda t: dict(t, text=t["scholar"]["was"]) if (t.get("scholar") or {}).get("was", t["text"]) != t["text"] else t
        B = dict(A, tokens=[was(t) for t in own])       # the table of the second reading shows the first reader's formula, not the one a later stage printed
        if B.get("second_formula_reading"):
            sr = dict(B["second_formula_reading"]); extra = sr.get("formulas_only_the_second_reader_has") or []
            sr["formulas_only_the_second_reader_has"] = [x for x in extra if x.get("row") not in ctl]; B["second_formula_reading"] = sr
        second = C.second_reading_section(B); tl = []
        shown = [(lid, e) for lid in sorted(tlines) if f"{lid:02d}" in rows for e in tlines[lid]]
        if shown:
            n = collections.Counter(e["same_as"] for _, e in shown)
            for e in (e for _, e in shown):
                T[f"third reading of a doubtful formula: {e['same_as']}"] += 1; T["   mark kept after a look at the photograph"] += bool(e.get("kept"))
            second = [x.replace("are printed as doubtful in the running text", "were doubtful after this second reading (for what is printed now see the third reading below)") for x in second]
            tl = [f"**A third reading of the doubtful formulas** ({third.get('by') or '?'}; `scripts/gaps2930.py third-score`).  A third reader, who saw neither of the two "
                  f"readings, typed the formulas of the rows that held a doubtful formula.  Where the third reading is the first reading symbol for symbol "
                  f"({n['collator']} of {len(shown)} on this page) the formula is now printed without a mark: two readers of two models typed it alike"
                  f"{' (one such formula on this page keeps its mark: see the table)' if any(e.get('kept') for _, e in shown) else ''}.  Where it is the "
                  f"second reading ({n['second']}), another formula ({n['neither']}) or none ({n['none']}), the mark stays.", "",
                  "| row | first reading (printed) | second reading | third reading | now |", "|---|---|---|---|---|"]
            tl += [f"| l{lid:02d} | {cell(e['text'])} | {cell(e['second']) if e['second'] else 'none or not compared'} | {cell(e['third']) if e['third'] else 'no formula typed at this place'} | "
                   f"{'marked as doubtful (' + e['kept'] + ')' if e.get('kept') else 'printed plain' if e['same_as'] == 'collator' else 'marked as doubtful'} |" for lid, e in shown] + [""]
        sl = []; sshown = [(lid, e) for lid in sorted(slines) if f"{lid:02d}" in rows for e in slines[lid]]
        for _, e in sshown:
            T[f"scholar: {e['verdict']}"] += 1; T[f"   what is done: {e['act']}"] += 1
        told = [(lid, e) for lid, e in sshown if e["act"] != "nothing"]
        if sshown:
            sl = [f"**A reader who followed the argument** ({getattr(a, 'scholar_by', '?')}; `scripts/scholar.py`, `config/scholar.md`).  A further reader was given the whole "
                  f"page as text, wrote down what the page argues and what each formula has to say for it, and then looked at the {len(sshown)} formulas of the rows concerned in "
                  "the photograph, without being shown the second or the third reading or told which formulas had been doubtful.  A formula changes in print only where this "
                  "reader's formula is, symbol for symbol, one that a blind reader had typed; where this reader is against two readers who agree, the printed formula stays and "
                  f"carries a doubt mark.  On this page it kept {sum(e['verdict'] == 'keeps the printed formula' for _, e in sshown)} formulas as printed"
                  + (".  Where this table and the one above differ, this one says what is printed now." if told else " and changed none."), ""]
            if told:
                sl += ["| row | formula before | this reader's formula | certainty | what it saw; what the argument needs | now |", "|---|---|---|---|---|---|"]
                now = {"print the scholar's formula, no mark": "this reader's formula, printed plain (two blind readers typed the same)",
                       "print the scholar's formula with the doubt mark": "this reader's formula, marked as doubtful (one blind reader typed the same)",
                       "set the doubt mark, the scholar's formula to block G": "the formula as before, now marked as doubtful",
                       "block G only": "the formula as before (no other reader typed this one)", "note in block G": "the formula as before (left open by this reader)"}
                line = "the bar over it is the ruled line between premises and conclusion, typed in this way by the expert transcription as well (p. 50, l. 20); it is not a negation"
                def now_(e):
                    if e["act"].endswith("printed without a doubt mark"):
                        return f"the formula as before, printed plain: {line}, and every reader has the same signs under it"
                    if e["act"].startswith("the bar is the ruled line"):
                        return f"the formula as before: {line}"
                    return now[e["act"]]
                sl += [f"| l{lid:02d} | {cell(e['was'])} | {cell(e['formula'])} | {e['cert']} | {cell(e['note'])} | {now_(e)} |" for lid, e in told] + [""]
        for by in sorted({r.get("english_by") or getattr(a, "english_by", "?") for r in rows.values() if r.get("english")}, key=lambda b: (b != getattr(a, "english_by", "?"), b)):
            mine = [k for k in sorted(rows) if rows[k].get("english") and (rows[k].get("english_by") or getattr(a, "english_by", "?")) == by]
            tl += [f"English of {', '.join('l' + k for k in mine)} in block F: {by}, with the edition's translation guide "
                   "and its structural check (formulas, marks and doubt marks survive); " + ("these rows are new or changed in this pass and the edition's own translator has not seen them."
                   if by == getattr(a, "english_by", "?") else "translated for the row as it stands after this pass, where the edition's own translation did not fit it."), ""]
        json.dump(dict(page=page, words_from=EDITION, starting_text=start, rows=rows, differences=differences, collation=table, counts=dict(cnt),
                       second=second, third=tl, scholar=sl), open(f"{a.dest}/{name}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        T["pages"] += 1
    for k, v in T.items():
        print(f"{k}: {v}")


def cmd_third_run(a):
    """Run folder for a third, blind reading of formulas (26 Dec 2026).  Two kinds of rows that the reader cannot tell
    apart: rows of the second pass with a formula printed as doubtful (kind "doubtful"; given as the first readers got
    them), and transcribed rows with a formula of four or more symbols, clean alignment, no editorial mark, not on a
    test page and not a control of the earlier runs (kind "transcribed"; the expert's words, formulas as marks)."""
    import alignfmt
    from edition.build import page_data
    from formulas import fnorm, macros_of, expand
    from lmtext import toks_to_text
    M = macros_of(open(f"{HERE}/PB-MathLog27-30.tex", encoding="utf-8").read())
    man = {m["page"]: m for m in json.load(open(f"{HERE}/annotations/pages_manifest.json"))}
    old = {(c["page"], c["row"]) for g in (a.g1, a.g2) for c in json.load(open(f"{g}/controls.json", encoding="utf-8"))}
    for sub in ("pages", "lines", "context", "readings_corrected", "readings_corrected_layout_marked", "readings_corrected_layout_survive"):
        os.makedirs(f"{a.out}/{sub}", exist_ok=True)
    names, mapping, summary, third = [], {}, [], []
    for page in sorted(man):
        name = name_of(page); rows, kind = {}, {}
        pp = f"{a.published}/{name}.json"
        if os.path.exists(pp):
            pub = json.load(open(pp, encoding="utf-8")); src = a.g1 if pub["starting_text"] == "readings" else a.g2
            given = {l["line"]: l["lm_text"] for l in json.load(open(f"{src}/readings_corrected/{name}.json", encoding="utf-8"))["lines"]}
            for lid, r in pub["rows"].items():
                if r["doubtful_formulas"] and int(lid) in given:
                    rows[int(lid)] = given[int(lid)]; kind[int(lid)] = "doubtful"
        al = alignfmt.load(page) or {}; blk = alignfmt.block_of(page) if al else None; trans = {}
        for lid, rec in sorted(al.items()):
            if isinstance(rec["spec"], list):
                toks = [blk["tokens"][i] for i in rec["spec"] if i < len(blk["tokens"])]
                if toks:
                    trans[lid] = (toks, bool(rec.get("approx")))
        if page not in TEST:
            for lid, (toks, approx) in trans.items():
                if approx or lid in rows or (page, lid) in old or any(t.get("ed") or t.get("cancelled") or t["k"] not in ("w", "p", "m") for t in toks):
                    continue
                if max([len(fnorm(expand(t["t"], M)) or ()) for t in toks if t["k"] == "m"] or [0]) >= 4:
                    rows[lid] = toks_to_text(toks); kind[lid] = "transcribed"
        if not rows:
            continue
        with open(f"{a.out}/context/{name}.tsv", "w", encoding="utf-8") as f:
            f.write("row\tthe expert's transcription (not your task)\n")
            for lid, (toks, _) in sorted(trans.items()):
                if kind.get(lid) != "transcribed":
                    f.write(f"r{lid:02d}\t{expert_text(toks, lambda tex: '$' + tex + '$', M)}\n")
        d = page_data(page, man); dst = f"{a.out}/pages/{name}.png"
        if not os.path.lexists(dst):
            os.symlink(f"{HERE}/data/pages/{name}.png", dst)
        json.dump(dict(lines=[dict(line=l["line"], bbox=[int(v) for v in l["bbox"]]) for l in d["lines"]]), open(f"{a.out}/lines/{name}.json", "w"))
        out_lines = [dict(line=lid, lm_text=text, layout_sources=[[name, lid, k] for k in range(1, len(text.split()) + 1)]) for lid, text in sorted(rows.items())]
        for sub in ("readings_corrected", "readings_corrected_layout_marked", "readings_corrected_layout_survive"):
            json.dump(dict(lines=out_lines), open(f"{a.out}/{sub}/{name}.json", "w", encoding="utf-8"), ensure_ascii=False)
        names.append(dict(name=name)); mapping[name] = page
        third += [dict(page=page, name=name, row=lid, kind=kind[lid], given=rows[lid]) for lid in sorted(rows)]
        summary.append(dict(page=page, name=name, starting_text="third", rows_without_ink_of_their_own=0, U=len(rows), F=0, controls=0,
                            marks=sum(t.count("¤") for t in rows.values()), context_rows=sum(kind.get(l) != "transcribed" for l in trans)))
    json.dump(names, open(f"{a.out}/pages.json", "w")); json.dump(dict(pages=mapping), open(f"{a.out}/map.json", "w"))
    json.dump([], open(f"{a.out}/controls.json", "w")); json.dump(summary, open(f"{a.out}/summary.json", "w"), indent=1)
    json.dump(third, open(f"{a.out}/third.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    c = collections.Counter(x["kind"] for x in third)
    print(f"{len(summary)} pages | rows {len(third)} ({', '.join(f'{k}: {v}' for k, v in sorted(c.items()))}) | formula marks {sum(s['marks'] for s in summary)}")


def third_lists(out, dirs):
    """The readers' formula lines applied to the run's own rows: {page name: tokens}, and their edit lines."""
    import collate as C
    C.setup(out, f"{out}/map.json"); ED = C.all_edits([d for d in dirs.split(",") if d])
    ED = {n: [e for e in es if e["op"] in ("formula", "insert", "delete", "new")] for n, es in ED.items()}
    return C.apply_pages(ED, 0)[0], ED


def row_formulas(toks):
    """[(index, symbols, text, mark)] of the formulas of one row that are not struck out (formula_check's form)."""
    import formula_check as FC
    out = []
    for i, t in enumerate(toks):
        if t["struck"] or not FC.FORMULA.match(t["text"]) or not (sym := FC.symbols(t["text"])):
            continue
        mark = t.get("k")
        # With an opening quote or bracket glued to ¤, formula_parts gives
        # the word number to that prefix. Only the first supplied piece
        # immediately after the prefix belongs to the mark. An insertion
        # after an ordinary word also has an anchor, but no such fragment.
        if mark is None and i and t.get("anchor"):
            prev = toks[i-1]
            frag = prev.get("fragment_of") or {}
            left, sep, _ = frag.get("text", "").partition("¤")
            if (sep and left and left == prev["text"] and frag.get("k") == prev.get("k")
                    and tuple(t["anchor"]) == (t["row"], prev.get("k")) and prev["row"] == t["row"]):
                mark = prev.get("k")
        out.append((i, sym, t["text"], mark))
    return out


def apply_third(toks, votes, name, lid):
    """Apply the third readings to the same doubtful occurrences that third-score visited."""
    # Both commands use the same row after repair. Older third_readings.json
    # lacks token_index but lists every doubtful formula in that row in order.
    indices = [i for i, *_ in row_formulas(toks) if formula_doubt(toks[i])]
    if len(indices) != len(votes) or any(
            e.get("token_index", i) != i or e["text"] != toks[i]["text"]
            or e["cert"] != toks[i].get("cert")
            or e["second"] != (toks[i].get("second") or {}).get("text")
            for i, e in zip(indices, votes)):
        raise ValueError(f"{name} row {lid}: third readings no longer match the doubtful formulas. Repeat third-score.")
    for i, e in zip(indices, votes):
        toks[i]["third_reading"] = e


def apply_scholar(toks, places, name, lid):
    """Attach the scholar's answers (scripts/scholar.py edition-score: the formulas of a printed row in order) to the
    row's formula tokens, and put its formula in print where the registered rule says so (notebook H26b: only where a
    blind reader had typed the same formula).  Returns the places attached."""
    fs = [t for t in toks if not t["struck"] and t["text"].startswith("$")]
    indices = collections.defaultdict(list)
    for i, t in enumerate(fs, 1):
        indices[t["text"]].append(i)
    # Numbering belongs to the printed row. A missing answer leaves a gap.
    # Resolve against the unedited tokens before changing even one formula.
    matches, seen, used, out = [], set(), set(), []
    for p in sorted(places, key=lambda p: p["n"]):
        n = p["n"]
        hits = indices[p["first"]]
        # A unique spelling can still be located if a preceding token is absent.
        i = hits[0] if len(hits) == 1 else n
        if type(n) is not int or n < 1 or n in seen or i not in hits or i in used:
            raise ValueError(f"{name} row {lid}: cannot locate the scholar's formula {n} unambiguously. Repeat edition-score.")
        if p["act"].startswith("print the scholar's formula") and not (p["answer"] or "").strip():
            raise ValueError(f"{name} row {lid}: empty replacement for formula {n}. Repeat edition-score.")
        seen.add(n)
        used.add(i)
        matches.append((fs[i - 1], p))
    for t, p in matches:
        t["scholar"] = dict(verdict=p["verdict"], act=p["act"], formula=p["answer"], cert=p["cert"], note=p["note"], was=t["text"])
        if p["act"].startswith("print the scholar's formula"):
            t["text"] = p["answer"]
        out.append(t["scholar"])
    return out


def cmd_third_score(a):
    """The third reading against the two earlier ones (rows of kind "doubtful") and against the transcription (rows of
    kind "transcribed").  Writes OUT/third_readings.json for `publish --third` and OUT/differing.json, the transcribed
    rows where the reader typed a formula of four or more symbols otherwise than the transcription."""
    import alignfmt
    import formula_check as FC
    from formulas import fnorm, macros_of, expand
    M = macros_of(open(f"{HERE}/PB-MathLog27-30.tex", encoding="utf-8").read())
    lists, ED = third_lists(a.out, a.dirs); T = collections.Counter(); readings = collections.defaultdict(dict); differing = []; agreeing = []
    cls = lambda n: "1-3" if n <= 3 else "4-10" if n <= 10 else "11+"
    for r in json.load(open(f"{a.out}/third.json", encoding="utf-8")):
        name, lid = r["name"], r["row"]
        if name not in ED:
            T[f"rows not read ({r['kind']})"] += 1; continue
        mine, _ = repair_formula_lines([t for t in lists.get(name, []) if t["row"] == lid and (t.get("pg") or name) == name], ED[name])
        F3 = row_formulas(mine)
        if r["kind"] == "transcribed":
            al = alignfmt.load(r["page"]); blk = alignfmt.block_of(r["page"])
            key = [expand(t["t"], M) for t in (blk["tokens"][i] for i in al[lid]["spec"] if i < len(blk["tokens"])) if t["k"] == "m" and not t.get("cancelled")]
            marks = [k for k, w in enumerate(r["given"].split(), 1) if "¤" in w]
            if len(marks) != len(key):
                T["transcribed rows whose marks do not match the transcription's formulas: left out"] += 1; continue
            T["transcribed rows read"] += 1; at = {f[3]: f for f in F3 if f[3] is not None}; row_diff = []
            for k, tex in zip(marks, key):
                sym = tuple(fnorm(tex) or ()); c = cls(len(sym)); f = at.get(k)
                st = "none" if f is None else "same" if f[1] == sym else "differs"
                T[("key", c, st)] += 1
                if len(sym) >= 4 and st != "same":
                    row_diff.append(dict(mark=k, transcription=tex, third=f[2] if f else None))
            T["formulas the reader typed without a mark on transcribed rows"] += sum(f[3] is None for f in F3)
            if row_diff:
                differing.append(dict(page=r["page"], name=name, row=lid, given=r["given"], formulas=row_diff))
            else:
                agreeing.append(dict(page=r["page"], name=name, row=lid, given=r["given"]))
            continue
        ap = next((f"{d}/{name}.json" for d in a.applied.split(",") if os.path.exists(f"{d}/{name}.json")), None)
        A = json.load(open(ap, encoding="utf-8"))
        toks, _ = repair_formula_lines([t for t in A["tokens"] if t["row"] == lid and (t.get("pg") or name) == name], A.get("edits") or [])
        F1 = row_formulas(toks); out = []
        for i, j in FC.pair_by_mark(F1, F3):
            if i is None:
                continue
            t = toks[F1[i][0]]
            if not formula_doubt(t):
                continue
            sec = (t.get("second") or {}).get("text"); third = F3[j] if j is not None else None
            same = ("none" if third is None else "collator" if third[1] == F1[i][1] else
                    "second" if sec and FC.symbols(sec) == third[1] else "neither")
            T[("doubtful", "second reader had " + ("another" if sec else "none" if t.get("second") else "no comparison") if not (t.get("second") or {}).get("same") else "collator unsure, second the same", same)] += 1
            out.append(dict(token_index=F1[i][0], text=t["text"], second=sec, third=third[2] if third else None, same_as=same, cert=t.get("cert")))
        if out:
            readings[name][f"{lid:02d}"] = out
    json.dump(dict(by=a.by, pages=readings), open(f"{a.out}/third_readings.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(differing, open(f"{a.out}/differing.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(agreeing, open(f"{a.out}/agreeing.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for k, v in sorted(T.items(), key=lambda kv: str(kv[0])):
        print(k if isinstance(k, str) else " | ".join(k), v)
    print(f"transcribed rows with a formula of four or more symbols typed otherwise or not at all: {len(differing)} ({sum(len(d['formulas']) for d in differing)} formulas)")


def cmd_third_recheck(a):
    """Run folder for the second reader of the transcribed rows: every row of FROM/differing.json and, so that the
    reader cannot take every row for a suspect and so that its own agreement with the transcription is measured, as
    many rows of FROM/agreeing.json (drawn by --seed)."""
    import shutil
    diff = json.load(open(f"{a.src}/differing.json", encoding="utf-8")); agree = json.load(open(f"{a.src}/agreeing.json", encoding="utf-8"))
    rnd = random.Random(a.seed); rnd.shuffle(agree); rows = [dict(r, kind="differing") for r in diff] + [dict(r, kind="agreeing") for r in agree[:len(diff)]]
    for sub in ("pages", "lines", "context", "readings_corrected", "readings_corrected_layout_marked", "readings_corrected_layout_survive"):
        os.makedirs(f"{a.out}/{sub}", exist_ok=True)
    by = collections.defaultdict(dict)
    for r in rows:
        by[r["name"]][r["row"]] = r["given"]
    names, mapping, summary = [], {}, []
    for name in sorted(by):
        page = int(name[1:]); mapping[name] = page; names.append(dict(name=name))
        shutil.copyfile(f"{a.src}/context/{name}.tsv", f"{a.out}/context/{name}.tsv"); shutil.copyfile(f"{a.src}/lines/{name}.json", f"{a.out}/lines/{name}.json")
        if not os.path.lexists(f"{a.out}/pages/{name}.png"):
            os.symlink(f"{HERE}/data/pages/{name}.png", f"{a.out}/pages/{name}.png")
        out_lines = [dict(line=lid, lm_text=text, layout_sources=[[name, lid, k] for k in range(1, len(text.split()) + 1)]) for lid, text in sorted(by[name].items())]
        for sub in ("readings_corrected", "readings_corrected_layout_marked", "readings_corrected_layout_survive"):
            json.dump(dict(lines=out_lines), open(f"{a.out}/{sub}/{name}.json", "w", encoding="utf-8"), ensure_ascii=False)
        summary.append(dict(page=page, name=name, starting_text="third", rows_without_ink_of_their_own=0, U=len(by[name]), F=0, controls=0,
                            marks=sum(t.count("¤") for t in by[name].values()), context_rows=0))
    json.dump(names, open(f"{a.out}/pages.json", "w")); json.dump(dict(pages=mapping), open(f"{a.out}/map.json", "w"))
    json.dump([], open(f"{a.out}/controls.json", "w")); json.dump(summary, open(f"{a.out}/summary.json", "w"), indent=1)
    json.dump([dict(page=r["page"], name=r["name"], row=r["row"], kind=r["kind"], given=r["given"]) for r in rows], open(f"{a.out}/third.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(summary)} pages | rows {len(rows)} (differing {len(diff)}, agreeing {len(rows) - len(diff)})")


def judge_places(doubts, three, notes):
    """Keep distinct findings on one row separate, even when the formulas have identical spelling."""
    at = collections.defaultdict(set)
    addresses = set()
    for d in doubts + three:
        address = (d["page"], d["row"], d["mark"])
        if address in addresses or type(d["mark"]) is not int or d["mark"] < 1:
            raise ValueError(f"{address}: invalid or repeated formula mark")
        addresses.add(address)
    for d in doubts:
        at[d["page"], d["row"]].add(d["mark"])
    judged = {}
    for j in notes:
        key = (j["page"], j["row"])
        marks = at.get(key, set())
        if not marks:                   # a note outside this run
            continue
        mark = j.get("mark")
        if mark is None and len(marks) == 1:
            mark, = marks              # legacy row-only finding
        if type(mark) is not int or mark not in marks or (key, mark) in judged:
            raise ValueError(f"{key}: supply one judgment per formula mark")
        judged[key, mark] = j
    for d in doubts:
        j = judged.get(((d["page"], d["row"]), d["mark"]), {})
        d["kind"] = j.get("kind", "not sorted"); d["seen"] = j.get("seen", ""); d["looked_at"] = bool(j.get("looked_at"))
    counts = collections.Counter((d["page"], d["row"]) for d in doubts + three)
    for d in doubts + three:
        if counts[d["page"], d["row"]] == 1:
            del d["mark"]              # leave the original single-place files unchanged


def cmd_third_doubts(a):
    """The transcribed rows after two readers: FROM/differing.json (the first reader's formulas against the
    transcription) and the second reader's lists on the run folder OUT.  Prints the counts and writes
    OUT/doubts.json: the places where both readers typed the same formula and it is not the transcription's."""
    import alignfmt
    import formula_check as FC
    from formulas import fnorm, macros_of, expand
    lists, ED = third_lists(a.out, a.dirs); T = collections.Counter(); doubts = []; three = []
    diff = {(r["name"], r["row"]): r for r in json.load(open(f"{a.src}/differing.json", encoding="utf-8"))}
    M = macros_of(open(f"{HERE}/PB-MathLog27-30.tex", encoding="utf-8").read())
    for r in json.load(open(f"{a.out}/third.json", encoding="utf-8")):
        name, lid = r["name"], r["row"]
        r["kind"] = "differing" if (name, lid) in diff else "agreeing"      # by the scoring as it is now, not as it was when the packet was made
        if name not in ED:
            T["rows not read"] += 1; continue
        mine, _ = repair_formula_lines([t for t in lists.get(name, []) if t["row"] == lid and (t.get("pg") or name) == name], ED[name])
        at = {f[3]: f for f in row_formulas(mine) if f[3] is not None}
        al = alignfmt.load(r["page"]); blk = alignfmt.block_of(r["page"])
        key = [expand(t["t"], M) for t in (blk["tokens"][i] for i in al[lid]["spec"] if i < len(blk["tokens"])) if t["k"] == "m" and not t.get("cancelled")]
        marks = [k for k, w in enumerate(r["given"].split(), 1) if "¤" in w]
        if r["kind"] == "agreeing":
            for k, tex in zip(marks, key):
                sym = tuple(fnorm(tex) or ())
                if len(sym) >= 4:
                    f = at.get(k); T[("rows where the first reader had the transcription's formulas: second reader", "none" if f is None else "same" if f[1] == sym else "differs")] += 1
            continue
        for d in diff[(name, lid)]["formulas"]:
            f = at.get(d["mark"]); sym = tuple(fnorm(d["transcription"]) or ()); first = FC.symbols(d["third"]) if d["third"] else None
            st = ("second reader has none" if f is None else "second reader has the transcription's" if f[1] == sym else
                  "both readers the same, not the transcription's" if first is not None and f[1] == first else "three readings" if first is not None else "second reader has another, first had none")
            T[("formulas the first reader typed otherwise", st)] += 1
            if st.startswith("both readers"):
                doubts.append(dict(page=r["page"], row=lid, mark=d["mark"], transcription=d["transcription"], first=d["third"], second=f[2]))
            elif st == "three readings":                # neither reader has the transcription's formula, and they differ: open
                three.append(dict(page=r["page"], row=lid, mark=d["mark"], transcription=d["transcription"], first=d["third"], second=f[2]))
    judge_places(doubts, three, json.load(open(a.judged, encoding="utf-8")) if getattr(a, "judged", None) else [])
    json.dump(doubts, open(f"{a.out}/doubts.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(three, open(f"{a.out}/three_readings.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if getattr(a, "dest", None):
        json.dump(dict(readers=a.by.split(","), rows_read=sum(1 for r in json.load(open(f"{a.src}/third.json", encoding="utf-8")) if r["kind"] == "transcribed"), places=doubts),
                  open(a.dest, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for k, v in sorted(T.items(), key=lambda kv: str(kv[0])):
        print(k if isinstance(k, str) else " | ".join(k), v)
    print(f"places where two readers agree against the transcription: {len(doubts)} on {len({d['page'] for d in doubts})} pages")
    for k, v in sorted(collections.Counter((d["kind"], "photograph looked at" if d["looked_at"] else "not looked at") for d in doubts).items()):
        print("   " + " | ".join(k), v)


FOR_MT = lambda text: " ".join(re.sub(r"⟨[^⟩]*\?⟩", "⟨…⟩", re.sub(r"~~.*?~~", " ", text.replace("<sup>?</sup>", ""))).split())    # a row as it is given to a translator (struck text and the raised question marks left out)
MT_FEATS = lambda t: (sorted(re.findall(r"\$[^$]*\$", t)), t.count("¤"), t.count("⟨…⟩"), len(re.findall(r"\[[^\]\[]*\?\]", t)))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0]); sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("run"); p.add_argument("out"); p.add_argument("--pages"); p.add_argument("--controls", type=int, default=2); p.add_argument("--seed", type=int, default=30); 
    p.add_argument("--readings", default="readings_a1c", help="folder under data/ with the reading the rows start from: the edition's is readings_a1c "
                   "(the chain of 25 Dec); the first run folder, G1, was built from `readings`, an older reading, by mistake")
    p.set_defaults(f=cmd_run)
    p = sub.add_parser("groups"); p.add_argument("out"); p.add_argument("--rows", type=int, default=45); p.add_argument("--max-pages", type=int, default=4)
    p.add_argument("--skip", help="pages already done, comma-separated"); p.add_argument("--packets", type=int, help="exactly so many packets, evenly filled")
    p.set_defaults(f=cmd_groups)
    p = sub.add_parser("context"); p.add_argument("out"); p.add_argument("packets", nargs="+"); p.set_defaults(f=cmd_context)
    p = sub.add_parser("score"); p.add_argument("out"); p.add_argument("applied"); p.set_defaults(f=cmd_score)
    p = sub.add_parser("third-run"); p.add_argument("out"); p.add_argument("--published", default=f"{HERE}/annotations/gaps2930")
    p.add_argument("--g1", default=f"{HERE}/data/gaps2930/G1"); p.add_argument("--g2", default=f"{HERE}/data/gaps2930/G2"); p.set_defaults(f=cmd_third_run)
    p = sub.add_parser("third-score"); p.add_argument("out"); p.add_argument("dirs"); p.add_argument("--applied", required=True, help="folders of the collated lists, comma-separated")
    p.add_argument("--by", default="?"); p.set_defaults(f=cmd_third_score)
    p = sub.add_parser("third-recheck"); p.add_argument("out"); p.add_argument("--from", dest="src", required=True); p.add_argument("--seed", type=int, default=3012); p.set_defaults(f=cmd_third_recheck)
    p = sub.add_parser("third-doubts"); p.add_argument("out"); p.add_argument("dirs"); p.add_argument("--from", dest="src", required=True)
    p.add_argument("--judged", help="JSON list of {page, row, kind, seen, looked_at}. Include mark (word number) for multiple findings on a row"); p.add_argument("--dest", help="the list for the edition builder")
    p.add_argument("--by", default="?,?", help="the two readers' models, first,second"); p.set_defaults(f=cmd_third_doubts)
    p = sub.add_parser("publish"); p.add_argument("out"); p.add_argument("applied"); p.add_argument("dest")
    p.add_argument("--scholar", help="edition_score.json of scripts/scholar.py edition-score"); p.add_argument("--scholar-by", default="?")
    p.add_argument("--third", help="third_readings.json of `third-score`"); p.add_argument("--english", help="id TAB English [TAB translator of this row, if not --english-by], ids pNNN_lLL"); p.add_argument("--english-by", default="?")
    p.add_argument("--third-keep", help="JSON list of {name, row, text, reason}: formulas that stay marked although the third reading is the first")
    p.set_defaults(f=cmd_publish)
    a = ap.parse_args(); a.f(a)


if __name__ == "__main__":
    main()
