"""Same target crops and draws for every use of an ending. See plan.md."""

import numpy as np

import match182 as h

m = h.m


def aggregate(marks, photos, rates):
    """Center and shift mean by example. Weight trials equally within each group."""
    groups = m.groups(marks)
    [note] = [
        i for i in groups["four"] if (marks[i].page, marks[i].name) == (5, "text07")
    ]
    others = [i for i in groups["four"] if i != note]

    def group(indices):
        rows = []
        for page in m.LIST:
            keep = [i for i in indices if photos[marks[i].page] != photos[page]]
            rows.append(rates[keep].mean(0))
        return np.mean(rows, axis=0)

    merged = np.concatenate(
        [
            group(groups["list"]),
            group(groups["four"])[..., :3],
            rates[note, ..., :3],
            group(others)[..., :3],
        ],
        axis=-1,
    )
    return 100 * np.stack([merged[m.CENTER], merged.mean(0)], axis=1)


def evaluate(ends, refs):
    _, text, photos, pool = h.c.inputs()
    old = h.b.references(pool)
    if list(old) != list(refs):
        raise ValueError("check candidate order")
    examples = [*ends, *refs.values()]
    for x, y in zip(examples, [*pool.endings[2], *old.values()], strict=True):
        np.testing.assert_array_equal(x, y)
    calls = m.direct(text, pool, pool.names.index("40.p2"), examples).mean(0)
    return aggregate(text.marks, photos, calls), text.marks, calls


def concordance(similarity, utility):
    """Count wins and ties over the 28 competing pairs for each source."""
    i, j = np.triu_indices(len(utility), 1)
    a = similarity[..., i] - similarity[..., j]
    b = utility[i] - utility[j]
    ties = (abs(a) <= h.TOL) | (abs(b) <= h.TOL)
    return np.sum((a * b > 0) & ~ties, axis=-1), ties.sum(axis=-1)


def omit17(refs, scores):
    """Exploratory exclusion after observing the control failures on 47.03."""
    candidates = scores.copy()
    candidates[..., list(refs).index("p17")] = -np.inf
    return (candidates >= candidates.max(-1, keepdims=True) - h.TOL).argmax(-1)


def report(refs, scores, picks, table, marks, calls):
    n = len(h.PAGES)
    direct, bank = table[:n], table[n:]
    chosen, reflected = bank[picks]
    wins, ties = concordance(scores, bank[:, 0, 0])
    print(
        "Center list right, all 4 right, 5.07 right, other 4 right. Pairs won and tied out of 28."
    )
    for i, page in enumerate(h.PAGES):
        print(
            page,
            "direct",
            direct[i, 0, [0, 4, 7, 10]].round(3),
            list(refs)[picks[0, i]],
            chosen[i, 0, [0, 4, 7, 10]].round(3),
            wins[0, i],
            ties[0, i],
        )
    print(
        "Pair agreement incl. half ties, original and reflected (%)",
        (100 * (wins + ties / 2).mean(1) / 28).round(3),
    )
    print("Right wrong skip [calls of 4 on list] by group: list, 4, 5.07, other 4")
    methods = {
        "direct": direct.mean(0),
        "nearest": chosen.mean(0),
        "random": bank.mean(0),
        "peer": bank[list(refs).index("p1")],
        "reflected": reflected.mean(0),
    }
    for label, x in methods.items():
        for placement, row in zip(("center", "shifts"), x, strict=True):
            print(label, placement, *row.round(3))
    filtered = omit17(refs, scores[0])
    print("Excluding p17", *np.array(list(refs))[filtered])
    print("Filtered center", *bank[filtered, 0].mean(0).round(3))
    print(
        "Uniform excluding p17",
        *np.delete(bank[:, 0], list(refs).index("p17"), axis=0).mean(0).round(3),
    )
    print("True 4s at center, source mean and each nearest choice: right wrong skip")
    for i in m.groups(marks)["four"]:
        r = marks[i]
        v = 100 * calls[i, m.CENTER, :, :3]
        print(
            r.page,
            r.name,
            "direct",
            v[:n].mean(0).round(3),
            "nearest",
            v[n + picks[0]].mean(0).round(3),
        )
        for j in np.unique(picks[0]):
            print(list(refs)[j], v[n + j].round(3))


if __name__ == "__main__":
    ends, refs = h.references()
    scores, picks = h.select(ends, refs)
    report(refs, scores, picks, *evaluate(ends, refs))
