#!/usr/bin/env python
"""Are the confidence marks of a reading honest on the 1927 notebook, and does a re-measurement help?

    python scripts/ms1927/confidence.py --fit RUN SUB LO-HI --test RUN SUB LO-HI [--apply RUN SUB PAGES] [--json OUT]

For every counted block (as in scripts/score1927.py: 30 words or more, its page found) the reference is
aligned as an infix against the reading of its pages in reading order, and the alignment path is kept.
A word of the reading inside the window is RIGHT if the path matches it with the reference word, WRONG if
it stands for another word or is extra.  Words of the reading before and after the window are not judged;
reference words the reading lacks carry no mark and are counted apart.  Extra words include struck text
and ink the editors left out, so the count errs against the reading, as the score does.

Each judged word has the probability the page reports print for it (`edition.machine.words_of`), so the
script can say how often the words of a confidence class are right.  `--fit` estimates two numbers,
p' = sigmoid(a * logit(p) + b), by maximum likelihood on one set of blocks; `--test` shows the marks
before and after on another set; `--apply` prints what the fit predicts for pages without a transcription
(positions in RUN/pages.json).

This is a scoring tool: it opens data/ms1927/reference.json.  Nothing that reads the photographs may use
its output for the blocks it was fitted or tested on.
"""
from __future__ import annotations

import argparse, json, math, os, sys

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(HERE, "src"))
sys.path.insert(0, os.path.join(HERE, "scripts"))
sys.path.insert(0, HERE)

CLASSES = (("H", 0.9), ("M", 0.6), ("L", 0.3), ("U", -1.0))


def cls_of(p: float) -> str:
    return next(c for c, lo in CLASSES if p >= lo)


_BASE = {}


def base_marks(run: str, sub: str, name: str, cal):
    """{row: [p of each whitespace token of the row's text] or None} of a page that the layout step has not
    rearranged: the marks the page report prints."""
    import score1927
    from edition import machine
    key = (run, sub, name)
    if key not in _BASE:
        rows, path = {}, f"{run}/{sub}/{name}.json"
        for l in (json.load(open(path, encoding="utf-8"))["lines"] if os.path.exists(path) else []):
            toks, c = score1927.row_text(l).split(), l.get("corrected")
            ws = machine.words_of(l, cal) if (c and c.get("words")) or (not c and l.get("nbest")) else []
            rows[l["line"]] = [w["p"] for w in ws] if [w["tok"] for w in ws] == toks else None
        _BASE[key] = rows
    return _BASE[key]


def page_marked(run: str, sub: str, name: str, cal):
    """[(word as scored, p, (page, row, position) it was read at)] of a page in reading order, or None when the
    file is missing.  In a reading that
    the layout step rearranged (SUB_layout_*) every word is traced to the row and position it was read at
    (`layout_sources`) and takes the mark it has there.  A word whose mark cannot be found has p None."""
    import score1927
    path = f"{run}/{sub}/{name}.json"
    if not os.path.exists(path):
        return None
    base = sub.split("_layout_")[0]
    out = []
    for l in json.load(open(path, encoding="utf-8"))["lines"]:
        toks = score1927.row_text(l).split()
        src = l.get("layout_sources") if base != sub else None
        if src is None or len(src) != len(toks):
            src = [(name, l["line"], k) for k in range(1, len(toks) + 1)] if base == sub else [None] * len(toks)
        for tok, where in zip(toks, src):
            p = None
            if where is not None:
                marks = base_marks(run, base, where[0], cal).get(where[1])
                if marks is not None and 0 < where[2] <= len(marks):
                    p = marks[where[2] - 1]
            out += [(x, p, where) for x in score1927.words(tok)]
    return out


class _Extra(int):
    """False for every count, and recognisable as a word that stands for no reference word."""
    def __repr__(self):
        return "EXTRA"


EXTRA = _Extra(0)


