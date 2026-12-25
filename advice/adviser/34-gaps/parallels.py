"""Find triples in untranscribed rows. Do not read machine proposals here."""

import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np

KITS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KITS / "33-echoes"))
from echoes import grams, objects, selection
from experiment import ROOT, candidates, inputs, keep, load
from locations import boxes, locations, winning


def gaps(folds):
    out = []
    for p in sorted(folds):
        if not keep((p, -1)):
            continue
        for line in (ROOT / f"annotations/align/p{p:03d}.txt").read_text().splitlines():
            m = re.fullmatch(r"\s*(\d+)!?\s+U\s*", line.split("#", 1)[0])
            if m:
                a = p, int(m[1])
                if keep(a):
                    out.append(a)
    if len(set(out)) != len(out):
        raise ValueError("duplicate U rows")
    return sorted(out)


def triples(groups):
    ids = []
    offsets = []
    window = []
    for i, seq in enumerate(groups):
        if len(seq) >= 3:
            ids.append(i)
            offsets.append(len(window))
            window.extend(zip(seq, seq[1:], seq[2:]))
    return (
        np.array(ids, dtype=int),
        np.array(offsets, dtype=int),
        np.array(window, dtype=int).reshape(-1, 3),
    )


def best_scores(q, g, x, block=64):
    """Row maxima of aligned component scores. Run the reverse control in the same pass."""
    scores = np.full((2, len(q), len(g)), -np.inf)
    gi, gb, gw = triples(g)
    if not len(gi):
        return scores
    bank = x[gw.ravel()].reshape(len(gw), 3, -1)
    right = [np.ascontiguousarray(bank[:, j, :]) for j in range(3)]
    for i in range(0, len(q), block):
        qi, qb, qw = triples(q[i : i + block])
        if not len(qi):
            continue
        middle = x[qw[:, 1]] @ right[1].T
        for mode, (a, b) in enumerate([(0, 2), (2, 0)]):
            s = x[qw[:, 0]] @ right[a].T
            s += middle
            s += x[qw[:, 2]] @ right[b].T
            s = np.maximum.reduceat(s, gb, axis=1)
            scores[mode][np.ix_(qi + i, gi)] = np.maximum.reduceat(s, qb, axis=0) / 3
    return scores


def identify(bounds, words):
    if len(bounds) != 3 or any(len(m) != 1 for m in bounds):
        return
    i, j, k = [next(iter(m)) for m in bounds]
    if j != i + 1 or k != j + 1:
        return
    proposal = [words[t] for t in (i, j, k)]
    if max(map(len, proposal)) >= 5:
        return proposal


def find(q, g, keys, vectors, named, geo, folds):
    qrows = objects(keys, q, 1)
    grows = objects(keys, g, 1)
    ok = candidates(q, g, folds, True)
    for control, s in enumerate(best_scores(qrows, grows, vectors)):
        out = []
        for i, one in enumerate(selection(s, ok, 1)):
            if not one:
                continue
            (j,) = one
            example = g[j]
            seq = grows[j][::-1] if control else grows[j]
            pairs = winning(qrows[i], seq, vectors, 3)
            score = sum(vectors[b] @ vectors[c] for b, c in pairs) / 3
            if abs(s[i, j] - score) > 1e-8:
                raise ValueError("winner disagrees")
            support = [b for a, b in pairs]
            if control:
                support.reverse()
            bound = locations(keys, support, geo[example])
            text = identify(bound, named[example])
            out.append(
                {
                    "q": list(q[i]),
                    "g": list(example),
                    "score": round(float(score), 8),
                    "q_cc": [int(keys[a, 3]) for a, b in pairs],
                    "g_cc": [int(keys[b, 3]) for b in support],
                    "labels": [
                        [[w, named[example][w]] for w in sorted(ids)] for ids in bound
                    ],
                    "triple": text,
                }
            )
        yield sorted(out, key=lambda a: (-a["score"], a["q"]))


def matches(words, text):
    if not text:
        return False, False
    line = dict(enumerate(words))
    return any(tuple(text[d : d + 2]) in grams(line, 2) for d in (0, 1)), tuple(
        text
    ) in grams(line, 3)


def calibration(items, queries):
    values = [
        (o["score"], *matches(queries[tuple(o["q"])][2], o["triple"]))
        for o in items
        if o["triple"]
    ]

    def counts(v):
        return {
            "n": len(v),
            "adjacent": sum(a for s, a, b in v),
            "exact": sum(b for s, a, b in v),
        }

    return {
        "eligible": len(items),
        "main": counts(values),
        "top10": counts(values[:10]),
        "top20": counts(values[:20]),
        "thresholds": {
            str(t): counts([v for v in values if v[0] >= t])
            for t in (0.85, 0.875, 0.90, 0.925, 0.95, 0.975)
        },
    }


def run(gallery, inventory, local=None):
    folds, named, queries = inputs(gallery)
    geo = boxes(named)
    keys, vectors = load(inventory)
    holes = gaps(folds)
    if set(holes) & (set(named) | set(queries)):
        raise ValueError("unexpected labelled U row")
    out = {"u_rows": len(holes)}
    private = {}
    for tag, group in zip(
        ("forward", "reverse"),
        find(list(queries) + holes, list(named), keys, vectors, named, geo, folds),
        strict=True,
    ):
        known = [x for x in group if tuple(x["q"]) in queries]
        unlabelled = [x for x in group if tuple(x["q"]) not in queries]
        main = [x for x in unlabelled if x["triple"]]
        private[tag] = group
        out[tag] = {
            "calibration": calibration(known, queries),
            "eligible": len(unlabelled),
            "main": len(main),
            "top10": main[:10],
        }
    if local:
        if local.resolve().is_relative_to(ROOT):
            raise ValueError("private output only")
        local.write_text(json.dumps(private))
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("gallery", type=Path)
    p.add_argument("inventory", type=Path)
    p.add_argument("--local", type=Path)
    args = p.parse_args()
    print(
        json.dumps(
            run(args.gallery, args.inventory, args.local), indent=2, ensure_ascii=False
        )
    )
