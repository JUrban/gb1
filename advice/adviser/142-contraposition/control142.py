"""Post-score checks for the explanation of the 51.12a correction."""

from collections import Counter
from contextlib import redirect_stdout
from io import StringIO

import numpy as np

import match142 as m
from match142 import shift, t
from score142 import example_scores, replacements


def compare(d, proofs, links, logits, evidence):
    visual = logits[t.OPEN]
    local, paired, _, _ = m.combine(visual, proofs, links, evidence)
    cleared = local * (evidence > 0)
    fallback = cleared.copy()
    for proof in proofs:
        if invalid(cleared, [proof]):
            fallback[proof.idx] = local[proof.idx]
    symmetric = paired.copy()
    for link in links:
        if any(
            (evidence[i] > 0) != (evidence[j] > 0)
            for i, j in m.slots_for(link.pairs, d.slots)
        ):
            symmetric[link.idx] = local[link.idx]
    raw, with_pair, _, _ = m.combine(logits[t.e.BASE], proofs, links, evidence)
    return {
        "local": local,
        "pair": paired,
        "clear": cleared,
        "fallback": fallback,
        "symmetric": symmetric,
        "original133": raw,
        "paired133": with_pair,
    }


def invalid(bits, proofs):
    return sum(not (p.options == bits[p.idx]).all(1).any() for p in proofs)


def clear_hidden(d, pred):
    pos = {slot: i for i, slot in enumerate(d.slots)}
    return {
        k: m.encode(
            s.upper(),
            [
                c.islower() and d.extra[pos[k, j], 1] > 0
                for j, c in enumerate(m.terms(s))
            ],
        )
        for k, s in pred.items()
    }


def main():
    d = t.collect(shift.long_lines(3))[0]
    coords, _, pages, proofs, _, links = m.setup(d)
    out = compare(d, proofs, links, d.scores, d.extra[:, 1])
    for name, bits in out.items():
        print(
            name,
            shift.counts(bits, d.y, proofs),
            "invalid",
            invalid(bits, proofs),
            "errors",
            [d.slots[i] for i in np.flatnonzero(bits != d.y)],
        )
    with redirect_stdout(StringIO()):
        truth, preds = example_scores(d.slots, d.photos, d.scores)
    for pred in preds[t.OPEN]:
        new = clear_hidden(d, pred)
        print(
            "hidden clear",
            sum(s == truth[k] for k, s in new.items()),
            [(k, pred[k], new[k], truth[k]) for k in truth if new[k] != pred[k]],
        )
    for i, donors, y in replacements(d, proofs, links, pages):
        for j in donors:
            z = d.extra[:, 1].copy()
            z[i] = z[j]
            scores = {name: s.copy() for name, s in d.scores.items()}
            for s in scores.values():
                s[i] = s[j]
            pred = compare(d, proofs, links, scores, z)
            print(
                "replacement",
                d.slots[i],
                d.slots[j],
                {k: int((v != y).sum()) for k, v in pred.items()},
            )
    images = shift.pages()
    train = t.design(*shift.extract(images, coords, d, None))
    results = {k: [] for k in out}
    unique = Counter()
    for seed in range(141000, 141100):
        x, z = shift.extract(images, coords, d, seed)
        scores = shift.predict(d, train, x, z)
        shifted = compare(d, proofs, links, scores, z[:, 1])
        for a, b in (("pair", "fallback"), ("fallback", "pair")):
            unique[a] += int(((shifted[a] == d.y) & (shifted[b] != d.y)).sum())
        for k, v in shifted.items():
            results[k].append([*shift.counts(v, d.y, proofs), invalid(v, proofs)])
    print("correct only by one of the two", dict(unique))
    for k, rows in results.items():
        b = "original133" if k.endswith("133") else "local"
        delta = np.array(rows)[:, 0] - np.array(results[b])[:, 0]
        print(
            k,
            "means",
            np.mean(rows, axis=0),
            "change",
            sorted(Counter(map(int, delta)).items()),
            "invalid runs",
            sum(row[-1] > 0 for row in rows),
        )


if __name__ == "__main__":
    main()
