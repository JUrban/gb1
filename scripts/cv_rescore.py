"""Is re-ranking with the large language model worth keeping?  Measured on fold readings that carry LLM scores.

  rocm-venv/bin/python scripts/cv_rescore.py NAME [--folds 0,1,2,3,4] [--out data/cv/rescore_NAME.json]

NAME is a folder under data/cv whose reading files have `llm` in their n-best entries (src/htr/rescore.py's
add_llm_scores, or any scorer writing the same field).  For every pair of weights (gamma for the LLM log-probability,
delta per word) the word errors of the re-ranked first readings are counted on the scored lines (spec T, not
approximate).  Three figures are printed: without re-ranking; the best pair on all lines (optimistic: chosen where it
is scored); and the nested figure, where each fold is re-ranked with the pair that is best on the other folds.  The
nested figure is compared with "no re-ranking" by a paired bootstrap over lines.  With one fold only, the nesting is
over its pages.
"""
from __future__ import annotations

import argparse, json, os, sys

import numpy as np

ROOT = "/project"
sys.path.insert(0, f"{ROOT}/src"); sys.path.insert(0, f"{ROOT}/scripts")
import editdistance  # noqa: E402
from htr.rescore import rerank  # noqa: E402

GAMMAS = (0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.4, 0.5, 0.6)
DELTAS = (0.0, 0.5, 1.0, 1.5, 2.0, 3.0)
GRID = [(0.0, 0.0)] + [(g, d) for g in GAMMAS for d in DELTAS]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("name"); ap.add_argument("--folds", default="0,1,2,3,4"); ap.add_argument("--out", default=None)
    ap.add_argument("--n", type=int, default=10000)
    a = ap.parse_args()
    folds = json.load(open(f"{ROOT}/config/folds.json"))["folds"]
    ks = [int(x) for x in a.folds.split(",")]
    group, err, ntok = [], [], []                      # per scored line: its group (fold, or page with one fold), errors per grid point
    for f in folds:
        if f["fold"] not in ks:
            continue
        for pg in f["pages"]:
            p = f"{ROOT}/data/cv/{a.name}/p{pg:03d}.json"
            if not os.path.exists(p):
                continue
            for l in json.load(open(p))["lines"]:
                nb = l.get("nbest") or []
                if l.get("spec") != "T" or l.get("approx") or not nb:
                    continue
                if len(nb) > 1 and "llm" not in nb[0]:
                    continue                           # not scored yet
                ref = l["text"].split()
                group.append(pg if len(ks) == 1 else f["fold"])
                err.append([editdistance.eval((rerank(l, g, d) or nb)[0]["text"].split(), ref) for g, d in GRID])
                ntok.append(len(ref))
    E, G, N = np.array(err), np.array(group), np.array(ntok)
    if not len(E):
        sys.exit("no scored lines")
    tot = E.sum(0)
    best = int(tot[1:].argmin()) + 1
    nested = np.zeros(len(E), int); chosen = {}
    for g in sorted(set(group)):
        m = G == g
        j = int(E[~m].sum(0).argmin()) if (~m).any() else 0      # ties go to the first: (0, 0) is first, so "no re-ranking" wins ties
        nested[m] = E[m, j]; chosen[str(g)] = GRID[j]
    rng = np.random.default_rng(0)
    idx = rng.integers(0, len(E), (a.n, len(E)))
    diff = (nested[idx].sum(1) - E[idx, 0].sum(1)) / N[idx].sum(1) * 100
    lo, hi = np.percentile(diff, [2.5, 97.5])
    T = N.sum()
    print(f"{len(E)} scored lines, {T} tokens, groups: {len(set(group))} ({'pages' if len(ks) == 1 else 'folds'})")
    print(f"no re-ranking          {tot[0]:5d} = {100 * tot[0] / T:.2f} %")
    print(f"best pair on all lines {tot[best]:5d} = {100 * tot[best] / T:.2f} %   gamma {GRID[best][0]}, delta {GRID[best][1]}   (chosen where scored)")
    print(f"nested choice          {nested.sum():5d} = {100 * nested.sum() / T:.2f} %   against none: {100 * (nested.sum() - tot[0]) / T:+.2f} points "
          f"(95 % {lo:+.2f} .. {hi:+.2f}); P(better) {float((diff < 0).mean()):.3f}")
    if len(ks) > 1:
        print("pairs chosen for each fold:", chosen)
    top = sorted(range(len(GRID)), key=lambda j: tot[j])[:6]
    print("six best pairs:", [(GRID[j], int(tot[j])) for j in top], " worst:", int(tot.max()))
    if a.out:
        json.dump(dict(name=a.name, folds=ks, lines=len(E), tokens=int(T), none=int(tot[0]), best=dict(pair=GRID[best], errors=int(tot[best])),
                       nested=dict(errors=int(nested.sum()), chosen=chosen, lo=float(lo), hi=float(hi)),
                       grid=[dict(gamma=g, delta=d, errors=int(t)) for (g, d), t in zip(GRID, tot)]), open(a.out, "w"), indent=1)


if __name__ == "__main__":
    main()
