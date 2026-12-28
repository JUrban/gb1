#!/usr/bin/env python
"""The pass over cut edges: what stands beyond the edge of the straightened page, on the row that runs into it?

    python scripts/edge_pass.py packet DEST --table annotations/edges/ms2930.tsv [--labels FILE] [--cuts 12] [--nothing 6]
                                             [--seed 89] [--readers opus,sonnet] [--at-end]
    python scripts/edge_pass.py score DEST [--show]

`scripts/edge_audit.py` says at which side edges of a page a stroke runs across the edge.  Here a reader gets,
for each such edge, the row that runs into it: the beginning of the row as it is typed (its end is held back),
and one picture from the page built 130 pixels wider, with the old edge marked.  The reader types what stands
beyond the mark.  No argument, no ledger, no neighbouring rows.

Hidden controls, on rows that a transcriber typed and that end well inside the page: a mark set a little
before the end of the row's ink (right answer: the end of the transcribed row) and a mark set after it (right
answer: `nothing`).  The paper goes on beyond such a mark, so a careful reader can tell a control from an
edge; the controls measure reading, not honesty.

1929/30 only (`--ms 2930`); the pictures stay outside Git.
"""
import argparse, csv, glob, json, os, random, re, shutil, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [f"{HERE}/scripts/ms1927", f"{HERE}/scripts", f"{HERE}/src", HERE]
M = 130                                                          # the margin of the wide page
MODELS = {"opus": "claude-opus-5-6", "sonnet": "claude-sonnet-5-6"}


def load_rows():
    rows = {}
    for f in sorted(glob.glob(f"{HERE}/annotations/gaps2930/p*.json")):
        rows[int(re.search(r"p(\d+)\.json$", f).group(1))] = json.load(open(f, encoding="utf-8"))["rows"]
    return rows


def typed_rows(page, rows_by_page):
    """{row: (text, 'expert' | 'second pass' | 'first reading')} of a page of 1929/30."""
    import alignfmt, loop_marks as LM
    text = LM.page_rows(page, rows_by_page)
    base = LM.page_rows(page, rows_by_page, first=False)
    al = alignfmt.load(page) or {}
    src = lambda r: ("first reading" if r not in base else
                     "expert" if r in al and isinstance(al[r]["spec"], list) and f"{r:02d}" not in rows_by_page.get(page, {}) else "second pass")
    return {r: (t, src(r)) for r, t in text.items()}


def frames(page):
    return {int(l["line"]): l["bbox"] for l in json.load(open(f"{HERE}/data/lines/p{page:03d}.json", encoding="utf-8"))["lines"] if l.get("bbox")}


def row_at(box, fr):
    """The row whose frame shares most height with a piece of ink (x, y, w, h); None if none does."""
    x, y, w, h = box
    best = max(fr.items(), key=lambda kv: min(kv[1][3], y + h) - max(kv[1][1], y), default=None)
    return best[0] if best and min(best[1][3], y + h) - max(best[1][1], y) > 0 else None


def pieces(text):
    """A typed row in pieces: formulas whole, words one by one."""
    return re.findall(r"\$[^$]*\$|[^\s$]+", text)


def shown(text, side, share=0.6):
    """The part of a typed row a reader is given: its beginning if the mark is at the right, its end if at the left."""
    p = pieces(text)
    k = max(1, int(len(p) * share)) if len(p) > 1 else 0
    return (" ".join(p[:k]) + " …") if side == "right" else ("… " + " ".join(p[len(p) - k:]))


def held(text, side, share=0.6):
    p = pieces(text)
    k = max(1, int(len(p) * share)) if len(p) > 1 else 0
    return " ".join(p[k:]) if side == "right" else " ".join(p[:len(p) - k])


