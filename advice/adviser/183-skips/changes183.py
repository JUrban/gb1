"""Follow up on the three 4s for which minimizing skips selected position 17 alone."""

import numpy as np

import skips183 as s

# isort: split
import paired177


def transitions(samples, pool, masks, pos):
    """For the same 8, change a uniform other 2 into position 17.

    Rows and columns are ordered as 4, 2, 8, skip. Average sources of
    8 equally, then ending/formula draws uniformly within each source.
    """
    out = np.zeros((len(samples), len(pool.fours), 4, 4))
    categories = np.array([4, 2, 8, 0])
    for refs, digits in pool.banks:
        eights = [x for x, d in zip(refs, digits, strict=True) if d == 8]
        votes = []
        for two in masks:
            fixed = pool._replace(endings={2: [two], 8: pool.endings[8]})
            bank = ([two, *eights], np.array([2] + [8] * len(eights)))
            votes.append(paired177.draws(samples, fixed, bank))
        for row, draws in zip(out, zip(*votes, strict=True), strict=True):
            # Repeated indices resolve an exact size tie between identical 2s.
            calls = np.stack([v[0] for v in draws])
            old = np.delete(calls, pos, axis=0)
            for i, before in enumerate(categories):
                for j, after in enumerate(categories):
                    row[:, i, j] += ((old == before) & (calls[pos] == after)).mean(
                        axis=(0, 2)
                    ) / len(pool.banks)
    return out


def controls(train, text):
    return [
        (r, x)
        for data, page in ((train, 47), (text, 101))
        for r, x in zip(data.marks, data.samples[s.m.CENTER :: s.c.N], strict=True)
        if r.page == page and r.digit == 4
    ]


if __name__ == "__main__":
    train, text, photos, pool = s.c.inputs()
    refs = s.b.references(pool)
    pos = list(refs).index("p17")
    items = controls(train, text)
    changes = transitions([x for r, x in items], pool, list(refs.values()), pos)
    for name in ("35", "40.p6", "40.p7", "40.p2"):
        print(name, "other 2 -> p17. Rows and columns 4, 2, 8, skip (%)")
        for (r, _), value in zip(
            items, changes[:, pool.names.index(name)], strict=True
        ):
            print(r.page, r.name, (100 * value).round(3))
        print(
            "Mean on 47", (100 * changes[:2, pool.names.index(name)].mean(0)).round(3)
        )
    idx = [pool.names.index(k) for k in ("35", "40.p6", "40.p7")]
    for name, values in (("47", changes[:2]), ("101", changes[2:])):
        print(name, "three choices mean", (100 * values[:, idx].mean((0, 1))).round(3))
