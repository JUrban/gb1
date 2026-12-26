#!/usr/bin/env python
"""The gallery vocabulary as an attribute of a word's probability (plan W7, notes/NOTEBOOK.md, 26 Dec 2026).

A word of the chain's final reading whose spelling occurs nowhere in the transcription that the image reader's
gallery was cut from is a word the readers constructed: no labelled outline of it was seen.  Such words are right
less often than words that have an outline.  This script adds that attribute ("kind") to the table that turns a
word's origin (look_again.marks2: category) into the probability that it is right.

    newwords.py fit [--out config/look_again_calibration_kind.json]
        folds 0-2: the table category x kind; leave-one-fold-out comparison with the table by category alone
    newwords.py confirm
        pages that are in no fold of the fit and were read blind by the same chain (data/readings_blind_a1,
        data/correct/a1_blind): both tables against the reference, counts in aggregate only
    newwords.py sensitivity
        the same test with page 89 out of the fit, with a stricter fit vocabulary, on ten, nine and six pages

kind: new (spelling not in the vocabulary), once (one occurrence), known (two or more); formula marks, numbers and
single letters are "other" and keep the probability of their category.
"""
import argparse, collections, json, math, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src")); sys.path.insert(0, os.path.join(ROOT, "scripts"))

TEXT = f"{ROOT}/data/lm/bernays_2930.jsonl"          # the transcription as running text, one record per page (or run of pages)
TEST = [25, 45, 64, 85, 91, 113]
DEV = [30, 53, 89, 118]
FORMULA = "¤"
PUNCT = ".,;:!?()[]„“\"'»«-"
WEIGHT = 8.0                                         # prior weight of the category's own value in a cell


def norm(w):
    return w.lower().strip(PUNCT)


def vocabulary(without=()):
    """Counter of the spellings of the transcription outside the pages `without` (a record that covers several
    pages is left out when any of them is)."""
    without, v = set(without), collections.Counter()
    for line in open(TEXT, encoding="utf-8"):
        r = json.loads(line)
        if not set(r["pages"]) & without:
            v.update(x for x in (norm(w) for w in r["text"].split()) if x)
    return v


def kind(tok, vocab):
    w = norm(tok)
    if FORMULA in tok or not w or w.isdigit() or len(w) < 2:
        return "other"
    n = vocab.get(w, 0)
    return "new" if n == 0 else "once" if n == 1 else "known"


def tokens(lines, stage1, stage2, vocab):
    """[(category, kind, right, page)] of the final reading of the scored lines (as look_again.fold_marks2)."""
    from look_again import load_answers, marks2
    from correct import pairs
    from htr.charset import normalize
    a1, _ = load_answers(stage1)
    a2, _ = load_answers(stage2)
    clean = lambda t: " ".join(normalize(t).split())
    rows = []
    for key, r in sorted(lines.items()):
        k2 = (key[0], int(key[1]))
        first = (r.get("lm_text") or "").split()
        cf = r.get("confusion") or []
        conf = [c[1] for c in cf] if len(cf) == len(first) else None
        v1, v2 = a1.get(k2) or {}, a2.get(k2)
        now = clean(v1.get("strict") or " ".join(first)).split()
        decl = [(normalize(str(c.get("to") or "")).split(), c.get("kind") or "?", c.get("sure")) for c in v1.get("changes") or []]
        fin = clean(v2["final"]).split() if v2 and (v2.get("final") or "").strip() else None
        ref = r["text"].split()
        out = fin if fin is not None else now
        o2r = {j: i for i, j in pairs(ref, out) if j is not None}
        for j, (tok, cat) in enumerate(marks2(first, conf, now, decl, fin, (v2 or {}).get("checks"))):
            i = o2r.get(j)
            rows.append((cat, kind(tok, vocab), i is not None and ref[i] == tok, key[0]))
    return rows


