#!/usr/bin/env python3
"""The text pass with the rows of a page in the order the writer wants them read.

    layout_text.py make RUN LAYOUT_OUT DEST [--sub readings] [--pages 10-16,20,21]
        DEST/pages/pNNN.txt: the page files of the text pass (scripts/correct.py), every row once, at the place where
        the layout record LAYOUT_OUT (scripts/layout_pass.py; made on or carried to RUN/SUB) has it read, with a
        `note` line saying what the record knows about the row.  A row that is read on another page stands in that
        page's file under a key that names its own page (p011.03).  Words are not moved inside rows; nothing is
        removed.  Also DEST/INSTRUCTIONS.md (config/corrector.md + config/corrector_order.md), DEST/answers/,
        DEST/keys.json (the keys of every page file, in order).
    layout_text.py route DEST ANSWERS
        the reader's answers sorted back to the pages their rows stand on: ANSWERS/pNNN.json as the text pass
        writes them (pipeline.py passes apply reads them from OUT/passes/text/answers).

The notes are built from the record's entries and the words of the reading in RUN/SUB only; the record's free
text (`seen`, `remarks`) is not shown, because it was written by a reader who had another reading before them.
"""
import argparse, json, os, re, shutil, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(HERE, "scripts"), os.path.join(HERE, "src")]
import layout_pass as lp  # noqa: E402


def load(run, sub, out):
    """The pages of a run with their layout record, as layout_pass.apply reads them, and the page numbers of the run."""
    names = [p["name"] for p in json.load(open(f"{run}/pages.json"))]
    made = json.load(open(f"{out}/made_from.json")) if os.path.exists(f"{out}/made_from.json") else {}
    pages, num = [], {}
    for k, name in enumerate(names, 1):
        f, g = f"{run}/{sub}/{name}.json", f"{out}/answers/p{k:03d}.json"
        if not os.path.exists(f):
            continue
        lines = json.load(open(f, encoding="utf-8"))["lines"]
        A = json.load(open(g, encoding="utf-8")) if os.path.exists(g) else {}
        if A and made.get("rows", {}).get(name) not in (None, lp.fingerprint(lines)):
            raise SystemExit(f"{name}: the layout record was made for another reading of these rows; carry it over first (layout_pass.py carry)")
        rows = [e for e in A.get("rows", []) if isinstance(e, dict) and isinstance(e.get("row"), int) and lp.used(e)]
        marks = [m for m in A.get("marks") or [] if isinstance(m, dict) and lp.used(m)]
        pages.append(dict(name=name, lines=lines, rows=rows, marks=marks, number=A.get("page_number"),
                          cancelled=A.get("cancelled") is True, order=A.get("order")))
        num[name] = k
    return pages, num


def stream(pages):
    """The rows of a run in the order the record has them read.  Returns ({page name: [row key, ...]}, {row key: where
    its words stand}): a row key is (page name, row); every row of every page appears exactly once, in the list of
    the page on which it is read.  A row that leaves as a whole stands where its words go; a row that only gives
    some words away stays at its place."""
    _, _, src = lp.present_run(pages, False, True, sources=True)
    at = {}                                                       # row key -> presentation rows in which its words stand
    for P in pages:
        for l in P["lines"]:
            for n, r, _ in src[P["name"]][l["line"]]:
                at.setdefault((n, r), []).append((P["name"], l["line"]))
    out, done = {}, set()
    for P in pages:
        order = [l["line"] for l in P["lines"]]
        if P.get("order") and sorted(P["order"]) == sorted(order):
            order = P["order"]
        seq = []
        for R in order:
            here = (P["name"], R)
            for n, r, _ in src[P["name"]][R]:
                k = (n, r)
                if k in done:
                    continue
                if k == here or k not in at.get(k, []):       # the row itself, or one that left its place whole
                    seq.append(k); done.add(k)
            if here not in done and here not in at:               # nothing read in this row: it stays where it is
                seq.append(here); done.add(here)
        out[P["name"]] = seq
    for P in pages:                                               # rows whose words all went into other rows piecewise stay at home
        for l in P["lines"]:
            k = (P["name"], l["line"])
            if k not in done:
                i = [x for x in out[P["name"]] if x[0] == P["name"] and x[1] < k[1]]
                out[P["name"]].insert(out[P["name"]].index(i[-1]) + 1 if i else 0, k); done.add(k)
    return out, at