def path_of(ref, hyp):
    """Infix alignment with its path: (errors, start, end, verdict per hyp word in [start, end), missing).
    verdict True = matched, False = wrong; a wrong word is `EXTRA` (an object equal to False) when it stands
    for no reference word at all, plain False when it stands in the place of one; missing = reference words
    with no hyp word.
    Among the alignments with the fewest errors the one with the most matched words is taken, so that a word
    which is there is not called wrong because a neighbour could be read as its substitute."""
    n, m = len(ref), len(hyp)
    D, M = [[0] * (m + 1)], [[0] * (m + 1)]
    for i in range(1, n + 1):
        pd, pm, r = D[-1], M[-1], ref[i - 1]
        cd, cm = [i] + [0] * m, [0] * (m + 1)
        for j in range(1, m + 1):
            eq = r == hyp[j - 1]
            cd[j], cm[j] = min((pd[j - 1] + (not eq), -(pm[j - 1] + eq)), (pd[j] + 1, -pm[j]), (cd[j - 1] + 1, -cm[j - 1]))
            cm[j] = -cm[j]
        D.append(cd); M.append(cm)
    e = min(D[n])
    j = end = max((k for k in range(m + 1) if D[n][k] == e), key=lambda k: M[n][k])
    i, verdict, missing = n, {}, 0
    while i > 0:
        eq = j > 0 and ref[i - 1] == hyp[j - 1]
        if j > 0 and (D[i][j], M[i][j]) == (D[i - 1][j - 1] + (not eq), M[i - 1][j - 1] + eq):
            verdict[j - 1] = eq
            i, j = i - 1, j - 1
        elif j > 0 and (D[i][j], M[i][j]) == (D[i][j - 1] + 1, M[i][j - 1]):
            verdict[j - 1] = EXTRA
            j -= 1
        else:
            missing += 1
            i -= 1
    return e, j, end, [verdict[k] for k in range(j, end)], missing


def judged(run: str, sub: str, blocks: str, cal, mapping_path=None, min_words=30, cuts=0, gap=15):
    """Judged words of the counted blocks: dict(words=[(p or None, right)], ref, errors, missing, blocks).
    With cuts > 0 a block may be cut into pieces that are searched one by one (score1927.pieces: blocks that
    are excerpts); the words of the reading between two pieces are not judged."""
    ref = json.load(open(f"{HERE}/data/ms1927/reference.json", encoding="utf-8"))
    import score1927
    mapping = json.load(open(mapping_path or f"{HERE}/annotations/ms1927/mapping.json"))
    mapping = mapping.get("pages", mapping)
    names = [m["name"] for m in json.load(open(f"{run}/pages.json"))]
    nums = [b["page"] for b in ref]
    lo, hi = map(int, blocks.split("-"))
    res = dict(words=[], where=[], ref=0, errors=0, missing=0, blocks=0, per_block=[])
    for k, b in enumerate(ref):
        if not lo <= b["page"] <= hi:
            continue
        r = score1927.words(b["text"])
        nxt = nums[k + 1] if k + 1 < len(nums) else b["page"] + 2
        pages = sorted((n for n in names if mapping.get(n) is not None and b["page"] <= mapping[n] < max(nxt, b["page"] + 1)),
                       key=lambda n: mapping[n])
        got = [page_marked(run, sub, n, cal) for n in pages]
        own = any(mapping.get(n) == b["page"] for n in pages)
        if len(r) < min_words or not own or any(g is None for g in got):
            continue
        hyp = [x for g in got for x in g]
        hw = [w for w, _, _ in hyp]
        cut = score1927.pieces(r, hw, cuts, gap)[1] if cuts else [(0, len(r), 0, len(hw), None)]
        e, missing, ws, where = 0, 0, [], []
        for i0, i1, j0, j1, _ in cut:                           # one window: the whole block against all its pages
            pe, s, t, verdict, pm = path_of(r[i0:i1], hw[j0:j1])
            ws += [(hyp[j0 + s + i][1], v) for i, v in enumerate(verdict)]
            where += [hyp[j0 + s + i][2] for i in range(len(verdict))]
            e, missing = e + pe, missing + pm
        res["words"] += ws
        res["where"] += where
        res["ref"] += len(r); res["errors"] += e; res["missing"] += missing; res["blocks"] += 1
        res["per_block"].append(dict(block=b["page"], ref=len(r), errors=e, judged=len(ws), right=sum(bool(v) for _, v in ws), pieces=len(cut),
                                     extra=sum(v is EXTRA for _, v in ws), missing=missing,
                                     mean_p=sum(p for p, _ in ws if p is not None) / max(1, sum(p is not None for p, _ in ws))))
    return res


