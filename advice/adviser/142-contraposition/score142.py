"""Replay both real readings and single-site evidence replacements."""

from collections import Counter
from contextlib import redirect_stdout
from io import StringIO

import numpy as np

import match142 as m
from match142 import reader, shift, t

# isort: split
from score140 import example_scores


def compatible(pairs, d):
    return all(m.names(d.skeleton[a]) == m.names(d.skeleton[b]) for a, b in pairs)


def changes(before, after, d):
    return [
        (d.slots[i], int(before[i]), int(after[i]), int(d.y[i]))
        for i in np.flatnonzero(before != after)
    ]


def control(d, shapes, pages, proofs, scores):
    for reverse in (True, False):
        candidates, unique = m.matches(d.graph, pages, shapes, reverse)
        print(
            "Reversed",
            reverse,
            "distinct step pairs",
            len({ab for ab, _ in candidates}),
            "alignments",
            len(candidates),
            "unique",
            unique,
        )
        for ab, pairs in candidates:
            if not compatible(pairs, d):
                continue
            conflicts = [
                (d.slots[i], d.slots[j])
                for i, j in m.slots_for(pairs, d.slots)
                if d.y[i] != d.y[j]
            ]
            links = m.compile_links([pairs], proofs, d.skeleton, d.slots)
            old, new, _, ties = m.combine(scores, proofs, links, d.extra[:, 1])
            print(
                ab,
                pairs,
                "conflicts",
                conflicts,
                "ties",
                ties,
                "forced alone",
                changes(old, new, d),
            )


def replacements(d, proofs, links, pages):
    """Alter one true sign at a time, retaining only legal individual arguments."""
    for link in links:
        for i in link.idx:
            p = next(p for p in proofs if i in p.idx)
            y = d.y.copy()
            y[i] = 1 - y[i]
            if not (p.options == y[p.idx]).all(1).any():
                continue
            k, side = d.slots[i]
            letter = m.names(d.skeleton[k])[side]
            donors = [
                j
                for j, (h, s) in enumerate(d.slots)
                if s == side
                and pages[h] == pages[k]
                and m.names(d.skeleton[h])[s] == letter
                and d.y[j] == y[i]
            ]
            yield i, donors, y


def stress(d, proofs, links, pages):
    for i, donors, y in replacements(d, proofs, links, pages):
        print("opposite", d.slots[i], "donors", len(donors))
        for j in donors:
            scores = d.scores[t.OPEN].copy()
            scores[i] = scores[j]
            evidence = d.extra[:, 1].copy()
            evidence[i] = evidence[j]
            *pred, ties = m.combine(scores, proofs, links, evidence)
            print(
                " donor",
                d.slots[j],
                round(scores[i] / reader.SCALE, 3),
                round(evidence[i], 3),
                "ties",
                ties,
                "errors local/pair/veto",
                [[d.slots[h] for h in np.flatnonzero(v != y)] for v in pred],
            )


def without_names(d, groups, scores):
    # A requested example was removed in study 140 before assembling this dict.
    with redirect_stdout(StringIO()):
        truth, results = example_scores(d.slots, d.photos, d.scores)
    for pred in results[t.OPEN]:
        new, used = m.hidden(pred, groups, d.slots, scores)
        print(
            "hidden",
            len(truth),
            [sum(v[k] == s for k, s in truth.items()) for v in (pred, new)],
            "used",
            used,
            "changes",
            [(k, pred[k], new[k], truth[k]) for k in pred if pred[k] != new[k]],
        )
        print(
            "pair",
            [
                (k, pred.get(k))
                for group in groups
                for pair in group
                for k in pair
                if k in pred
            ],
        )


def placements(d, coords, proofs, links):
    images = shift.pages()
    x0, z0 = shift.extract(images, coords, d, None)
    train = t.design(x0, z0)
    counts = []
    frequency = Counter()
    for seed in [None, *range(141000, 141100)]:
        x, z = shift.extract(images, coords, d, seed)
        scores = shift.predict(d, train, x, z)[t.OPEN]
        if seed is None:
            np.testing.assert_array_equal(scores, d.scores[t.OPEN])
        *pred, ties = m.combine(scores, proofs, links, z[:, 1])
        if seed is None:
            continue
        counts.append([shift.counts(v, d.y, proofs) for v in pred])
        frequency["ties"] += ties
        for name, v in zip(("local", "pair", "veto"), pred, strict=True):
            a, b = [d.slots.index((k, 1)) for k in ("51.08b", "51.11b")]
            frequency[name, "distinct"] += int(v[a] != v[b])
            frequency[name, "correct contrast"] += int(v[a] == 0 and v[b] == 1)
            frequency[name, "all correct"] += int((v == d.y).all())
            for i in links[0].idx:
                frequency[name, d.slots[i]] += int(v[i] != d.y[i])
    values = np.asarray(counts)
    print("mean bar/formula/proof local,pair,veto", values.mean(0))
    for j in (1, 2):
        print(
            "compared to local",
            j,
            sorted(Counter(map(int, values[:, j, 0] - values[:, 0, 0])).items()),
        )
    print("shift detail", dict(frequency))


def main():
    d = t.collect(shift.long_lines(3))[0]
    coords, shapes, pages, proofs, groups, links = m.setup(d)
    scores = d.scores[t.OPEN]
    print("steps", len(d.graph), "components", len(proofs))
    control(d, shapes, pages, proofs, scores)
    for link in links:
        print("choices", link.options.tolist())
        for i in link.idx:
            print(d.slots[i], int(d.y[i]), scores[i] / reader.SCALE, d.extra[i, 1])
    *pred, ties = m.combine(scores, proofs, links, d.extra[:, 1])
    print("original", [shift.counts(v, d.y, proofs) for v in pred], "ties", ties)
    stress(d, proofs, links, pages)
    without_names(d, groups, scores)
    placements(d, coords, proofs, links)


if __name__ == "__main__":
    main()
