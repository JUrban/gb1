"""Do the confidences carry over to the untranscribed lines?

The calibration is fitted on lines the expert transcribed.  The lines the recogniser is needed
for are the ones the expert left out, and nobody knows what stands there, so the calibration
cannot be checked on them directly.  What can be compared is the visual review: the share of
words that independent readers confirm / find similar / reject, for words of the same machine
confidence, on

  (a) the held-out transcribed pages (where each verdict's meaning is known), and
  (b) a sample of the untranscribed lines.

From (a): P(right | machine confidence, verdict) — the review stage (review_cal.py).
From (b): the verdicts on untranscribed lines.
Together: the expected share of right words on the untranscribed lines, per confidence class,
and a correction  logit p' = a * logit p + b  for words of untranscribed lines that were not
reviewed, fitted so that it predicts the two-stage confidence of the reviewed sample.

    python src/htr/review_shift.py [--out reports/data/review_shift.json] [--write]

--write stores the correction in models/lm/review_calibration.json (key `u_shift`).
"""
from __future__ import annotations

import argparse, json, os, sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from htr.calibrate import PUNCT, apply_cal, conf_class, line_words, train_counts  # noqa: E402
from htr.data import DEV_PAGES, TEST_PAGES  # noqa: E402
from htr.review_cal import all_words, apply_review, load_verdicts, verdict_for  # noqa: E402

ROOT = "/project"
GR = ("same", "similar", "rejected")


def u_words(vdir, rdir, cal):
    """[(page, line, pos, tok, p_machine, group or None, reviewed_line)] for the word tokens of the
    untranscribed lines that have a proposal; reviewed_line = the line is part of the review sample."""
    from edition.build import image_formulas, line_kinds, page_data
    man = {m["page"]: m for m in json.load(open(f"{ROOT}/annotations/pages_manifest.json"))}
    verdicts = load_verdicts(vdir)
    sampled = {(pg, ln) for pg, ln, _ in verdicts}
    out = []
    for pg in range(1, 126):
        f = f"{rdir}/p{pg:03d}.json"
        if not os.path.exists(f):
            continue
        R = json.load(open(f))
        kinds = line_kinds(page_data(pg, man), image_formulas(pg))
        held = R.get("heldout")
        counts = train_counts(held if held is not None else DEV_PAGES + TEST_PAGES)
        for l in R["lines"]:
            if kinds.get(l["line"]) != "U" or not l.get("nbest"):
                continue
            for k, w in enumerate(line_words(l, cal.get("temperature", 1), counts), 1):
                if w["tok"] == "¤" or not w["tok"].strip(PUNCT):
                    continue
                out.append((pg, l["line"], k, w["tok"], apply_cal(cal, w), verdict_for(verdicts, pg, l["line"], k, w["tok"]),
                            (pg, l["line"]) in sampled))
    return out