def fit_platt(pairs, iters=200):
    """a, b of p' = sigmoid(a * logit(p) + b) by Newton steps on the log-likelihood."""
    xs = [math.log(min(max(p, 1e-4), 1 - 1e-4) / (1 - min(max(p, 1e-4), 1 - 1e-4))) for p, _ in pairs]
    ys = [1.0 if v else 0.0 for _, v in pairs]
    a, b = 1.0, 0.0
    for _ in range(iters):
        ga = gb = haa = hab = hbb = 0.0
        for x, y in zip(xs, ys):
            q = 1 / (1 + math.exp(-(a * x + b)))
            ga += (y - q) * x; gb += y - q
            w = q * (1 - q)
            haa += w * x * x; hab += w * x; hbb += w
        det = haa * hbb - hab * hab
        if abs(det) < 1e-12:
            break
        da, db = (hbb * ga - hab * gb) / det, (haa * gb - hab * ga) / det
        a, b = a + da, b + db
        if abs(da) + abs(db) < 1e-9:
            break
    return a, b


def remap(p: float, ab) -> float:
    a, b = ab
    q = min(max(p, 1e-4), 1 - 1e-4)
    return 1 / (1 + math.exp(-(a * math.log(q / (1 - q)) + b)))


def table(label: str, pairs) -> dict:
    n = len(pairs)
    right = sum(bool(v) for _, v in pairs)
    extra = sum(v is EXTRA for _, v in pairs)
    mean = sum(p for p, _ in pairs) / max(n, 1)
    brier = sum((p - (1.0 if v else 0.0)) ** 2 for p, v in pairs) / max(n, 1)
    print(f"{label}: {n} marked words, right {right} = {100 * right / max(n, 1):.1f} %; mean p {mean:.3f} "
          f"(gap {100 * (mean - right / max(n, 1)):+.1f} points); Brier {brier:.4f}")
    print(f"    wrong {n - right}: {n - right - extra} in the place of another word, {extra} extra (no word of the transcription there); "
          f"without the extra words: right {100 * right / max(n - extra, 1):.1f} % of {n - extra}, "
          f"mean p {sum(p for p, v in pairs if v is not EXTRA) / max(n - extra, 1):.3f}")
    out = dict(words=n, right=right, extra=extra, mean_p=mean, brier=brier, classes={})
    for c, _ in CLASSES:
        sel = [(p, v) for p, v in pairs if cls_of(p) == c]
        if sel:
            r, x = sum(bool(v) for _, v in sel), sum(v is EXTRA for _, v in sel)
            print(f"    class {c}: {len(sel):5d} words ({100 * len(sel) / n:4.1f} %), mean p {sum(p for p, _ in sel) / len(sel):.3f}, right {r} = {100 * r / len(sel):.1f} %"
                  f"; extra {x}; without them right {100 * r / max(len(sel) - x, 1):.1f} %")
            out["classes"][c] = dict(words=len(sel), right=r, extra=x, mean_p=sum(p for p, _ in sel) / len(sel))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--fit", nargs=3, metavar=("RUN", "SUB", "BLOCKS"), required=True)
    ap.add_argument("--test", nargs=3, metavar=("RUN", "SUB", "BLOCKS"), action="append", default=[])
    ap.add_argument("--apply", nargs=3, metavar=("RUN", "SUB", "PAGES"), action="append", default=[])
    ap.add_argument("--json")
    ap.add_argument("--map", help="page mapping (default annotations/ms1927/mapping.json)")
    ap.add_argument("--cuts", type=int, default=0, help="blocks that are excerpts: cut a block in up to this many places (scripts/score1927.py)")
    ap.add_argument("--gap", type=int, default=15)
    a = ap.parse_args()
    from edition import machine
    import pipeline
    cal = machine.calibration(pipeline.defaults()["calibration"])
    if cal.get("missing"):
        raise SystemExit("no calibration file")
    out = dict(cuts=a.cuts, gap=a.gap)

    def take(spec, label):
        res = judged(spec[0], spec[1], spec[2], cal, mapping_path=a.map, cuts=a.cuts, gap=a.gap)
        unmarked = [v for p, v in res["words"] if p is None]
        pairs = [(p, v) for p, v in res["words"] if p is not None]
        print(f"\n== {label}: {spec[0]} {spec[1]} blocks {spec[2]}: {res['blocks']} blocks, {res['ref']} reference words, "
              f"{res['errors']} errors = {100 * res['errors'] / max(res['ref'], 1):.1f} %; reading words judged {len(res['words'])}, "
              f"reference words the reading lacks {res['missing']}; words without a mark {len(unmarked)}")
        return res, pairs

    res, fit_pairs = take(a.fit, "fit set")
    out["fit"] = dict(spec=a.fit, before=table("as printed", fit_pairs), per_block=res["per_block"])
    ab = fit_platt(fit_pairs)
    print(f"fit: p' = sigmoid({ab[0]:.3f} * logit(p) + {ab[1]:+.3f})")
    out["fit"]["a"], out["fit"]["b"] = ab
    out["fit"]["after"] = table("re-measured (same set)", [(remap(p, ab), v) for p, v in fit_pairs])
    out["tests"] = []
    for spec in a.test:
        res, pairs = take(spec, "test set")
        t = dict(spec=spec, per_block=res["per_block"], before=table("as printed", pairs))
        t["after"] = table("re-measured with the fit", [(remap(p, ab), v) for p, v in pairs])
        for b in res["per_block"]:
            print(f"    block {b['block']:3d}: {b['ref']:4d} reference words, {b['errors']:3d} errors = {100 * b['errors'] / b['ref']:4.1f} %; of {b['judged']} words read "
                  f"{b['right']} right = {100 * b['right'] / max(b['judged'], 1):4.1f} %, mean p {b['mean_p']:.3f}; extra {b['extra']}, lacking {b['missing']}")
        out["tests"].append(t)
    for run, sub, pages in a.apply:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import indicators
        man = json.load(open(f"{run}/pages.json"))
        ps = []
        for k in indicators.page_list(pages):
            got = page_marked(run, sub, man[k - 1]["name"], cal)
            ps += [p for _, p, _ in (got or []) if p is not None]
        qs = [remap(p, ab) for p in ps]
        n = max(len(ps), 1)
        print(f"\n== applied: {run} {sub} pages {pages}: {len(ps)} marked words; mean p {sum(ps) / n:.3f} -> {sum(qs) / n:.3f}; "
              f"wrong words predicted among those read {len(ps) - sum(ps):.0f} = {100 * (1 - sum(ps) / n):.1f} % -> {len(qs) - sum(qs):.0f} = {100 * (1 - sum(qs) / n):.1f} %; "
              "classes after: " + " ".join(f"{c} {100 * sum(1 for q in qs if cls_of(q) == c) / n:.1f}" for c, _ in CLASSES))
        out.setdefault("applied", []).append(dict(run=run, sub=sub, pages=pages, words=len(ps), mean_p=sum(ps) / n, mean_p_after=sum(qs) / n))
    if a.json:
        json.dump(out, open(a.json, "w"), indent=1)


if __name__ == "__main__":
    main()