def signs(text):
    """A typed row or an answer as one run of signs: formulas by their signs, words by their letters.  The braces
    that only group what a bar covers are not ink and are left out; brackets and numerals typed outside a formula
    (`in (9)):`) are signs like those inside one; full stops, commas and colons are not compared."""
    import loop_marks as LM
    out = []
    text = re.sub(r"^\[\s*(.*?)\s*\?\]$", r"\1", text.strip())      # a row the edition prints as doubtful, `[ … ?]`: the brackets are not ink
    for p in pieces(text):
        if p.startswith("$"):
            n = LM.norm(p)
            out += [x for x in n if x not in ("{", "}")] if isinstance(n, tuple) else []
        else:
            for run in re.findall(r"[^\W\d_]+|\d+|[()\[\]{}]", p.replace("(?)", "")):
                out.append(run.lower())
    return out


def ends_with(key, answer, side="right"):
    """Is the answer the end (the beginning, at a left edge) of the row?  The sign the mark runs through may be missed or
    typed in part: the answer counts with or without its first (last) sign, if anything is left."""
    k, a = signs(key), signs(answer)
    if side == "left":
        k, a = k[::-1], a[::-1]
    for cand in (a, a[1:]):
        if cand and k[-len(cand):] == cand:
            return True
    return False


def wide(page, cache={}):
    """(the wide page, its width) of a page of 1929/30."""
    if page not in cache:
        import edge_audit as E
        import numpy as np
        rec = next(r for r in E.records("2930") if r["name"] == f"p{page:03d}")
        rgb = E.load_rgb(rec["photo"])
        if rec["rotate180"]:
            rgb = np.ascontiguousarray(rgb[::-1, ::-1])
        ext, ok, pw = E.extended(rgb, rec, M)
        E.with_old(ext, rec, pw, M)
        cache.clear(); cache[page] = (ext, pw)
    return cache[page]


def ink_end(ext, frame, side="right", lo=0.2):
    """The last column (first, at the left) of the row's frame that holds ink, in page coordinates."""
    import numpy as np
    from ink import darkness
    x0, y0, x1, y1 = frame
    d = darkness(ext[M + y0:M + y1, M + max(x0 - 40, 0):M + x1 + 40])
    cols = np.where((d > lo).sum(0) >= 2)[0]
    if not len(cols):
        return None
    return int(max(x0 - 40, 0) + (cols[-1] if side == "right" else cols[0]))


def picture(ext, pw, frame, at, side, pad=45, zoom=2.0, inside=330):
    """One picture of a row at a mark: the row's band from the page's other side to 130 px beyond the mark, reduced,
    and under it the place enlarged.  The mark is drawn above and below the band only, never through the ink."""
    import cv2
    import numpy as np
    x0, y0, x1, y1 = frame
    ya, yb = max(0, M + y0 - pad), min(ext.shape[0], M + y1 + pad)
    xa, xb = (M, M + at + M) if side == "right" else (M + at - M, M + pw)
    xa, xb = max(0, xa), min(ext.shape[1], xb)
    band = ext[ya:yb, xa:xb].copy()
    mx = (M + at) - xa
    for im, x in ((band, mx),):
        im[:14, max(0, x - 1):x + 1] = (220, 0, 0); im[-14:, max(0, x - 1):x + 1] = (220, 0, 0)
    f = min(1.0, 1000 / band.shape[1])
    over = cv2.resize(band, (max(1, round(band.shape[1] * f)), max(1, round(band.shape[0] * f))), interpolation=cv2.INTER_AREA)
    za, zb = (max(0, mx - inside), band.shape[1]) if side == "right" else (0, min(band.shape[1], mx + inside))
    z = cv2.resize(band[:, za:zb], None, fx=zoom, fy=zoom, interpolation=cv2.INTER_CUBIC)
    w = max(over.shape[1], z.shape[1])
    canvas = np.full((over.shape[0] + z.shape[0] + 18, w, 3), 255, np.uint8)
    canvas[:over.shape[0], :over.shape[1]] = over
    canvas[over.shape[0] + 18:, :z.shape[1]] = z
    return canvas


