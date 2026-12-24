"""Calibrate the per-word confidence of machine readings on held-out pages.

Input: reading files of pages that the recogniser was not trained on
(`read_pages.py --blind`, so that no transcription is used as context).

Two signals are available for every word of a reading:

  posterior   share of the n-best probability mass (optical model + lexicon + language model);
              over-confident as it stands, because the n-best list is short and its entries
              are correlated;
  support     optical support without any language model: the probability of the word among
              all words of the candidate vocabulary, on the frames of its position
              (src/htr/evidence.py); 0 for a word outside that vocabulary.

Methods (chosen by leave-one-page-out cross-validation on the fitting pages):

  raw        the posterior as it is
  isotonic   temperature on the n-best scores + isotonic regression (pool adjacent violators)
  logistic   logistic regression on logit(tempered posterior), log support, "is in the
             candidate vocabulary", "is a word" (not a formula placeholder or punctuation),
             log(1 + number of occurrences of the word in the lines the recogniser was trained on),
             "the raw reading without lexicon has the same token"

A word of the reading counts as correct if the word-level edit alignment with the
reference line maps it onto an identical reference token.

  python src/htr/calibrate.py --readings data/readings_blind --fit dev --test test --out models/lm/calibration.json
  python src/htr/calibrate.py --readings data/readings_blind --fit dev,test --out models/lm/calibration.json   # final refit
"""
from __future__ import annotations

import argparse, difflib, json, os, sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from htr.data import DEV_PAGES, TEST_PAGES  # noqa: E402
from htr.decode import confusion  # noqa: E402

CLASSES = (("H", 0.90), ("M", 0.60), ("L", 0.30), ("U", 0.0))
TEMPS = (1, 2, 3, 5, 8, 12, 20)


def conf_class(p: float) -> str:
    return next(c for c, lo in CLASSES if p >= lo)


_COUNTS = {}
PUNCT = ".,:;!?()„“"


def train_counts(heldout):
    """How often each word occurs in the transcribed lines the recogniser was trained on
    (all transcribed lines except those of the pages in `heldout`)."""
    key = tuple(sorted(heldout))
    if key not in _COUNTS:
        from collections import Counter
        from htr.data import bernays_items
        c = Counter()
        for it in bernays_items(include_approx=True, include_formula_only=False):
            if it["page"] not in key:
                c.update(t.strip(PUNCT) for t in it["text"].split())
        _COUNTS[key] = c
    return _COUNTS[key]


def line_words(line, temperature=1.0, counts=None):
    """Features of every token of the 1-best reading of a line:
    [dict(tok, post, support, in_vocab, is_word, freq, greedy, greedy_at, alts)]."""
    cn = confusion(line.get("nbest") or [], temperature=temperature)
    ev = line.get("evidence_hyp") or []
    graw = (line.get("greedy") or "").split()
    greedy = set(graw)
    # the same token at the same place of the raw reading (the set test also fires for a repeated word elsewhere in the line)
    at = [False] * len(cn)
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(a=[w for w, _, _ in cn], b=graw, autojunk=False).get_opcodes():
        if tag == "equal":
            for k in range(i1, i2):
                at[k] = True
    out = []
    for k, (w, p, alts) in enumerate(cn):
        e = ev[k] if k < len(ev) and ev[k].get("tok") == w else {}
        out.append(dict(tok=w, post=float(p), support=float(e.get("support", 0.0)), in_vocab=bool(e.get("in_vocab", False)),
                        is_word=e.get("kind") == "word" if e else any(c.isalpha() for c in w),
                        freq=int(counts.get(w.strip(PUNCT), 0)) if counts is not None else 0, greedy=w in greedy, greedy_at=at[k], alts=alts))
    return out