def table(rows):
    """The two tables from tokens: by category alone (as look_again.calibrate) and by category x kind."""
    t = collections.defaultdict(lambda: [0, 0]); c = collections.defaultdict(lambda: [0, 0])
    for cat, kd, ok, _ in rows:
        t[cat][0] += 1; t[cat][1] += ok
        c[(cat, kd)][0] += 1; c[(cat, kd)][1] += ok
    g = collections.defaultdict(lambda: [0, 0])
    for cat, (n, r) in t.items():
        g[cat.split()[0]][0] += n; g[cat.split()[0]][1] += r
    allp = sum(v[1] for v in t.values()) / max(sum(v[0] for v in t.values()), 1)
    G = {k: (gr + 4 * allp) / (gn + 4) for k, (gn, gr) in g.items()}
    P = {cat: (r + 8 * G[cat.split()[0]]) / (n + 8) for cat, (n, r) in t.items()}
    C = {(cat, kd): (r + WEIGHT * P[cat]) / (n + WEIGHT) for (cat, kd), (n, r) in c.items() if kd != "other"}
    return dict(t=t, c=c, G=G, P=P, C=C, allp=allp)


def p_cat(T, cat):
    return T["P"].get(cat, T["G"].get(cat.split()[0], T["allp"]))


def p_kind(T, cat, kd):
    return T["C"].get((cat, kd), p_cat(T, cat))


def kind_p(cal, cat, kd):
    """Probability from a stored table (config/look_again_calibration_kind.json)."""
    c = cal["cells"].get(f"{cat} || {kd}")
    if c:
        return float(c["p"])
    c = cal["categories"].get(cat)
    return float(c["p"] if c else cal["kinds"].get(cat.split()[0], cal["overall"]))


def caught(ps, oks, share):
    """Errors among the `share` least sure tokens; tokens of equal probability count in proportion."""
    n = share * len(ps); groups = collections.defaultdict(lambda: [0, 0])
    for p, ok in zip(ps, oks):
        groups[round(p, 6)][0] += 1; groups[round(p, 6)][1] += (not ok)
    got = 0.0
    for p in sorted(groups):
        m, e = groups[p]
        take = min(m, n)
        got += e * take / m; n -= take
        if n <= 0:
            break
    return got


def measures(ps, oks):
    eps = 1e-6
    ll = -sum(math.log(min(max(p, eps), 1 - eps)) if ok else math.log(min(max(1 - p, eps), 1 - eps)) for p, ok in zip(ps, oks)) / len(ps)
    br = sum((p - ok) ** 2 for p, ok in zip(ps, oks)) / len(ps)
    return ll, br


def report(name, rows, pa, pb):
    """Both tables on `rows` (pa: probabilities by category alone, pb: with kind): scores, errors among the least
    sure, the split of the present class M, the classes under the new printing rule."""
    oks = [ok for _, _, ok, _ in rows]
    la, ba = measures(pa, oks); lb, bb = measures(pb, oks)
    err = len(oks) - sum(oks)
    print(f"{name}: {len(rows)} tokens, {err} not as the reference ({100 * err / len(rows):.2f} %)")
    print(f"   log loss   category alone {la:.4f}   with kind {lb:.4f}   ({'lower' if lb < la else 'not lower'} with kind)")
    print(f"   Brier      category alone {ba:.4f}   with kind {bb:.4f}")
    for s in (0.10, 0.15, 0.20):
        print(f"   errors among the {int(100 * s)} % least sure: category alone {caught(pa, oks, s):6.1f}   with kind {caught(pb, oks, s):6.1f}   of {err}")
    cls = lambda p: "H" if p >= 0.90 else "M" if p >= 0.60 else "L" if p >= 0.30 else "U"
    for c in "HML":
        for kd, sel in (("new", ("new",)), ("once or known", ("once", "known")), ("other", ("other",))):
            s = [ok for (cat, k, ok, _), p in zip(rows, pa) if cls(p) == c and k in sel]
            if s:
                print(f"   present class {c}, {kd:14s}: {len(s):5d} tokens, {sum(s):5d} right = {100 * sum(s) / len(s):5.1f} %")
    m_new = [ok for (cat, k, ok, _), p in zip(rows, pa) if cls(p) == "M" and k == "new"]
    m_kn = [ok for (cat, k, ok, _), p in zip(rows, pa) if cls(p) == "M" and k in ("once", "known")]
    gap = 100 * (sum(m_kn) / len(m_kn) - sum(m_new) / len(m_new)) if m_new and m_kn else float("nan")
    print(f"   class M, known minus new: {gap:.1f} points")
    print("   printing rule with kind (plain from 0.80, raised question mark from 0.60, [Wort?] below):")
    for lab, lo, hi in (("plain", 0.80, 2), ("raised question mark", 0.60, 0.80), ("[Wort?]", -1, 0.60)):
        for nm, ps in (("category alone", pa), ("with kind", pb)):
            s = [ok for ok, p in zip(oks, ps) if lo <= p < hi]
            if s:
                print(f"      {lab:21s} {nm:14s}: {len(s):5d} tokens, {len(s) - sum(s):4d} not as the reference = {100 * (len(s) - sum(s)) / len(s):5.1f} %")
    return dict(tokens=len(rows), errors=err, logloss=[la, lb], brier=[ba, bb], gap_M=gap)