def dist(rows):
    """rows: [(p, group)] of reviewed words -> {class: {group: share, n: count}}"""
    out = {}
    for c in "HML":
        sel = [g for p, g in rows if conf_class(p) == c and g in GR]
        if sel:
            out[c] = dict(n=len(sel), **{g: round(sel.count(g) / len(sel), 3) for g in GR})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--verdicts", default=f"{ROOT}/annotations/review/verdicts")
    ap.add_argument("--readings", default=f"{ROOT}/data/readings")
    ap.add_argument("--ref-verdicts", default=f"{ROOT}/annotations/review/r2_blind")
    ap.add_argument("--ref-readings", default=f"{ROOT}/data/readings_blind_rs")
    ap.add_argument("--out", default=f"{ROOT}/reports/data/review_shift.json")
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    cal = json.load(open(f"{ROOT}/models/lm/calibration.json"))
    rcp = f"{ROOT}/models/lm/review_calibration.json"
    rc = json.load(open(rcp))

    ref = all_words(a.ref_verdicts, a.ref_readings, cal, DEV_PAGES + TEST_PAGES)       # (p, group, ok)
    U = u_words(a.verdicts, a.readings, cal)
    samp = [x for x in U if x[6]]
    res = dict(n_u_words=len(U), n_sample_words=len(samp), n_sample_reviewed=sum(x[5] is not None for x in samp))

    # 1. how many words can be compared at all (have a known outline -> a row on a sheet)
    res["reviewed_share"] = dict(
        held_out=round(float(np.mean([g is not None for _, g, _ in ref])), 3),
        untranscribed_sample=round(float(np.mean([x[5] is not None for x in samp])), 3) if samp else None)
    # 2. verdicts for words of the same machine class
    res["verdicts_by_class"] = dict(held_out=dist([(p, g) for p, g, _ in ref]), untranscribed=dist([(x[4], x[5]) for x in samp]))
    # 3. what the held-out pages say a word of class c with verdict g is worth
    acc = {}
    for c in "HMLU":
        for g in GR + (None,):
            sel = [ok for p, gg, ok in ref if conf_class(p) == c and gg == g]
            if sel:
                acc[(c, g)] = (float(np.mean(sel)), len(sel))
    res["held_out_accuracy"] = {f"{c}/{g or 'not reviewed'}": dict(right=round(v, 3), n=n) for (c, g), (v, n) in acc.items()}
    # 4. expected share of right words per machine class: held-out (observed) vs untranscribed (via verdicts)
    exp = {}
    for c in "HMLU":
        ro = [ok for p, _, ok in ref if conf_class(p) == c]
        su = [x for x in samp if conf_class(x[4]) == c]
        e = [apply_review(rc, x[4], x[5]) for x in su]
        exp[c] = dict(held_out_n=len(ro), held_out_right=round(float(np.mean(ro)), 3) if ro else None,
                      sample_n=len(su), mean_machine_conf=round(float(np.mean([x[4] for x in su])), 3) if su else None,
                      expected_right_with_review=round(float(np.mean(e)), 3) if e else None)
    res["expected_by_class"] = exp
    # 5. correction for unreviewed words of untranscribed lines: predict the two-stage confidence of the
    #    reviewed sample words from their machine confidence (soft targets), one slope and one offset
    rv = [(x[4], apply_review(rc, x[4], x[5])) for x in samp if x[5] is not None]
    if len(rv) >= 50:
        lg = lambda p: float(np.log(min(max(p, 1e-3), 1 - 1e-3) / (1 - min(max(p, 1e-3), 1 - 1e-3))))
        X = np.array([[lg(p), 1.0] for p, _ in rv]); q = np.array([t for _, t in rv])
        w = np.array([1.0, 0.0])
        for _ in range(200):                                   # Newton steps on the cross-entropy with soft targets
            z = 1 / (1 + np.exp(-X @ w))
            g = X.T @ (z - q) + 0.1 * (w - np.array([1.0, 0.0]))
            H = (X * (z * (1 - z))[:, None]).T @ X + 0.1 * np.eye(2)
            step = np.linalg.solve(H, g)
            w = w - step
            if float(np.abs(step).max()) < 1e-7:
                break
        res["u_shift"] = dict(a=round(float(w[0]), 4), b=round(float(w[1]), 4), n=len(rv),
                              maps={str(p): round(float(1 / (1 + np.exp(-(w[0] * lg(p) + w[1])))), 3) for p in (0.3, 0.5, 0.7, 0.8, 0.9, 0.95)},
                              mean_machine=round(float(np.mean([p for p, _ in rv])), 3), mean_two_stage=round(float(q.mean()), 3))
    json.dump(res, open(a.out, "w"), indent=1)
    print(json.dumps(res, indent=1))
    if a.write and "u_shift" in res:
        rc["u_shift"] = res["u_shift"]
        json.dump(rc, open(rcp, "w"), indent=1)
        print("written to", rcp)


if __name__ == "__main__":
    main()