def records(readings_dir, pages, temperature=1.0, heldout=None):
    """[(page, features, correct)] for the words of clean transcribed lines.
    The word counts are those of the lines the reading model was trained on: `heldout` if given, else the pages the
    reading file records as held out (fold readings differ from page to page), else the dev and test pages."""
    out = []
    for pg in pages:
        R = json.load(open(f"{readings_dir}/p{pg:03d}.json"))
        counts = train_counts(heldout if heldout is not None else (R.get("heldout") or DEV_PAGES + TEST_PAGES))
        for l in R["lines"]:
            if l.get("spec") != "T" or l.get("approx") or not l.get("nbest"):
                continue
            ws = line_words(l, temperature, counts)
            hyp, ref = [w["tok"] for w in ws], l["text"].split()
            ok = [False] * len(hyp)
            for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(a=hyp, b=ref, autojunk=False).get_opcodes():
                if tag == "equal":
                    for k in range(i1, i2):
                        ok[k] = True
            out += [(pg, w, o) for w, o in zip(ws, ok)]
    return out


def pav(x, y):
    """Isotonic regression; returns breakpoints (xs, ys) of a non-decreasing step function."""
    order = np.argsort(x)
    x, y = np.asarray(x, float)[order], np.asarray(y, float)[order]
    blocks = [[xi, xi, yi, 1.0] for xi, yi in zip(x, y)]          # lo, hi, mean, weight
    i = 0
    while i < len(blocks) - 1:
        if blocks[i][2] > blocks[i + 1][2] + 1e-12:
            a, b = blocks[i], blocks.pop(i + 1)
            w = a[3] + b[3]
            blocks[i] = [a[0], b[1], (a[2] * a[3] + b[2] * b[3]) / w, w]
            i = max(i - 1, 0)
        else:
            i += 1
    return [b[1] for b in blocks], [b[2] for b in blocks]


FEATURES = ["1", "logit posterior", "log(support+1e-3)", "in candidate vocabulary", "is a word",
            "log(1 + occurrences in the training transcription)", "raw reading (no lexicon) has the same token"]


def _x(w, aligned=False):
    """aligned: the raw reading has the token at the same place (calibrations fitted before 25 Dec 2026 ask only
    whether it has the token anywhere in the line; the calibration file records which, key "greedy")."""
    p = min(max(w["post"], 1e-4), 1 - 1e-4)
    return [1.0, np.log(p / (1 - p)), np.log(w["support"] + 1e-3), float(w["in_vocab"]), float(w["is_word"]),
            np.log1p(w.get("freq", 0)), float(w.get("greedy_at" if aligned else "greedy", False))]


def fit_logistic(X, y, l2=1.0, iters=200):
    X, y = np.asarray(X, float), np.asarray(y, float)
    w = np.zeros(X.shape[1])
    R = l2 * np.eye(X.shape[1]); R[0, 0] = 0
    for _ in range(iters):                      # Newton steps on the penalised log-likelihood
        p = 1 / (1 + np.exp(-X @ w))
        g = X.T @ (p - y) + R @ w
        H = (X * (p * (1 - p))[:, None]).T @ X + R + 1e-6 * np.eye(X.shape[1])
        step = np.linalg.solve(H, g)
        w -= step
        if np.abs(step).max() < 1e-7:
            break
    return w.tolist()


def fit(method, recs_by_T, aligned=False):
    """recs_by_T: {T: [(page, feat, ok)]}.  Returns the calibration dict."""
    def nll_T(T):
        r = recs_by_T[T]
        p = np.clip([w["post"] for _, w, _ in r], 1e-4, 1 - 1e-4); o = np.array([ok for _, _, ok in r], float)
        return float(-(o * np.log(p) + (1 - o) * np.log(1 - p)).mean())
    if method == "raw":
        return dict(method="raw", temperature=1)
    T = min(recs_by_T, key=nll_T)
    r = recs_by_T[T]
    if method == "isotonic":
        xs, ys = pav([w["post"] for _, w, _ in r], [float(ok) for _, _, ok in r])
        return dict(method="isotonic", temperature=T, x=xs, y=ys)
    return dict(method="logistic", temperature=T, w=fit_logistic([_x(w, aligned) for _, w, _ in r], [float(ok) for _, _, ok in r]),
                features=FEATURES, greedy="aligned" if aligned else "set")


def apply_cal(cal, w) -> float:
    """Calibrated probability that the token `w` (dict from line_words at cal['temperature']) is correct."""
    if cal["method"] == "raw":
        return w["post"]
    if cal["method"] == "isotonic":
        k = int(np.searchsorted(cal["x"], w["post"], side="left"))
        return float(cal["y"][min(k, len(cal["y"]) - 1)])
    return float(1 / (1 + np.exp(-float(np.dot(cal["w"], _x(w, cal.get("greedy") == "aligned"))))))