def _cut(toks, k):
    """A place in a row, in words: after word k."""
    k = max(0, min(int(k or 0), len(toks)))
    if not toks:
        return "in"
    if k == 0:
        return f'before the first word ("{" ".join(toks[:2])}")'
    if k >= len(toks):
        return f'after the last word ("{" ".join(toks[-2:])}")'
    return f'after "{" ".join(toks[max(0, k - 2):k])}", before "{" ".join(toks[k:k + 2])}"'


def notes_for(pages, num, name_of=None):
    """{row key: [note, ...]} from the records' entries and marks.  A row named in a note is a row of the same page;
    name_of(row key of the note, row key named) gives how it is written (make: by the key under which it is shown)."""
    toks = {(P["name"], l["line"]): lp.row_text(l).split() for P in pages for l in P["lines"]}
    by_number, _ = lp.destination_pages(pages)
    N = {}

    def say(k, text):
        N.setdefault(k, []).append(re.sub("\x00(\\d+)", lambda m: name_of(k, (k[0], int(m.group(1)))) if name_of else m.group(1), text))

    for P in pages:
        for e in P["rows"]:
            k = (P["name"], e["row"])
            if k not in toks:
                continue
            if e.get("struck") == "all":
                say(k, "struck out by the writer")
            elif e.get("struck"):
                w = [toks[k][int(x) - 1] for x in e["struck"] if 1 <= int(x) <= len(toks[k])]
                if w:
                    say(k, f'struck out by the writer: "{" ".join(w)}"')
            t = e.get("target") if isinstance(e.get("target"), dict) else None
            if e.get("role") in ("insertion", "piece") and t:
                what = "insertion" if e["role"] == "insertion" else "part of another row's line"
                if t.get("page") is not None and t.get("row") is None:
                    Q = by_number.get(lp._digits(t["page"]))
                    where = f"read on page {num[Q['name']]:03d}" if Q is not None and Q is not P else f"for the writer's page {t['page']}"
                elif (P["name"], t.get("row")) in toks:
                    where = f"read in row \x00{t['row']:02d} {_cut(toks[(P['name'], t['row'])], t.get('after_word'))}"
                else:
                    where = None
                if where and e.get("words"):
                    w = [toks[k][int(x) - 1] for x in e["words"] if 1 <= int(x) <= len(toks[k])]
                    say(k, f'the words "{" ".join(w)}" are {"an insertion" if e["role"] == "insertion" else what}: {where}')
                elif where:
                    say(k, f"{what}: {where}")
                    for r in e.get("continues") or []:
                        if (P["name"], r) in toks:
                            say((P["name"], r), f"continues row \x00{e['row']:02d} ({what})")
            elif e.get("role") == "heading":
                say(k, "heading")
            elif e.get("role") == "apart":
                say(k, "stands apart from the running text (remark, margin, list or number)")
        for m in P["marks"]:
            k = (P["name"], m.get("row"))
            if k in toks:
                say(k, f"here the writer calls for text from page {m.get('from_page')} ({_cut(toks[k], m.get('after_word'))})")
    return N