def fold_rows(folds, drop=(), strict=False):
    """Tokens of the fit folds.  drop: pages left out of the fit; strict: the vocabulary of a fold also leaves out the
    development pages (so that no page of the later test is in any fit vocabulary)."""
    import cv
    L = cv.arm_lines("a1_lmb"); F = cv.load_folds()["folds"]
    data = {}
    for k in folds:
        vocab = vocabulary(without=list(F[k]["pages"]) + TEST + (DEV if strict else []))
        rows = tokens(L[k][1], [f"{ROOT}/data/correct/a1_lmb/text_v1_opus/f{k}"], [f"{ROOT}/data/correct/a1_lmb/look_v1_opus/f{k}"], vocab)
        data[k] = [r for r in rows if r[3] not in drop]
    return data


def sensitivity(a):
    """The adviser's checks (advice/adviser/55-vocabulary): the fit without page 89, the stricter fit vocabulary, and
    the test on all ten pages, on the nine outside the fit and on the six reserved pages; one line each."""
    from htr.paired import lines_of
    import cv
    folds = [0, 1, 2]
    vocab = vocabulary(without=TEST + DEV)
    s1, s2 = [f"{ROOT}/data/correct/a1_blind/text_v1_opus"], [f"{ROOT}/data/correct/a1_blind/look_v1_opus"]
    sets = [("ten pages", TEST + DEV), ("nine pages (no 89)", [p for p in TEST + DEV if p != 89]), ("six reserved pages", TEST)]
    ev = {name: tokens(lines_of(f"{ROOT}/data/readings_blind_a1", sorted(pages)), s1, s2, vocab) for name, pages in sets}
    cls = lambda p: "H" if p >= 0.90 else "M" if p >= 0.60 else "L" if p >= 0.30 else "U"
    print(f"{'fit':58s} {'test':20s} {'tokens':>6s} {'log loss alone':>15s} {'with kind':>10s} {'difference':>11s} {'M new':>12s} {'M not new':>12s} {'gap':>6s}")
    for fit_name, drop, strict in (("folds 0-2 as run", (), False), ("folds 0-2 without page 89", (89,), False),
                                   ("folds 0-2, fit vocabulary also without the dev pages", (), True),
                                   ("folds 0-2 without page 89, stricter fit vocabulary", (89,), True)):
        data = fold_rows(folds, drop, strict)
        T = table([r for k in folds for r in data[k]])
        for name, _ in sets:
            rows = ev[name]; oks = [ok for _, _, ok, _ in rows]
            pa = [p_cat(T, c) for c, _, _, _ in rows]; pb = [p_kind(T, c, kd) for c, kd, _, _ in rows]
            la, lb = measures(pa, oks)[0], measures(pb, oks)[0]
            mn = [ok for (c, kd, ok, _), p in zip(rows, pa) if cls(p) == "M" and kd == "new"]
            mk = [ok for (c, kd, ok, _), p in zip(rows, pa) if cls(p) == "M" and kd in ("once", "known")]
            print(f"{fit_name:58s} {name:20s} {len(rows):6d} {la:15.4f} {lb:10.4f} {lb - la:+11.4f} {sum(mn):5d}/{len(mn):<5d} {sum(mk):6d}/{len(mk):<5d} {100 * (sum(mk) / len(mk) - sum(mn) / len(mn)):6.1f}")


