"""No-query gallery counts, then paired comparisons with fixed exemplars."""

import argparse
import json
import sys
from dataclasses import astuple
from functools import lru_cache
from hashlib import sha256
from pathlib import Path

from cases53 import assemble, needed

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "45-retrieval"))
from probe45 import digest, gm, metrics


def sign(margin):
    return 0 if margin > 1e-10 else 1 if margin < -1e-10 else 2


def summary(margins):
    """Reference side, rival side, tie."""
    tally = [0] * 3
    for m in margins:
        tally[sign(m)] += 1
    return tally


def matrix(left, right):
    """Rows describe the first answer, columns the second."""
    table = [[0] * 3 for _ in range(3)]
    for x, y in zip(left, right, strict=True):
        table[sign(x)][sign(y)] += 1
    return table


def no_target(cases):
    def capped(t, k):
        a, b = t.counts
        return min(a, k) - min(b, k)

    def count(k):
        return summary(capped(t, k) for t in cases)

    return {
        "n": len(cases),
        "neither": sum(t.counts == (0, 0) for t in cases),
        "both": sum(min(t.counts) > 0 for t in cases),
        "presence": count(1),
        "four": count(4),
        "all": summary(a - b for a, b in (t.counts for t in cases)),
        "four_by_fold": [
            summary(capped(t, 4) for t in cases if t.fold == f) for f in range(3)
        ],
    }


def contrasts(trials):
    original = [t[0] for t in trials]
    fresh = [t[1] for t in trials]
    opposite = [t[2] for t in trials]
    return {
        "original_x_opposite": matrix(original, opposite),
        "fresh_x_opposite": matrix(fresh, opposite),
        "original_x_fresh": matrix(original, fresh),
        "original_order": summary(
            a - b for a, b in zip(original, opposite, strict=True)
        ),
        "fresh_order": summary(a - b for a, b in zip(fresh, opposite, strict=True)),
    }


def support(cases):
    return {
        "locations": len(cases),
        "pages": len({t.address[0] for t in cases}),
        "spellings": len({w for t in cases for w in t.pair}),
        "pairs": len({tuple(sorted(t.pair)) for t in cases}),
    }


def analyze(cases, score):
    simple = [t for t in cases if t.basic]
    complete = [t for t in cases if t.five]
    if not set(complete) <= set(simple):
        raise ValueError("invalid coverage")
    out = {
        "without_query": no_target(cases),
        "registered": sum(t.index_ok for t in cases),
        "eligible_target": sum(bool(t.target) for t in cases),
        "basic": support(simple),
        "five": support(complete),
        "replacement_crops": len({n for t in complete for n in t.five[2:]}),
        "reference_crops": len({n for t in complete for n in t.five[:2]}),
        "changed_exemplars": sum(t.basic != t.five[:2] for t in complete),
    }
    for k, label in ((0, "width"), (2, "shape")):
        margins = []
        for t in simple:
            a, b = t.basic
            margins.append(score(t.target, a)[k] - score(t.target, b)[k])
        trials = []
        for t in complete:
            a, b, c, d = t.five
            trials.append(
                tuple(score(q, a)[k] - score(q, b)[k] for q in (t.target, c, d))
            )
        result = contrasts(trials)
        result["basic"] = summary(margins)
        result["basic_by_fold"] = [
            summary(m for t, m in zip(simple, margins, strict=True) if t.fold == f)
            for f in range(3)
        ]
        out[label] = result
    return out


def run(path):
    cases, _, counts = assemble()
    names = needed(cases)
    if sorted(t.name for t in path.iterdir()) != names:
        raise ValueError("unexpected crop inventory")
    seals = []
    for name in names:
        im = gm.crop(path, name)
        seals.append([im.size, sha256(im.tobytes()).hexdigest()])
    score = lru_cache(None)(metrics(path)[0])
    out = {
        "source": counts,
        "crops": len(names),
        "pixels": digest(seals),
        "cases": digest([astuple(t) for t in cases]),
    }
    for g in ("repair", "residual"):
        group = [t for t in cases if t.group == g]
        out[g] = analyze(group, score)
        out[g + "_multi"] = analyze([t for t in group if t.large], score)
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("path", type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.path), indent=2))
