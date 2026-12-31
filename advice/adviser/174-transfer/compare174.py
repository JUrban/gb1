"""Same reader with matched and mismatched references. See comparison.md."""

from itertools import product

import numpy as np

import transfer174 as t

# isort: split
import second163


def groups(marks, photos, i):
    """Keep the whole query photograph out, including its other leaf."""
    candidates = [
        [
            j
            for j, r in enumerate(marks)
            if r.name == "end"
            and r.page not in t.FLAGGED
            and photos[r.page] != photos[marks[i].page]
            and r.digit == d
        ]
        for d in t.a.DIGITS
    ]
    if not all(candidates):
        raise ValueError("missing example class")
    return candidates


def matched(scores, groups):
    """Return all one-example choices, and the winner with all sources together."""
    triples = np.array(list(product(*groups)))
    one = t.a.vote(scores[:, :, triples])
    pooled = t.a.vote(np.stack([scores[:, :, g].max(axis=-1) for g in groups], axis=-1))
    return one, pooled[:, None]


def outcomes(calls, digit):
    return np.stack(
        [calls == digit, (calls != digit) & (calls != 0), calls == 0], axis=-1
    ).mean(axis=1)


def compare(marks, pages):
    photos = t.ink.f.pages()
    queries = list(t.crops(marks, pages))
    folios = second163.folio_bank(photos)
    fixed = t.examples(pages)[:3] + [folios[d - 1] for d in t.a.DIGITS]
    n = len(t.SHIFTS)
    # Similarities are pairwise. Only eligible columns are used in matched().
    refs = queries[t.CENTER :: n]
    raw = t.a.scores(queries, fixed + refs)
    tally = []
    for i, r in enumerate(marks):
        block = raw[:, i * n : (i + 1) * n, :]
        calls = [t.a.vote(block[:, :, j : j + 3])[:, None] for j in (0, 3)]
        calls.extend(matched(block[:, :, 6:], groups(marks, photos, i)))
        tally.append([outcomes(c, r.digit) for c in calls])
    return np.array(tally)


def report(marks, table):
    print("Expected number of marks right, wrong, skipped")
    for group, mask in (
        ("end", [r.name == "end" for r in marks]),
        ("formula", [r.name != "end" for r in marks]),
    ):
        print(group, "marks", sum(mask))
        totals = table[mask].sum(axis=0)
        for name, values in zip(
            ("definitions", "single", "triple", "pooled"), totals, strict=True
        ):
            print(
                name,
                "center",
                values[t.CENTER].round(3),
                "mean",
                values.mean(axis=0).round(3),
            )
        for digit in t.a.DIGITS:
            rows = [i for i, r in enumerate(marks) if mask[i] and r.digit == digit]
            if rows:
                counts = table[rows, :, :, 0].sum(axis=0)
                print(digit, len(rows), "right at center", counts[:, t.CENTER].round(3))


if __name__ == "__main__":
    marks, pages = t.inputs()
    report(marks, compare(marks, pages))