def make(a):
    import correct
    pages, num = load(a.run, a.sub, a.layout)
    want = set()
    for part in (a.pages or f"1-{max(num.values())}").split(","):
        lo, _, hi = part.partition("-")
        want |= set(range(int(lo), int(hi or lo) + 1))
    seq, _ = stream(pages)
    line = {(P["name"], l["line"]): l for P in pages for l in P["lines"]}
    shown = {k: P["name"] for P in pages for k in seq[P["name"]]}

    def name_of(k, t):                                            # a row named in a note of row k: the key under which it is shown
        if t not in shown:
            return f"{t[1]:02d}"
        key = f"{t[1]:02d}" if shown[t] == t[0] else f"p{num[t[0]]:03d}.{t[1]:02d}"
        return key if shown[t] == shown.get(k) else f"{key} (in the page file of page {num[shown[t]]:03d})"

    N = notes_for(pages, num, name_of)
    os.makedirs(f"{a.dest}/pages", exist_ok=True); os.makedirs(f"{a.dest}/answers", exist_ok=True)
    keys = {}; n = moved = foreign = 0
    for P in pages:
        k = num[P["name"]]
        if k not in want:
            continue
        out = [f"PAGE {k:03d}", ""]; keys[f"{k:03d}"] = []
        gone = sorted(r for (nm, r), where in shown.items() if nm == P["name"] and where != P["name"])
        if gone:
            there = sorted({num[shown[(P["name"], r)]] for r in gone})
            out += [f"(rows {', '.join(f'{r:02d}' for r in gone)} of this page are read on page {', '.join(f'{t:03d}' for t in there)} and stand in that page file)", ""]
        prev = None
        for nm, r in seq[P["name"]]:
            block, read = correct.row_block(line[(nm, r)], n_alts=a.alts)
            key = f"{r:02d}" if nm == P["name"] else f"p{num[nm]:03d}.{r:02d}"
            assert block[0].startswith(f"row {r:02d}")
            block[0] = f"row {key}" + block[0][len(f"row {r:02d}"):]
            notes = list(N.get((nm, r), []))
            if nm != P["name"]:
                notes.insert(0, f"row {r:02d} of page {num[nm]:03d}, read here"); foreign += 1
            block[1:1] = [f"  note  : {t}" for t in notes]
            out += block; keys[f"{k:03d}"].append(key); n += read
            moved += prev is not None and nm == P["name"] and prev[0] == nm and r < prev[1]
            prev = (nm, r)
        open(f"{a.dest}/pages/p{k:03d}.txt", "w", encoding="utf-8").write("\n".join(out))
    json.dump(keys, open(f"{a.dest}/keys.json", "w"), indent=1)
    open(f"{a.dest}/INSTRUCTIONS.md", "w", encoding="utf-8").write(
        open(f"{HERE}/config/corrector.md", encoding="utf-8").read().rstrip("\n") + "\n\n" + open(f"{HERE}/config/corrector_order.md", encoding="utf-8").read())
    print(f"text pass in the writer's order: {len(keys)} pages, {n} rows to read, {foreign} rows shown on another page than their own, "
          f"{moved} places where the order differs from the paper -> {a.dest}")


def route(a):
    keys = json.load(open(f"{a.dest}/keys.json"))
    out, strange, submitted = {}, [], set()
    origins = {}
    for f in sorted(os.listdir(f"{a.dest}/answers")):
        m = re.fullmatch(r"p(\d{3})\.json", f)
        if not m:
            continue
        A = json.load(open(f"{a.dest}/answers/{f}", encoding="utf-8"))
        if m.group(1) in keys:
            submitted.add(m.group(1))
        for key, v in (A.get("rows") or {}).items():
            if key not in keys.get(m.group(1), []):
                strange.append(f"{f}: {key}"); continue
            page, row = (key[1:4], key[5:]) if key.startswith("p") else (m.group(1), key)
            out.setdefault(page, {})[row] = v
            origins[(page, row)] = m.group(1)
    os.makedirs(a.answers, exist_ok=True)
    # passes look treats a file as an answer. Keep explicit empty submissions and moved
    # rows, but do not turn every unanswered page in keys.json into an empty submission.
    pages = set(out) | submitted
    for page in sorted(pages):
        json.dump(dict(page=int(page), rows=out.get(page, {})), open(f"{a.answers}/p{page}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"answers for {sum(len(v) for v in out.values())} rows sorted to {len(pages)} pages -> {a.answers}"
          + (f"; {len(strange)} keys that no page file has, left out: {', '.join(strange[:8])}" if strange else ""))

    return origins


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    q = sub.add_parser("make"); q.add_argument("run"); q.add_argument("layout"); q.add_argument("dest")
    q.add_argument("--sub", default="readings"); q.add_argument("--pages"); q.add_argument("--alts", type=int, default=8)
    q = sub.add_parser("route"); q.add_argument("dest"); q.add_argument("answers")
    a = ap.parse_args()
    dict(make=make, route=route)[a.cmd](a)


if __name__ == "__main__":
    main()
