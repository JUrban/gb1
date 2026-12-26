#!/usr/bin/env python
"""Pages of a notebook that were read while the chain was developed and tested, written out as they stand:
no page is read again and no word is changed.

    python scripts/ms1927/earlier_pages.py PLAN.json OUT

PLAN.json:
    {"title": "1927 notebook", "photos": "photos/PB-Vorl1927", "map": "annotations/ms1927/mapping.json", "note": "…",
     "groups": [{"run": "data/ms1927/LAY", "numbers": [1, 2, …], "collation": ["DIR", …], "min": 60,
                 "applied": "DIR", "what": "one line on how these pages were read"}, …]}

`numbers` are the numbers the writer put on the pages (the mapping gives the page image).  For every page
OUT/pNNN.md is written: a head with the photograph and with what was done to the page, the list of the
collator's changes where the page was collated (`collation`: packet folders with the collators' edit lists,
applied through scripts/ms1927/collate.py as for the edition, changes from certainty `min`), and the running
text in the writer's order with the confidence marks of the reading.  With `applied` (a folder of the collated
token lists written by `collate.py apply` with the same `collation` and `min`, and then given the second reading
of the formulas by `formula_check.py`), the lists are taken from there: a formula of four or more symbols that the
second reader typed otherwise is printed as doubtful and both readings are listed, as in the edition.
OUT/pages.json lists the pages,
OUT/text.md has the running text of all of them without the struck passages.  Nothing is read but the runs,
the edit lists and the mapping: no transcription.
"""
from __future__ import annotations

import collections, json, os, sys

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(HERE, "scripts"), os.path.join(HERE, "src"), HERE, os.path.join(HERE, "scripts", "ms1927")]
import collate as C                                      # noqa: E402

SIDE = {"L": "left side", "R": "right side", "S": "single leaf"}


def marks_of(run, cal):
    from edition import machine
    rows_of = {}

    def marks(pg):
        if pg not in rows_of:
            rows, bp = {}, f"{run}/readings_corrected/{pg}.json"
            R = json.load(open(bp, encoding="utf-8")) if os.path.exists(bp) else {"lines": []}
            for l in R["lines"]:
                l["_heldout"] = R.get("heldout")
                toks, c = C.S.row_text(l).split(), l.get("corrected") or {}
                ws = machine.words_of(l, cal) if (c.get("words") or (not c and l.get("nbest"))) else None
                rows[l["line"]] = ws if ws is not None and [w["tok"] for w in ws] == toks else [dict(tok=t, cls="M") for t in toks]
            rows_of[pg] = rows
        return rows_of[pg]
    return marks


def second_counts(A):
    """As collate.py's index entry: formulas of four or more symbols compared with a second reading, and how they fared."""
    if not A or not A.get("second_formula_reading"):
        return None
    long_ = [t for t in A["tokens"] if not t["struck"] and t.get("second") is not None and len(C.fnorm(t["text"]) or ()) >= C.SECOND_FROM]
    st = sum(1 for t in long_ if not t["second"]["same"] and C.settled(t))
    same = sum(1 for t in long_ if t["second"]["same"])
    return dict(by=A["second_formula_reading"]["by"], compared=len(long_), same=same, doubtful=len(long_) - same - st, settled_by_third_look=st)


