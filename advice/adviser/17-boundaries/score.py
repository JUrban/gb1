"""Paired spelling changes with one page omitted at retrieval time."""

import argparse
import json
from pathlib import Path

import numpy as np


def evaluate(base, expanded):
    old = np.load(base)
    new = np.load(expanded)
    keys = old["keys"]
    if not np.array_equal(keys, new["keys"]):
        raise ValueError("key mismatch")
    p = keys[:, 0]
    names = old["names"]
    x = old["x"]
    clipped = new["clipped"]
    focus = np.all(keys == [22, 20, 10], axis=1)
    if focus.sum() != 1 or not clipped[focus].item():
        raise ValueError("unexpected crop on 22.20")
    i = np.nonzero(focus)[0][0]
    match = np.nonzero(names == "vorhanden")[0].item()

    def nearest(q, g):
        ans = []
        for start in range(0, len(q), 128):
            score = q[start : start + 128] @ g.T / 2
            score[p[start : start + len(score), None] == p[None, :]] = -np.inf
            if start <= i < start + len(score):
                v = score[i - start]
                rank = np.argsort(-v, kind="stable")
                case = {
                    "top": names[rank[0]],
                    "place": keys[rank[0]].tolist(),
                    "vorhanden_rank": int(np.nonzero(rank == match)[0][0]) + 1,
                    "similarity": round(float(v[match]), 4),
                }
            ans.extend(np.argmax(score, axis=1))
        a = np.array(ans)
        return a, names[a] == names, case

    old_id, old_hit, original = nearest(x, x)
    if old_hit.sum() != 2369:
        raise ValueError("kit 16 baseline changed")

    def group(mask, idx, hits):
        gain = mask & ~old_hit & hits
        loss = mask & old_hit & ~hits
        change = gain.astype(int) - loss.astype(int)
        delta = np.bincount(p, weights=change)
        return {
            "n": int(mask.sum()),
            "before": int(old_hit[mask].sum()),
            "after": int(hits[mask].sum()),
            "different_spelling": int((mask & (names[old_id] != names[idx])).sum()),
            "gain": int(gain.sum()),
            "loss": int(loss.sum()),
            "difference_pp": round(100 * float(change.sum() / mask.sum()), 3),
            "pages_up": int((delta > 0).sum()),
            "pages_down": int((delta < 0).sum()),
        }

    result = {"case_default": original, "variants": {}}
    for v, z in enumerate(new["fs"][:3]):
        key = ("largest_fragment", "largest_restored", "sixty_percent")[v]
        r = {"fallbacks": int(new["missing"][v].sum())}
        result["variants"][key] = r
        for g, code in [(x, "query_only"), (z, "both")]:
            idx, hits, case = nearest(z, g)
            r[code] = {
                "case": case,
                "other": group(~focus, idx, hits),
                "clipped_other": group(~focus & clipped, idx, hits),
                "unflagged": group(~clipped, idx, hits),
            }
    return result


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("search", type=Path)
    ap.add_argument("variants", type=Path)
    args = ap.parse_args()
    print(
        json.dumps(evaluate(args.search, args.variants), indent=2, ensure_ascii=False)
    )
