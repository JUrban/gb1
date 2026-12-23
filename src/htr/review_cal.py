"""Second calibration stage: what a visual review verdict does to the confidence of a word.

A reviewer compares the ink at a word position with known outlines of the proposed word
(annotations/review/BRIEF.md) and says `same`, `similar`, `different`, `noex` (no known
outline), `unclear`, ...  On held-out pages, where the transcription is known, the verdicts
are scored: the probability that a word is right is modelled as

    logit p' = a * logit p + b[verdict group]

with p the calibrated machine confidence (src/htr/calibrate.py) and the groups
same / similar / rejected (different, unclear, formula) / noex.

    python src/htr/review_cal.py --fit VERDICT_DIR:READINGS_DIR[:CALIBRATION.json] [...] --out models/lm/review_calibration.json

A verdict is used only if the token at its position is still the reviewed word.
"""
from __future__ import annotations

import argparse, csv, difflib, glob, json, os, sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from htr.calibrate import PUNCT, apply_cal, fit_logistic, line_words, train_counts  # noqa: E402
from htr.data import DEV_PAGES, TEST_PAGES  # noqa: E402

GROUPS = ("same", "similar", "rejected", "noex")
# `unclear` is no verdict: in the pilot it went with the rejected words (0 of 4 right), in round 2 it did not
# (0 of 2 right on the dev pages, 9 of 11 on the test pages), so it leaves the machine confidence as it is.
GROUP_OF = {"same": "same", "similar": "similar", "different": "rejected", "formula": "rejected",
            "notformula": "rejected", "struck": "rejected", "noex": "noex"}


def load_verdicts(vdir):
    """{(page, line, pos): dict(reading, verdict, better, note)} from verdicts_pNNN.tsv / pNNN.tsv files."""
    out = {}
    for f in sorted(glob.glob(f"{vdir}/*.tsv")):
        for r in csv.DictReader(open(f, encoding="utf-8"), delimiter="\t"):
            try:
                key = (int(r["page"]), int(r["line"]), int(r["pos"]))
            except (KeyError, TypeError, ValueError):
                continue
            out[key] = dict(reading=(r.get("reading") or "").strip(), verdict=(r.get("verdict") or "").strip(),
                            better=(r.get("better") or "").strip(), note=(r.get("note") or "").strip())
    return out


def verdict_for(verdicts, page, line, pos, tok):
    """Verdict group for the token at (page, line, pos) if it was reviewed as this very word."""
    v = verdicts.get((page, line, pos))
    if not v or v["reading"].strip(PUNCT).lower() != tok.strip(PUNCT).lower():
        return None
    return GROUP_OF.get(v["verdict"])


def _x(p, g):
    p = min(max(p, 1e-3), 1 - 1e-3)
    return [np.log(p / (1 - p))] + [float(g == k) for k in GROUPS]


def apply_review(rc, p, group):
    if rc is None or group is None:
        return p
    return float(1 / (1 + np.exp(-float(np.dot(rc["w"], _x(p, group))))))


def rows_from(vdir, rdir, cal):
    """[(p, group, ok)] for reviewed word tokens of clean transcribed lines."""
    verdicts = load_verdicts(vdir)
    counts = train_counts(DEV_PAGES + TEST_PAGES)
    out, cache = [], {}
    for (pg, ln, pos), v in verdicts.items():
        if pg not in cache:
            p_ = f"{rdir}/p{pg:03d}.json"
            cache[pg] = {l["line"]: l for l in json.load(open(p_))["lines"]} if os.path.exists(p_) else {}
        l = cache[pg].get(ln)
        if not l or l.get("spec") != "T" or l.get("approx") or not l.get("nbest"):
            continue
        ws = line_words(l, cal.get("temperature", 1), counts)
        if not (1 <= pos <= len(ws)):
            continue
        w = ws[pos - 1]
        g = verdict_for(verdicts, pg, ln, pos, w["tok"])
        if g is None or w["tok"] == "¤" or not w["tok"].strip(PUNCT):
            continue
        hyp, ref = [x["tok"] for x in ws], l["text"].split()
        ok = [False] * len(hyp)
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(a=hyp, b=ref, autojunk=False).get_opcodes():
            if tag == "equal":
                for k in range(i1, i2):
                    ok[k] = True
        out.append((apply_cal(cal, w), g, ok[pos - 1], pg))
    return out


