"""Exploratory. Infer a local convention from all the other three-line proofs."""

from collections import Counter

import numpy as np

import read138 as r
from score138 import cases, tally


def neighbors(ops, alphabet, scores, groups, role):
    """Fix a vocabulary or an ordered pair + third letter. Leave each triple out."""
    idx = {k: 2 * i for i, k in enumerate(sorted(ops))}
    choices = r.triangles(len(alphabet))
    sets = np.sort(choices, axis=1)[:, ::2]
    if role is not None:
        sets = np.column_stack((choices[:, role * 2 : role * 2 + 2], sets))
    patterns, ids = np.unique(sets, axis=0, return_inverse=True)
    ids = ids.reshape(-1)
    # Each proposal earns the score of its best permitted orientation at each step.
    table = []
    for group in groups:
        rows = [idx[k] + i for k in group for i in range(2)]
        totals = scores[rows, choices].sum(1)
        best = np.full(len(patterns), -1, dtype=int)
        np.maximum.at(best, ids, totals)
        table.append(best)
    other = np.sum(table, axis=0) - np.array(table)
    winners = other.argmax(1)
    allowed = {
        group: choices[ids == w] for group, w in zip(groups, winners, strict=True)
    }
    labels = ["".join(alphabet[i] for i in patterns[w]) for w in winners]
    return allowed, labels


def with_bars(copies, bars):
    return {
        k: r.encode(s.upper(), bars[i * 2 : i * 2 + 2] > 0) if s else None
        for i, (k, s) in enumerate(sorted(copies.items()))
    }


def main():
    overall = {}
    for photo, key, cat, base, args in cases():
        ops, alphabet, scores, bars, groups = args
        print(photo, alphabet)
        predictions = {"reuse+bars": with_bars(base["reuse"], bars)}
        for name, role in (("alphabet", None), ("conclusion", 2), ("first premise", 0)):
            rule, labels = neighbors(ops, alphabet, scores, groups, role)
            print(name, Counter(labels))
            predictions[name] = r.compose(*args, restrictions=rule)["proof"]
        for name, pred in predictions.items():
            c = tally(key, cat, pred)
            overall.setdefault(name, Counter()).update(c)
            print(name, dict(c))
            print(
                "changes from proof",
                [
                    (k, key[k], base["proof"][k], s)
                    for k, s in sorted(pred.items())
                    if s != base["proof"][k]
                ],
            )
        for name, pred in (
            ("proof", base["proof"]),
            ("conclusion", predictions["conclusion"]),
        ):
            triples = {k for g in groups for k in g}
            print(
                name,
                "in triples",
                sum(pred[k] == key[k] for k in triples),
                len(triples),
                "whole triples",
                sum(all(pred[k] == key[k] for k in g) for g in groups),
                len(groups),
            )
            print(
                "unseen letter",
                sorted(
                    k
                    for k, s in key.items()
                    if not set(r.terms(s.upper())) <= set(alphabet)
                ),
            )
            print("errors", [(k, s, pred[k]) for k, s in key.items() if s != pred[k]])
    for name, c in overall.items():
        print(name, dict(c))


if __name__ == "__main__":
    main()