def fit(a):
    folds = [int(x) for x in a.folds.split(",")]
    data = fold_rows(folds)
    T = table([r for k in folds for r in data[k]])
    print(f"{'category':22s} {'kind':6s} {'tokens':>7s} {'right':>8s} {'cell':>7s}   (category alone)")
    for (cat, kd) in sorted(T["c"]):
        n, r = T["c"][(cat, kd)]
        if kd != "other" and n >= 10:
            print(f"{cat:22s} {kd:6s} {n:7d} {100 * r / n:7.1f}% {100 * T['C'][(cat, kd)]:6.1f}%   ({100 * T['P'][cat]:.1f}%)")
    rows, pa, pb = [], [], []
    for k in folds:                                   # every fold scored with tables that have not seen it
        Tk = table([r for j in folds if j != k for r in data[j]])
        for cat, kd, ok, pg in data[k]:
            rows.append((cat, kd, ok, pg)); pa.append(p_cat(Tk, cat)); pb.append(p_kind(Tk, cat, kd))
    report("leave one fold out, folds " + a.folds, rows, pa, pb)
    if a.out:
        json.dump(dict(note="Probability that a word is right after the image pass, by where it comes from (look_again.marks2) and by whether its "
                            "spelling occurs in the transcription the reader's gallery was cut from: new (nowhere), once, known (twice or more); "
                            "scripts/newwords.py fit.  A cell is smoothed towards its category with weight 8; formula marks, numbers and single "
                            "letters keep the category's value.  Fitted on fold readings of arm a1_lmb, folds " + a.folds + ", Opus text pass and Opus image pass.",
                       arm="a1_lmb", folds=folds, tokens=sum(v[0] for v in T["t"].values()), overall=T["allp"],
                       categories={c: dict(n=T["t"][c][0], right=T["t"][c][1], p=round(T["P"][c], 4)) for c in sorted(T["t"])},
                       kinds={c: round(v, 4) for c, v in sorted(T["G"].items())},
                       cells={f"{c} || {kd}": dict(n=T["c"][(c, kd)][0], right=T["c"][(c, kd)][1], p=round(T["C"][(c, kd)], 4)) for (c, kd) in sorted(T["C"])}),
                  open(a.out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        print("written", a.out)


def confirm(a):
    from htr.paired import lines_of
    folds = [0, 1, 2]
    data = fold_rows(folds)
    T = table([r for k in folds for r in data[k]])
    import cv
    in_fit = {p for k in folds for p in cv.load_folds()["folds"][k]["pages"]}
    vocab = vocabulary(without=TEST + DEV)           # the gallery of that run: no development or test page
    s1, s2 = [f"{ROOT}/data/correct/a1_blind/text_v1_opus"], [f"{ROOT}/data/correct/a1_blind/look_v1_opus"]
    sets = [("pages in no fold of the fit: " + ", ".join(str(p) for p in sorted(set(TEST + DEV) - in_fit)), sorted(set(TEST + DEV) - in_fit)),
            ("  of which the six test pages", TEST),
            ("  of which development pages outside the fit", sorted(set(DEV) - in_fit)),
            ("apart: development pages that are in a fold of the fit: " + ", ".join(str(p) for p in sorted(set(DEV) & in_fit)), sorted(set(DEV) & in_fit))]
    res = {}
    for name, pages in sets:
        if pages:
            rows = tokens(lines_of(f"{ROOT}/data/readings_blind_a1", pages), s1, s2, vocab)
            res[name.strip()] = report(name, rows, [p_cat(T, c) for c, _, _, _ in rows], [p_kind(T, c, kd) for c, kd, _, _ in rows])
            k = collections.Counter(kd for _, kd, _, _ in rows); r = collections.Counter(kd for _, kd, ok, _ in rows if ok)
            print("   by kind: " + "; ".join(f"{kd} {k[kd]} tokens, {r[kd]} right = {100 * r[kd] / k[kd]:.1f} %" for kd in ("new", "once", "known", "other") if k[kd]))
    if a.out:
        json.dump(res, open(a.out, "w"), indent=1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("fit"); s.add_argument("--folds", default="0,1,2"); s.add_argument("--out"); s.set_defaults(f=fit)
    s = sub.add_parser("confirm"); s.add_argument("--out"); s.set_defaults(f=confirm)
    s = sub.add_parser("sensitivity"); s.set_defaults(f=sensitivity)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