def all_words(vdir, rdir, cal, pages):
    """[(p_machine, group or None, ok)] for every word token of the clean transcribed lines of `pages`
    (reviewed or not): the population on which the two-stage confidence is judged."""
    verdicts = load_verdicts(vdir)
    counts = train_counts(DEV_PAGES + TEST_PAGES)
    out = []
    for pg in pages:
        p_ = f"{rdir}/p{pg:03d}.json"
        if not os.path.exists(p_):
            continue
        for l in json.load(open(p_))["lines"]:
            if l.get("spec") != "T" or l.get("approx") or not l.get("nbest"):
                continue
            ws = line_words(l, cal.get("temperature", 1), counts)
            hyp, ref = [x["tok"] for x in ws], l["text"].split()
            ok = [False] * len(hyp)
            for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(a=hyp, b=ref, autojunk=False).get_opcodes():
                if tag == "equal":
                    for k in range(i1, i2):
                        ok[k] = True
            for k, w in enumerate(ws, 1):
                if w["tok"] == "¤" or not w["tok"].strip(PUNCT):
                    continue
                out.append((apply_cal(cal, w), verdict_for(verdicts, pg, l["line"], k, w["tok"]), ok[k - 1]))
    return out


def main():
    from htr.calibrate import pages_of, reliability
    ap = argparse.ArgumentParser()
    ap.add_argument("--fit", action="append", required=True, help="VERDICT_DIR:READINGS_DIR[:CALIBRATION.json]")
    ap.add_argument("--fit-pages", default=None, help="use only these pages for fitting (dev | test | list)")
    ap.add_argument("--test-pages", default=None, help="evaluate the two-stage confidence on all words of these pages (first --fit source)")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    rows = []
    for spec in a.fit:
        parts = spec.split(":")
        cal = json.load(open(parts[2] if len(parts) > 2 else "/project/models/lm/calibration.json"))
        r = rows_from(parts[0], parts[1], cal)
        if a.fit_pages:
            keep = set(pages_of(a.fit_pages))
            r = [x for x in r if x[3] in keep]
        print(f"{spec}: {len(r)} reviewed words")
        rows += r
    X = [_x(p, g) for p, g, _, _ in rows]; y = [float(ok) for _, _, ok, _ in rows]
    w = fit_logistic(X, y, l2=0.5)
    table = {}
    for g in GROUPS:
        sel = [(p, ok) for p, gg, ok, _ in rows if gg == g]
        if sel:
            table[g] = dict(n=len(sel), right=round(float(np.mean([ok for _, ok in sel])), 3), mean_machine_conf=round(float(np.mean([p for p, _ in sel])), 3))
    # leave-one-page-out check of the two-stage confidence against the machine confidence alone
    pages = sorted({pg for *_, pg in rows})
    nll0 = nll1 = 0.0
    for held in pages:
        tr = [r for r in rows if r[3] != held]; te = [r for r in rows if r[3] == held]
        wk = fit_logistic([_x(p, g) for p, g, _, _ in tr], [float(ok) for _, _, ok, _ in tr], l2=0.5)
        for p, g, ok, _ in te:
            q = float(1 / (1 + np.exp(-float(np.dot(wk, _x(p, g))))))
            for name, pr in (("m", p), ("r", q)):
                pr = min(max(pr, 1e-4), 1 - 1e-4)
                val = -(np.log(pr) if ok else np.log(1 - pr))
                if name == "m":
                    nll0 += val
                else:
                    nll1 += val
    n = max(1, len(rows))
    rc = dict(w=w, features=["logit machine confidence"] + list(GROUPS), n=len(rows), pages=pages, table=table,
              cv_nll_machine=round(nll0 / n, 4), cv_nll_with_review=round(nll1 / n, 4), sources=a.fit)
    print(json.dumps({k: v for k, v in rc.items() if k != "w"}, indent=1))
    print("weights:", [round(x, 3) for x in w])
    for g in GROUPS:
        print(f"  {g:9s}: machine confidence 0.5 -> {apply_review(rc, 0.5, g):.2f}   0.8 -> {apply_review(rc, 0.8, g):.2f}   0.9 -> {apply_review(rc, 0.9, g):.2f}")
    if a.test_pages:
        parts = a.fit[0].split(":")
        cal = json.load(open(parts[2] if len(parts) > 2 else "/project/models/lm/calibration.json"))
        W = all_words(parts[0], parts[1], cal, pages_of(a.test_pages))
        O = [ok for _, _, ok in W]
        before = reliability([p for p, _, _ in W], O)
        after = reliability([apply_review(rc, p, g) for p, g, _ in W], O)
        by_group = {}
        for g in list(GROUPS) + [None]:
            sel = [ok for _, gg, ok in W if gg == g]
            if sel:
                by_group[g or "not reviewed"] = dict(n=len(sel), right=round(float(np.mean(sel)), 3))
        rc["test"] = dict(pages=pages_of(a.test_pages), n=len(W), machine=before, with_review=after, by_verdict=by_group)
        print(f"test pages {pages_of(a.test_pages)}: {len(W)} words; by verdict: {by_group}")
        for name, r in (("machine", before), ("with review", after)):
            print(f"  {name:12s} NLL {r['nll']:.4f}  ECE {r['ece']:.4f}  " + "  ".join(f"{x['cls']}: {x['n']} @ {x['accuracy']}" for x in r["rows"]))
    if a.out:
        json.dump(rc, open(a.out, "w"), indent=1)


if __name__ == "__main__":
    main()