def reliability(P, O):
    P, O = np.asarray(P, float), np.asarray(O, float)
    rows = []
    for (c, lo), hi in zip(CLASSES, (1.0001, 0.90, 0.60, 0.30)):
        m = (P >= lo) & (P < hi)
        rows.append(dict(cls=c, range=f"{lo:.2f}-{min(hi, 1.0):.2f}", n=int(m.sum()), mean_conf=round(float(P[m].mean()), 3) if m.any() else None,
                         accuracy=round(float(O[m].mean()), 3) if m.any() else None))
    ece = sum(r["n"] * abs(r["mean_conf"] - r["accuracy"]) for r in rows if r["n"]) / max(1, len(P))
    pc = np.clip(P, 1e-4, 1 - 1e-4)
    nll = float(-(O * np.log(pc) + (1 - O) * np.log(1 - pc)).mean())
    return dict(rows=rows, ece=round(float(ece), 4), nll=round(nll, 4), accuracy=round(float(O.mean()), 4), n=int(len(P)))


def evaluate(cal, readings_dir, pages):
    r = records(readings_dir, pages, cal["temperature"])
    return reliability([apply_cal(cal, w) for _, w, _ in r], [ok for _, _, ok in r])


def pages_of(s):
    out = []
    for part in s.split(","):
        out += DEV_PAGES if part == "dev" else TEST_PAGES if part == "test" else [int(part)]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--readings", required=True)
    ap.add_argument("--fit", default="dev")
    ap.add_argument("--test", default=None)
    ap.add_argument("--method", default=None, help="raw | isotonic | logistic (default: chosen by cross-validation)")
    ap.add_argument("--out", default=None)
    ap.add_argument("--greedy", default="set", choices=["set", "aligned"],
                    help="logistic feature 'raw reading has the same token': anywhere in the line (set, as before) or at the same place")
    a = ap.parse_args()
    fit_pages = pages_of(a.fit)
    by_T = {T: records(a.readings, fit_pages, T) for T in TEMPS}
    report = dict(fit_pages=fit_pages, n_fit=len(by_T[1]))
    # leave-one-page-out cross-validation of the three methods
    cv = {}
    for m in ("raw", "isotonic", "logistic"):
        P, O = [], []
        for held in fit_pages:
            tr = {T: [x for x in r if x[0] != held] for T, r in by_T.items()}
            cal = fit(m, tr, a.greedy == "aligned")
            te = [x for x in by_T[cal["temperature"]] if x[0] == held]
            P += [apply_cal(cal, w) for _, w, _ in te]; O += [ok for _, _, ok in te]
        cv[m] = reliability(P, O)
        print(f"cross-validation {m:9s} NLL {cv[m]['nll']:.4f}  ECE {cv[m]['ece']:.4f}  " +
              "  ".join(f"{r['cls']}: {r['n']} @ {r['accuracy']}" for r in cv[m]["rows"]))
    method = a.method or min(cv, key=lambda m: cv[m]["nll"])
    cal = fit(method, by_T, a.greedy == "aligned")
    cal.update(pages=fit_pages, n=len(by_T[1]), cv=cv, readings=a.readings)
    print(f"method: {method} (temperature {cal['temperature']}); word accuracy on the fitting pages {cv[method]['accuracy']:.3f}")
    if a.test:
        tp = pages_of(a.test)
        report["test_pages"] = tp
        report["test"] = evaluate(cal, a.readings, tp)
        report["test_raw"] = evaluate(dict(method="raw", temperature=1), a.readings, tp)
        print(f"test pages {tp}: accuracy {report['test']['accuracy']:.3f}  NLL raw {report['test_raw']['nll']:.4f} -> {report['test']['nll']:.4f}  "
              f"ECE raw {report['test_raw']['ece']:.4f} -> {report['test']['ece']:.4f}")
        for r in report["test"]["rows"]:
            print("  ", r)
        cal["test"] = report
    if a.out:
        json.dump(cal, open(a.out, "w"), indent=1)


if __name__ == "__main__":
    main()