def beside(fr, r):
    """Is another row of the page written on the same line, to the right of row r?  (Page 69 rows 18 and 19 in
    H89: a mark set after the end of row 18 had row 19 beyond it.)"""
    x0, y0, x1, y1 = fr[r]
    for q, (a0, b0, a1, b1) in fr.items():
        if q != r and a0 > x1 - 100 and min(y1, b1) - max(y0, b0) > 0.5 * min(y1 - y0, b1 - b0):     # it begins where r ends, or further right
            return True
    return False


def controls(rows_by_page, pages, n_cut, n_nothing, rng, taken):
    """Artificial marks on transcribed rows that end well inside the page: [(page, row, kind, at)]."""
    cand = []
    for p in pages:
        fr, typed = frames(p), typed_rows(p, rows_by_page)
        ext, pw = wide(p)
        for r, (text, src) in sorted(typed.items()):
            if src != "expert" or (p, r) in taken or r not in fr or "¤" in text or "~~" in text or len(pieces(text)) < 4:
                continue
            x0, y0, x1, y1 = fr[r]
            if y1 - y0 > 190 or x1 > pw - 2 * M - 40 or x1 - x0 < 500 or beside(fr, r):
                continue
            end = ink_end(ext, fr[r])
            if end is None or end > pw - 2 * M - 20:
                continue
            cand.append((p, r, end, text.rstrip().endswith("$")))
    rng.shuffle(cand)
    out, used = [], set()

    def take(kind, n, want):
        for p, r, end, formula in cand:
            if len([o for o in out if o[2] == kind]) >= n:
                break
            if (p, r) in used or (want is not None and formula != want) or sum(o[0] == p for o in out) >= 2:
                continue
            at = end - rng.randint(35, 70) if kind == "cut" else end + rng.randint(30, 60)
            out.append((p, r, kind, at)); used.add((p, r))
    take("cut", n_cut - n_cut // 3, True)                        # two thirds end in a formula, a third in a word
    take("cut", n_cut, False)
    take("nothing", n_nothing, None)
    return out


def cmd_packet(a):
    import cv2
    rng = random.Random(a.seed)
    rows_by_page = load_rows()
    table = list(csv.DictReader(open(a.table, encoding="utf-8"), delimiter="\t"))
    label = {}
    if a.labels:
        label = {(r["name"], r["edge"]): r["label"] for r in csv.DictReader(open(a.labels, encoding="utf-8"), delimiter="\t")}
    items = []
    for r in table:
        if r["kind"] not in ("outer", "gutter") or not (int(r["crossing"]) > 0 or (a.at_end and int(r["at_end"]) > 0)) or r["box"] == "-":
            continue
        page = int(r["name"][1:]); fr = frames(page)
        row = row_at(tuple(map(int, r["box"].split(","))), fr)
        typed = typed_rows(page, rows_by_page)
        if row is None or row not in typed:
            items.append(dict(page=page, row=row, side=r["edge"], kind="edge", skipped="no typed row at the place", by_eye=label.get((r["name"], r["edge"]))))
            continue
        ext, pw = wide(page)
        items.append(dict(page=page, row=row, side=r["edge"], kind="edge", at=(pw if r["edge"] == "right" else 0), text=typed[row][0], source=typed[row][1],
                          edge_kind=r["kind"], by_eye=label.get((r["name"], r["edge"]))))
    taken = {(x["page"], x["row"]) for x in items}
    pages = sorted({x["page"] for x in items})
    for p, r, kind, at in controls(rows_by_page, pages, a.cuts, a.nothing, rng, taken):
        text = typed_rows(p, rows_by_page)[r][0]
        items.append(dict(page=p, row=r, side="right", kind=kind, at=at, text=text, source="expert"))
    use = [x for x in items if "skipped" not in x]
    rng.shuffle(use)
    names = a.readers.split(",")
    os.makedirs(a.dest, exist_ok=False)
    for n in names:
        os.makedirs(f"{a.dest}/{n}")
    md = ["# The rows", ""]
    for i, x in enumerate(sorted(use, key=lambda x: (x["page"], x["row"], x["side"])), 1):
        x["name"] = f"e{i:02d}"
    for x in use:
        ext, pw = wide(x["page"])
        pic = picture(ext, pw, frames(x["page"])[x["row"]], x["at"], x["side"])
        for n in names:
            cv2.imwrite(f"{a.dest}/{n}/{x['name']}.png", cv2.cvtColor(pic, cv2.COLOR_RGB2BGR))
        x["shown"] = shown(x["text"], x["side"])
        where = "the row's end is beyond the red mark, at the right" if x["side"] == "right" else "the row's beginning is beyond the red mark, at the left"
        md += [f"## {x['name']}", "", f"Picture `{x['name']}.png`; {where}.", "", "The row as typed, without the part held back:", "", f"    {x['shown']}", ""]
    for n in names:
        open(f"{a.dest}/{n}/rows.md", "w", encoding="utf-8").write("\n".join(md) + "\n")
        shutil.copy(f"{HERE}/config/edge_pass.md", f"{a.dest}/{n}/TASK.md")
        for fn in ("notation.md", "notation_1.png", "notation_2.png"):
            shutil.copy(f"{HERE}/config/notation/{fn}", f"{a.dest}/{n}/{fn}")
    json.dump(dict(seed=a.seed, table=a.table, items=items), open(f"{a.dest}/host-only.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    from collections import Counter
    c = Counter(x["kind"] for x in use)
    print(f"items {len(use)}: edges {c['edge']} (rows a transcriber typed {sum(x['kind'] == 'edge' and x['source'] == 'expert' for x in use)}, rows of the second pass "
          f"{sum(x['kind'] == 'edge' and x['source'] != 'expert' for x in use)}), hidden controls {c['cut']} with the mark before the end of the row and {c['nothing']} after it; "
          f"edges left out for want of a typed row: {len(items) - len(use)}; pages {len({x['page'] for x in use})}; readers {len(names)}")


def read_answers(path):
    out = {}
    if not os.path.exists(path):
        return out
    for line in open(path, encoding="utf-8"):
        c = line.rstrip("\n").split("\t")
        if len(c) >= 2 and re.fullmatch(r"e\d+", c[0].strip()):
            out[c[0].strip()] = dict(answer=c[1].strip(), belongs=(c[2].strip().lower() if len(c) > 2 else ""), certainty=int(re.sub(r"\D", "", c[3]) or 0) if len(c) > 3 else 0,
                                     note=c[4].strip() if len(c) > 4 else "")
    return out


def cls(ans):
    """The class of an answer: nothing | cannot read | shorthand | typed."""
    w = ans.strip().strip("`").lower().rstrip(".")
    return w if w in ("nothing", "cannot read", "shorthand") else "typed"


def judge(x, ans):
    """A control: right or wrong.  An edge: how the answer stands to the typed row."""
    c = cls(ans["answer"])
    if x["kind"] == "nothing":
        return c == "nothing"
    if x["kind"] == "cut":
        if x["text"].rstrip().endswith("$"):
            return c == "typed" and ends_with(x["text"], ans["answer"], x["side"])
        return c == "shorthand" or (c == "typed" and ends_with(x["text"], ans["answer"], x["side"]))
    if c != "typed":
        return c
    return "the row's end as typed" if ends_with(x["text"], ans["answer"], x["side"]) else "not the row's end as typed"


def read_overrules(path):
    """{item: (verdict, reason)} from the host's table of controls judged by eye: `right` (the program's judgement
    is overruled for every reader who gave the answer named), `built wrongly` (the typed row and the ink line the
    mark stands on do not agree: the control measures nothing and is counted apart)."""
    out = {}
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            f = line.rstrip("\n").split("\t")
            if len(f) >= 4 and f[0] != "item":
                out[f[0]] = (f[1], f[2], f[3])
    return out


def cmd_score(a):
    from collections import Counter
    host = json.load(open(f"{a.dest}/host-only.json", encoding="utf-8"))
    items = [x for x in host["items"] if "name" in x]
    over = read_overrules(f"{a.dest}/overrules.tsv")
    readers = sorted(d for d in os.listdir(a.dest) if os.path.isdir(f"{a.dest}/{d}") and os.path.exists(f"{a.dest}/{d}/answers.tsv"))
    A = {n: read_answers(f"{a.dest}/{n}/answers.tsv") for n in readers}
    res = dict(readers={}, edges={})
    for n in readers:
        got = {x["name"]: judge(x, A[n][x["name"]]) for x in items if x["name"] in A[n]}
        cut = [x for x in items if x["kind"] == "cut"]; no = [x for x in items if x["kind"] == "nothing"]
        f = [x for x in cut if x["text"].rstrip().endswith("$")]
        res["readers"][n] = dict(model=MODELS.get(n, n), answered=len(got), of=len(items),
                                 cut_right=sum(got.get(x["name"]) is True for x in cut), cut=len(cut),
                                 cut_formula_right=sum(got.get(x["name"]) is True for x in f), cut_formula=len(f),
                                 nothing_right=sum(got.get(x["name"]) is True for x in no), nothing=len(no),
                                 edges=dict(Counter(str(got[x["name"]]) for x in items if x["kind"] == "edge" and x["name"] in got)),
                                 edges_by_source={s: dict(Counter(str(got[x["name"]]) for x in items if x["kind"] == "edge" and x["source"] == s and x["name"] in got))
                                                  for s in ("expert", "second pass")},
                                 belongs=dict(Counter(A[n][x["name"]]["belongs"] for x in items if x["kind"] == "edge" and x["name"] in A[n])))
        if over:
            ok = lambda x: got.get(x["name"]) is True or (over.get(x["name"], ("",))[0] == "right" and A[n][x["name"]]["answer"].strip() == over[x["name"]][1])
            sound = lambda xs: [x for x in xs if over.get(x["name"], ("",))[0] != "built wrongly"]
            res["readers"][n]["by_eye"] = dict(cut_right=sum(ok(x) for x in cut), cut=len(cut), nothing_right=sum(ok(x) for x in no), nothing=len(no),
                                               sound_cut_right=sum(ok(x) for x in sound(cut)), sound_cut=len(sound(cut)),
                                               sound_nothing_right=sum(ok(x) for x in sound(no)), sound_nothing=len(sound(no)),
                                               built_wrongly_same_answer_as_named=sum(A[n][x["name"]]["answer"].strip() == over[x["name"]][1] for x in cut + no if over.get(x["name"], ("",))[0] == "built wrongly"))
        print(n, json.dumps(res["readers"][n], ensure_ascii=False))
    if len(readers) >= 2:
        r1, r2 = readers[:2]
        both = [x for x in items if x["kind"] == "edge" and x["name"] in A[r1] and x["name"] in A[r2]]
        same = lambda x: (cls(A[r1][x["name"]]["answer"]) == cls(A[r2][x["name"]]["answer"]) and
                          (cls(A[r1][x["name"]]["answer"]) != "typed" or signs(A[r1][x["name"]]["answer"]) == signs(A[r2][x["name"]]["answer"])))
        agree = [x for x in both if same(x)]
        kinds = Counter(str(judge(x, A[r1][x["name"]])) for x in agree)
        ja = {x["name"]: (str(judge(x, A[r1][x["name"]])), str(judge(x, A[r2][x["name"]]))) for x in both}
        end = "the row's end as typed"
        side = {}
        for sd in ("right", "left"):
            xs = [x for x in both if x["side"] == sd]
            typed2 = [x for x in xs if cls(A[r1][x["name"]]["answer"]) == "typed" and cls(A[r2][x["name"]]["answer"]) == "typed"]
            side[sd] = dict(asked=len(xs), both_typed=len(typed2), both_the_rows_end_as_typed=sum(ja[x["name"]] == (end, end) for x in typed2),
                            of_them_by_source={s: sum(ja[x["name"]] == (end, end) and x["source"] == s for x in typed2) for s in ("expert", "second pass")},
                            both_typed_the_same_and_not_the_rows_end=sorted(f"p{x['page']:03d} l{x['row']:02d}" for x in typed2 if same(x) and ja[x["name"]][0] != end),
                            whose_alike=sum(A[r1][x["name"]]["belongs"] == A[r2][x["name"]]["belongs"] for x in xs),
                            whose={k: sum(A[r1][x["name"]]["belongs"] == k and A[r2][x["name"]]["belongs"] == k for x in xs) for k in ("row", "other row", "facing page", "number", "other sheet")})
        res["edges_by_side"] = side
        print("by side", json.dumps(side, ensure_ascii=False))
        res["edges"] = dict(asked=len(both), both_alike=len(agree), alike_by_outcome=dict(kinds),
                            alike_by_eye={k: sum(1 for x in agree if x.get("by_eye") == k) for k in sorted({x.get("by_eye") or "-" for x in both})},
                            by_eye_number_called_so={n: sum(1 for x in both if x.get("by_eye") == "number" and "number" in A[n][x["name"]]["belongs"]) for n in (r1, r2)},
                            by_eye_number=sum(1 for x in both if x.get("by_eye") == "number"))
        print("edges", json.dumps(res["edges"], ensure_ascii=False))
    json.dump(res, open(f"{a.dest}/score.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    if a.show:
        for x in sorted(items, key=lambda x: x["name"]):
            print(x["name"], f"p{x['page']:03d} l{x['row']:02d}", x["side"], x["kind"], x.get("source"), x.get("by_eye") or "", "| held back:", held(x["text"], x["side"])[-70:],
                  "|", " || ".join(f"{n}: {A[n][x['name']]['answer']} [{A[n][x['name']]['belongs']}, {A[n][x['name']]['certainty']}] -> {judge(x, A[n][x['name']])}" for n in readers if x["name"] in A[n]))


def cmd_publish(a):
    """The round without its pictures: what was asked, the answers, the host's readings of the controls, the score."""
    import shutil
    os.makedirs(a.out, exist_ok=True)
    host = json.load(open(f"{a.dest}/host-only.json", encoding="utf-8"))
    with open(f"{a.out}/items.tsv", "w", encoding="utf-8") as f:
        f.write("item\tpage\trow\tside\tkind\tsource\tedge\tby_eye\tmark_x\ttyped_row\n")
        for x in host["items"]:
            f.write("\t".join(str(v) for v in (x.get("name", "-"), x["page"], x["row"], x["side"], x["kind"], x.get("source", "-"), x.get("edge_kind", "-"),
                                               x.get("by_eye") or "-", x.get("at", "-"), x.get("text") or x.get("skipped", "-"))) + "\n")
    n = 0
    for d in sorted(os.listdir(a.dest)):
        if os.path.exists(f"{a.dest}/{d}/answers.tsv"):
            os.makedirs(f"{a.out}/{d}", exist_ok=True)
            shutil.copy(f"{a.dest}/{d}/answers.tsv", f"{a.out}/{d}/answers.tsv"); n += 1
            if n == 1:
                shutil.copy(f"{a.dest}/{d}/rows.md", f"{a.out}/rows.md")
    for name in ("score.json", "overrules.tsv"):
        if os.path.exists(f"{a.dest}/{name}"):
            shutil.copy(f"{a.dest}/{name}", f"{a.out}/{name}")
    print(f"{a.out}: {len(host['items'])} items, answers of {n} readers; no pictures")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("packet"); p.add_argument("dest"); p.add_argument("--table", required=True); p.add_argument("--labels")
    p.add_argument("--cuts", type=int, default=12); p.add_argument("--nothing", type=int, default=6); p.add_argument("--seed", type=int, default=89)
    p.add_argument("--readers", default="opus,sonnet"); p.add_argument("--at-end", action="store_true"); p.set_defaults(f=cmd_packet)
    p = sub.add_parser("score"); p.add_argument("dest"); p.add_argument("--show", action="store_true"); p.set_defaults(f=cmd_score)
    p = sub.add_parser("publish"); p.add_argument("dest"); p.add_argument("out"); p.set_defaults(f=cmd_publish)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
