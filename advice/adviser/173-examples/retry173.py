"""Exploratory. Consult the added 2 only on a pass. Shift the source box too."""

import numpy as np

import study173 as a


def sweep(pages, marks):
    s = a.s
    query = [r for r in marks if r.page in (39, 40)]
    donors = a.sources(marks)
    refs = a.examples(pages, donors[0])[:3]
    refs += [s.x.tight(pages[r.page], r.box, sh) for r in donors for sh in s.SHIFTS]
    crops = [s.views(pages[r.page], r.box, sh)[0][1] for r in query for sh in s.SHIFTS]
    raw = a.scores(crops, refs)
    old = a.vote(raw[:, :, :3]).reshape(len(query), -1)
    values = np.broadcast_to(
        raw[:, :, :3, None], (*raw.shape[:2], 3, len(refs) - 3)
    ).copy()
    values[:, :, 0, :] = np.maximum(raw[:, :, 0, None], raw[:, :, 3:])
    choices = a.vote(values.swapaxes(-1, -2))
    added = choices.reshape(len(query), len(s.SHIFTS), len(donors), len(s.SHIFTS))
    retry = np.where(old[:, :, None, None] == 0, added, old[:, :, None, None])
    return query, donors, old, added, retry


def support(query, donors, old, retry):
    """Exact range of distinct supporting examples for each unresolved crop.

    Use the five twos on 29.20–21. Each example can shift independently,
    so minimize or maximize its binary vote before adding across examples.
    """
    selected = [d.name.startswith(("29.20", "29.21")) for d in donors]
    if sum(selected) != 5:
        raise ValueError("check formula sources")
    votes = retry[:, :, selected, :] == 2
    lo = votes.all(axis=-1).sum(axis=-1)
    hi = votes.any(axis=-1).sum(axis=-1)
    for r, first, lower, upper in zip(query, old, lo, hi, strict=True):
        missing = first == 0
        if missing.any():
            yield r, lower[missing], upper[missing]


def report(query, donors, old, added, retry):
    target = np.array([r.digit == 2 and r.name.startswith("p") for r in query])
    negative = np.array([r.digit != 2 for r in query])
    truth = np.array([r.digit for r in query])[:, None]
    center = list(a.s.SHIFTS).index((0, 0))
    for name, answers in (("add", added), ("retry", retry)):
        gain = ((answers[target] == 2) & (old[target, :, None, None] != 2)).sum(
            axis=(0, 1)
        )
        false = (answers[negative] == 2).sum(axis=(0, 1))
        lost = (
            (answers != truth[:, :, None, None]) & (old == truth)[:, :, None, None]
        ).sum(axis=(0, 1))
        kept = (answers[old == 2] == 2).all(axis=0)
        ok = (gain >= 15) & (false == 0) & kept
        print(
            name,
            "center gain/false/all correct lost, successes/25, gain range, false range, settings with false 2",
        )
        for j, d in enumerate(donors):
            print(
                d.name,
                gain[j, center],
                false[j, center],
                lost[j, center],
                ok[j].sum(),
                gain[j].min(),
                gain[j].max(),
                false[j].min(),
                false[j].max(),
                (false[j] > 0).sum(),
            )
        for r, ans in zip(query, answers, strict=True):
            if r.digit != 2 and (ans == 2).any():
                print(
                    "False 2",
                    r.name,
                    "at",
                    np.sum((ans == 2).any(axis=0)),
                    "source placements",
                )

    print("Mark, passes, min/max support from 29.20–21 across independent shifts")
    for r, lower, upper in support(query, donors, old, retry):
        print(r.name, len(lower), lower.min(), upper.max())


if __name__ == "__main__":
    report(*sweep(a.photos(), a.inventory()))
