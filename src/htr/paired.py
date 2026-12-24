"""Is reading B better than reading A on the same lines?  Paired bootstrap over lines.

    python src/htr/paired.py --a data/readings_blind --b data/readings_blind_f2r2 --pages test [--out f.json]

For CER and WER of the decoded text and of the raw reading: the difference B - A with a 95 %
interval from 10,000 resamples of the lines (the same lines are drawn for both readings), and the
share of resamples in which B is better.
"""
import argparse, json, os, sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import editdistance  # noqa: E402
from htr.data import DEV_PAGES, TEST_PAGES  # noqa: E402


def lines_of(d, pages):
    out = {}
    for p in pages:
        for l in json.load(open(f"{d}/p{p:03d}.json"))["lines"]:
            if l.get("text") and not l.get("approx"):
                out[(p, l["line"])] = l
    return out


def counts(ref, hyp):
    return (editdistance.eval(hyp, ref), len(ref), editdistance.eval(hyp.split(), ref.split()), len(ref.split()))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--a", required=True); ap.add_argument("--b", required=True)
    ap.add_argument("--pages", default="test"); ap.add_argument("--out", default=None)
    ap.add_argument("--n", type=int, default=10000)
    a = ap.parse_args()
    pages = dict(dev=DEV_PAGES, test=TEST_PAGES, all=DEV_PAGES + TEST_PAGES)[a.pages]
    A, B = lines_of(a.a, pages), lines_of(a.b, pages)
    keys = sorted(set(A) & set(B))
    assert len(keys) == len(A) == len(B), "the two readings do not cover the same lines"
    res = {}
    rng = np.random.RandomState(0)
    idx = rng.randint(0, len(keys), size=(a.n, len(keys)))
    for name, field in (("decoded", "lm_text"), ("raw", "greedy")):
        ca = np.array([counts(A[k]["text"], A[k].get(field) or "") for k in keys], np.float64)
        cb = np.array([counts(B[k]["text"], B[k].get(field) or "") for k in keys], np.float64)
        for m, (e, n) in (("cer", (0, 1)), ("wer", (2, 3))):
            fa, fb = ca[:, e].sum() / ca[:, n].sum(), cb[:, e].sum() / cb[:, n].sum()
            da = ca[idx][:, :, e].sum(1) / ca[idx][:, :, n].sum(1)
            db = cb[idx][:, :, e].sum(1) / cb[idx][:, :, n].sum(1)
            d = db - da
            res[f"{name}_{m}"] = dict(a=round(float(fa), 4), b=round(float(fb), 4), diff=round(float(fb - fa), 4),
                                      lo=round(float(np.percentile(d, 2.5)), 4), hi=round(float(np.percentile(d, 97.5)), 4),
                                      p_b_better=round(float((d < 0).mean()), 4))
    res["lines"] = len(keys)
    for k, v in res.items():
        print(k, v)
    if a.out:
        json.dump(res, open(a.out, "w"), indent=1)


if __name__ == "__main__":
    main()
