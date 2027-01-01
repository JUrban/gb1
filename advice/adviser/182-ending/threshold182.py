"""Exploratory check on old 4s and the repeated bound on page 101."""

import match182 as h


def check(train, text, pool):
    """Hold the 4 fixed. Test the old controls and each view of the bound."""
    refs = h.b.references(pool)
    four = pool.names.index("40.p2")
    twos = list(refs.values())
    old = [i for i, r in enumerate(train.marks) if r.digit == 4]
    calls = h.m.direct(train, pool, four, twos).mean(0)[old, h.m.CENTER, :, :3]
    ids = [i for i, r in enumerate(text.marks) if r.page == 101]
    if [text.marks[i].name for i in ids] != ["text03", "text08"]:
        raise ValueError("recheck the shared threshold")
    images = [text.samples[i * h.c.N + h.m.CENTER] for i in ids]
    scores = h.c.a.scores(images, [*twos, pool.fours[four]])
    # Similarity to 4 minus similarity to 2, for each view on each line.
    margin = scores[:, :, -1:] - scores[:, :, :-1]
    return list(refs), [train.marks[i] for i in old], calls, margin


def report(names, marks, calls, margin):
    print("Earlier 4s, right wrong skip (%) with each candidate for 2")
    for mark, values in zip(marks, calls, strict=True):
        print(mark.page, mark.name)
        for name, row in zip(names, values, strict=True):
            print(name, (100 * row).round(3))
    print("4 minus 2, square and aspect-preserving, on 101.03, 101.08 and mean")
    for i, name in enumerate(names):
        v = margin[:, :, i]
        print(name, v[:, 0].round(5), v[:, 1].round(5), v.mean(1).round(5))


if __name__ == "__main__":
    train, text, _, pool = h.c.inputs()
    report(*check(train, text, pool))