def main():
    plan_file, out = sys.argv[1:3]
    P = json.load(open(plan_file, encoding="utf-8"))
    import pipeline
    from edition import machine
    cal = machine.calibration(pipeline.defaults()["calibration"])
    os.makedirs(out, exist_ok=True)
    up = os.path.relpath(HERE, os.path.abspath(out))
    pages = []
    for g in P["groups"]:
        run = os.path.join(HERE, g["run"])
        C.setup(run, os.path.join(HERE, P["map"]))
        lists = C.run_lists()
        by_number = {C.a.mapping.get(n): n for n in C.a.names if C.a.mapping.get(n) is not None}
        ED = C.all_edits([d for d in g.get("collation", [])])
        mn = g.get("min", 60)
        done, skipped, elsewhere = C.apply_pages(ED, mn) if ED else ({}, {}, {})
        marks = marks_of(run, cal)
        for num in g["numbers"]:
            name = by_number[num]
            tokens = done.get(name, lists[name])
            edits = ED.get(name, []) if name in ED else None
            A, ap = None, os.path.join(g["applied"], name + ".json") if g.get("applied") else None
            if ap and os.path.exists(ap):
                A = json.load(open(ap, encoding="utf-8"))
                plain_of = lambda T: [(t["text"], t["struck"], t["row"], t["k"], t.get("pg")) for t in T]
                assert plain_of(A["tokens"]) == plain_of(tokens), f"{name}: the applied list is not this collation's"
                tokens = A["tokens"]

            def word_at(t, name=name):
                ws = marks(t.get("pg") or name).get(t["row"]) or []
                w = ws[t["k"] - 1] if t.get("k") and 0 < t["k"] <= len(ws) else None
                return w if w is not None and w["tok"] == t["text"] else None

            text = C.collated_text(tokens, word_at, struck=True)
            plain = C.collated_text(tokens, word_at, struck=False)
            other = sorted({t.get("pg") for t in tokens} - {name, None})
            pages.append(dict(number=num, name=name, photo=name.rsplit("_", 1)[0] + ".jpeg", side=name.rsplit("_", 1)[1], file=f"p{num:03d}.md",
                              run=os.path.basename(run), what=g["what"], collated=edits is not None, text=text, plain=plain, edits=edits or [],
                              second=C.second_reading_section(A) if A else [], formulas_second=second_counts(A),
                              not_placed={e["src"] for e in skipped.get(name, [])}, min=mn, rows_of=other,
                              words=len([t for t in tokens if not t["struck"] and any(ch.isalpha() for ch in t["text"]) and "$" not in t["text"]]),
                              struck=sum(1 for t in tokens if t["struck"]), formulas=sum(1 for t in tokens if not t["struck"] and "$" in t["text"]),
                              marks_left=sum(1 for t in tokens if not t["struck"] and "¤" in t["text"])))
    pages.sort(key=lambda e: e["number"])
    num_of = {e["name"]: e["number"] for e in pages}
    for i, e in enumerate(pages):
        nav = [f"[photograph]({up}/{P['photos']}/{e['photo']})"]
        if i:
            nav.append(f"[previous page]({pages[i - 1]['file']})")
        if i + 1 < len(pages):
            nav.append(f"[next page]({pages[i + 1]['file']})")
        nav.append("[these pages](README.md)")
        doc = [f"# {P['title']}, the writer's page {e['number']} ({e['photo']}, {SIDE[e['side']]})", "", " · ".join(nav), "",
               "> **Machine reading, not a transcription. Nobody has checked this page against the manuscript.**"]
        doc += ["> " + ln if ln.strip() else ">" for ln in P["note"].split("\n")]
        doc += [f"> This page: {e['what']}  Run `{e['run']}`." + ("" if e["collated"] else "  **No second pass (editor and collator) was made on this page.**"), ""]
        if e["rows_of"]:
            doc += ["The running text below also holds rows of " + ", ".join(f"page {num_of.get(n, n)}" for n in e["rows_of"]) + ", taken in at the writer's mark.", ""]
        if e["collated"]:
            cnt = collections.Counter(); table = []
            cell = lambda x: str(x).replace("|", "\\|").replace("\n", " ")
            for ed in e["edits"]:
                st = "left as it was" if ed["op"] == "keep" else "could not be placed" if ed["src"] in e["not_placed"] else "doubt only, not applied" if ed["cert"] < e["min"] else "applied"
                cnt[st] += 1
                table.append(f"| l{ed['row']:02d} | {C.WHAT.get(ed['op'], ed['op'])} | {cell(ed['where'])} | {cell(ed['text']) if ed['text'] else ''} | {ed['cert']} | {cell(ed['seen'])} | {st} |")
            e["applied"], e["doubts"] = cnt["applied"], cnt["doubt only, not applied"]
            doc += [f"{C.CO_MARK} (editor and collator passes)", "",
                    f"{cnt['applied']} changes applied; {cnt['doubt only, not applied']} below certainty {e['min']} listed as doubts and not applied; "
                    f"{cnt['could not be placed']} could not be placed.  Rows are the row frames of the page image; `r08:13` in a target is word 13 of row l08.", "",
                    "| row | what | where | text | certainty | what the collator saw | |", "|---|---|---|---|---|---|---|"] + table + [""] + e["second"]
        doc += [f"{C.RT_MARK} (machine reading; unreliable words left out as ⟨…⟩)", "",
                "In the writer's order: `¤` for a formula not read, formulas the collator typed as `$…$`, `[…?]` for a word read with less certainty"
                + (" or a formula that a second reader typed otherwise, " if e["second"] else ", ") +
                "text struck out on the paper at its place as ~~struck~~.", "", e["text"], ""]
        open(f"{out}/{e['file']}", "w", encoding="utf-8").write("\n".join(doc))
    with open(f"{out}/text.md", "w", encoding="utf-8") as f:
        f.write(f"# {P['title']}: running text of the writer's pages {', '.join(str(e['number']) for e in pages)}\n\n"
                "**Machine reading, not checked against the manuscript.**  See [README.md](README.md) for what these pages are.  Struck passages are left out.\n")
        for e in pages:
            f.write(f"\n## Page {e['number']} ([page file]({e['file']}))\n\n{e['plain']}\n")
    keep = ("number", "name", "photo", "side", "file", "run", "what", "collated", "applied", "doubts", "words", "struck", "formulas", "marks_left", "formulas_second")
    json.dump([{k: e[k] for k in keep if e.get(k) is not None} for e in pages], open(f"{out}/pages.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    for e in pages:
        print(f"page {e['number']:3d} {e['name']} run {e['run']}: words {e['words']}, struck {e['struck']}, formulas typed {e['formulas']}, marks left {e['marks_left']}, "
              + (f"collated: {e.get('applied', 0)} applied, {e.get('doubts', 0)} doubts" if e["collated"] else "not collated"))
    print(len(pages), "pages ->", out, "| words", sum(e["words"] for e in pages))


if __name__ == "__main__":
    main()
