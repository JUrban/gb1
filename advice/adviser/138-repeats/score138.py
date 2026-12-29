"""Reciprocal photograph replay. Report readings separately from retrieval."""

from collections import Counter

import numpy as np

import read138 as r


def cases():
    coords, key, _ = r.reader.logic132.read()
    layout = {k: (r.operator(s), len(s) - 1) for k, s in key.items()}
    data = r.prepare(coords, layout)
    photos = r.reader.photograph_ids(coords)
    for photo in sorted(set(photos.values())):
        ops = {
            k: op
            for k, (op, n) in layout.items()
            if n == 2 and photos[coords[k][0]] == photo
        }
        examples = {k: s for k, s in key.items() if len(s) == 3 and k not in ops}
        copies, args = r.fold(data, photo, ops, examples)
        predictions = copies | r.compose(*args)
        yield (
            photo,
            {k: key[k] for k in ops},
            Counter(examples.values()),
            predictions,
            args,
        )


def tally(key, catalog, pred):
    """Split by number of exact source occurrences. Bucket 2 includes 3 and up."""
    if key.keys() != pred.keys():
        raise ValueError("incomplete prediction set")
    c = Counter()
    for k, s in key.items():
        g = pred[k]
        m = min(2, catalog[s])
        c["n"] += 1
        c[f"n{m}"] += 1
        c["skeleton"] += bool(g and g.upper() == s.upper())
        if g == s:
            c["exact"] += 1
            c[f"exact{m}"] += 1
        if s not in catalog:
            c["false_parallel" if g in catalog else "correct_refusal"] += 1
        elif g not in catalog:
            c["miss"] += 1
        elif g == s:
            c["found"] += 1
        else:
            c["wrong_parallel"] += 1
    c["retrieval"] = c["found"] + c["correct_refusal"]
    return c


def shuffled(args, rng):
    ops, letters, scores, bars, groups = args
    changed = scores.copy()
    for op in sorted(set(ops.values())):
        for side in (0, 1):
            idx = [i * 2 + side for i, k in enumerate(sorted(ops)) if ops[k] == op]
            changed[idx] = scores[rng.permutation(idx)]
    return r.compose(ops, letters, changed, bars, groups)


def main():
    rng = np.random.default_rng(138)
    overall = {}
    controls = {
        name: np.zeros(200, dtype=int) for name in ("parts", "triangle", "proof")
    }
    for photo, key, catalog, preds, args in cases():
        print(photo, len(key), "triples", len(args[-1]))
        for name, pred in preds.items():
            c = tally(key, catalog, pred)
            overall.setdefault(name, Counter()).update(c)
            print(name, dict(c))
        print("key, source multiplicity, " + ", ".join(preds))
        for k, s in sorted(key.items()):
            print(k, s, catalog[s], *(pred[k] or "." for pred in preds.values()))
        for i in range(200):
            for name, pred in shuffled(args, rng).items():
                controls[name][i] += tally(key, catalog, pred)["exact"]
        for before, after in (
            ("once", "reuse"),
            ("reuse", "proof"),
            ("parts", "triangle"),
            ("triangle", "proof"),
        ):
            changes = Counter(
                "fixed"
                if preds[after][k] == s
                else "spoiled"
                if preds[before][k] == s
                else "both wrong"
                for k, s in key.items()
                if preds[before][k] != preds[after][k]
            )
            print(before, "to", after, dict(changes))
    for name, c in overall.items():
        print("both", name, dict(c))
        if name in controls:
            scores = controls[name]
            print(
                "shuffled mean, min, max, >= real",
                scores.mean(),
                scores.min(),
                scores.max(),
                sum(scores >= c["exact"]),
            )


if __name__ == "__main__":
    main()
