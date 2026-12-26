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
        got = machine.load_page(page, "readings"); lines = got[0] if got else {}
        work = {}
        for lid, k in sorted(kinds.items()):
            l = lines.get(lid)
            if k == "U":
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
        summary.append(dict(page=page, name=name, U=sum(kinds[l] == "U" for l in work), F=sum(kinds[l] == "F" for l in work), controls=len(chosen),
                            marks=sum(t.count("¤") for t in work.values()), context_rows=len(trans) - len(chosen)))
    json.dump(names, open(f"{a.out}/pages.json", "w")); json.dump(dict(pages=mapping), open(f"{a.out}/map.json", "w"))
    json.dump(controls, open(f"{a.out}/controls.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(summary, open(f"{a.out}/summary.json", "w"), indent=1)
    c = collections.Counter(x["kind"] for x in controls)
    print(f"{len(summary)} pages | rows to work on: U {sum(s['U'] for s in summary)}, F {sum(s['F'] for s in summary)}, formula marks {sum(s['marks'] for s in summary)} | "
          f"controls {len(controls)} ({', '.join(f'{k}: {v}' for k, v in sorted(c.items()))}) | context rows {sum(s['context_rows'] for s in summary)}")


def cmd_groups(a):
    S = json.load(open(f"{a.out}/summary.json")); groups, cur, n = [], [], 0
    for s in S:
        r = s["U"] + s["F"] + s["controls"]
        if cur and (n + r > a.rows or len(cur) >= a.max_pages):
            groups.append((cur, n)); cur, n = [], 0
        cur.append(s["page"]); n += r
    if cur:
        groups.append((cur, n))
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
    W = collections.defaultdict(collections.Counter); F = collections.Counter(); seen = 0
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
        key = [t for t in (blk["tokens"][i] for i in al[c["row"]]["spec"] if i < len(blk["tokens"])) if not t.get("cancelled")]
        ref = S.words(toks_to_text(key)); before = S.words(c["given"]); after = C.wordlist(toks)
        g = c["kind"]
        W[g]["rows"] += 1; W[g]["words"] += len(ref); W[g]["before"] += editdistance.eval(ref, before); W[g]["after"] += editdistance.eval(ref, after)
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
            for part in re.findall(r"\$[^$]*\$|[^$]+", t["text"]):
                if part.startswith("$") and len(part) > 1:
                    f = fnorm(part)
                    if f:
                        H.append(("m", tuple(f), part, True, t.get("second"), t.get("third")))
                else:
                    for piece in re.split(r"(¤)", part):
                        if piece == "¤":
                            H.append(("m", ("¤",), "¤", True, None, None))
                        else:
                            H += [("w", w, w, True, None, None) for w in S.words(piece)]
        nkey = sum(r[0] == "m" for r in R); F["formulas of the transcription on the control rows"] += nkey
        for i, j in C.align_mixed(R, [h[:4] for h in H]):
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
        print(f"  words, {g}: rows {c['rows']}, words {c['words']}, errors before the second pass {c['before']} ({100 * c['before'] / max(1, c['words']):.1f} %), after {c['after']} ({100 * c['after'] / max(1, c['words']):.1f} %)")
    print("  formulas of the transcription on these rows:", F["formulas of the transcription on the control rows"])
    for k in ("1-3", "4-10", "11+"):
        for st in ("two readings the same", "second reader has another", "second reader has none", "no second reading", "mark left unread", "no formula typed"):
            e, o = F[(k, st, "exact")], F[(k, st, "off")]
            if e + o:
                print(f"   {k:5s} symbols | {st:26s} | {e + o:4d} | symbol for symbol as the transcription {e:4d} | not {o:4d}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0]); sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("run"); p.add_argument("out"); p.add_argument("--pages"); p.add_argument("--controls", type=int, default=2); p.add_argument("--seed", type=int, default=30); p.set_defaults(f=cmd_run)
    p = sub.add_parser("groups"); p.add_argument("out"); p.add_argument("--rows", type=int, default=45); p.add_argument("--max-pages", type=int, default=4); p.set_defaults(f=cmd_groups)
    p = sub.add_parser("context"); p.add_argument("out"); p.add_argument("packets", nargs="+"); p.set_defaults(f=cmd_context)
    p = sub.add_parser("score"); p.add_argument("out"); p.add_argument("applied"); p.set_defaults(f=cmd_score)
    a = ap.parse_args(); a.f(a)


if __name__ == "__main__":
    main()
