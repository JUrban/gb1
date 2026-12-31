"""Spend one labeled 2 on choosing the 4 or use it directly. See plan.md."""

import sys
from pathlib import Path
from typing import NamedTuple

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "177-choice"))
import choice177 as c

LIST = (3, 7, 17, 53, 66, 76, 79, 108)
METHODS = ("baseline", "reselect", "direct", "subscript")
CENTER = c.t.CENTER


class Trial(NamedTuple):
    page: int
    selected: str
    marks: list
    # Method × bank × mark × placement × (right, wrong, skip, call 4)
    scores: np.ndarray


def direct(queries, pool, four, twos):
    """Use each supplied 2 in turn. Only the example of 8 varies by draw."""
    masks = queries.samples
    digits = np.repeat([r.digit for r in queries.marks], c.N)
    two = c.a.scores(masks, twos)
    fixed = c.a.scores(masks, [pool.fours[four]])
    geo = np.stack([c.s.measurements(x) for x in masks])
    ends = pool.endings[8]
    out = []
    for refs, labels in pool.banks:
        options = ends + [refs[j] for j in np.flatnonzero(labels == 8)]
        v = np.stack([c.s.measurements(x) for x in options])
        weights = c.s.weights(geo, v[: len(ends)], v[len(ends) :])[-1]
        calls = c.s.winners([two, fixed, c.a.scores(masks, options)])[:, :, 0, :]
        events = [
            calls == digits[:, None, None],
            (calls != 0) & (calls != digits[:, None, None]),
            calls == 0,
            calls == 4,
        ]
        rates = np.stack(
            [np.einsum("qte,qe->qt", event, weights) for event in events], axis=-1
        )
        out.append(rates.reshape(len(queries.marks), c.N, len(twos), 4))
    return np.stack(out)


def controls(train, photos):
    """Equal weight for each photograph, then each 2 within it."""
    indices = [i for i, r in enumerate(train.marks) if r.digit == 2]
    sources = [photos[train.marks[i].page] for i in indices]
    weights = [1 / (len(set(sources)) * sources.count(p)) for p in sources]
    return [train.samples[i * c.N + CENTER] for i in indices], weights


def trials(train, text, photos, pool):
    fit = c.read(train, pool)
    candidates = np.arange(len(pool.fours))
    base = c.choose(c.rates(train.marks, photos, fit), candidates)
    subs, weights = controls(train, photos)
    original = c.read(text, pool)
    for page in LIST:
        (donor,) = [
            i for i, r in enumerate(text.marks) if r.page == page and r.digit == 2
        ]
        keep = [i for i, r in enumerate(text.marks) if photos[r.page] != photos[page]]
        marks = [text.marks[i] for i in keep]
        queries = c.Queries(
            marks, [x for i in keep for x in text.samples[i * c.N : (i + 1) * c.N]]
        )
        updated = c.rates(
            train.marks + [text.marks[donor]],
            photos,
            np.concatenate((fit, original[:, [donor]]), axis=1),
        )
        chosen = c.choose(updated, candidates)
        twos = [text.samples[c.N * donor + CENTER], *subs]
        use = direct(queries, pool, base, twos)
        old = original[:, keep]
        scores = np.stack(
            [
                old[:, :, :, base],
                old[:, :, :, chosen],
                use[:, :, :, 0],
                np.average(use[:, :, :, 1:], axis=3, weights=weights),
            ]
        )
        yield Trial(page, pool.names[chosen], marks, scores)


def groups(marks):
    return {
        "list": [i for i, r in enumerate(marks) if r.digit == 2 and r.page in LIST],
        "four": [i for i, r in enumerate(marks) if r.digit == 4],
        "inline2": [i for i, r in enumerate(marks) if r.page == 89],
        "eight": [i for i, r in enumerate(marks) if r.digit == 8],
    }


def summary(trial, group, *, shift=False, bank=None):
    idx = groups(trial.marks)[group]
    if not idx:
        return None
    table = trial.scores[:, :, idx]
    x = table.mean(axis=3) if shift else table[:, :, :, CENTER]
    return (x.mean(axis=1) if bank is None else x[:, bank]).mean(axis=1)


def report(rows):
    print("donor / chosen 4 / n list / n four / list right, list false 4, four right")
    print("method order", *METHODS)
    for row in rows:
        idx = groups(row.marks)
        two = summary(row, "list")
        four = summary(row, "four")
        print(
            row.page,
            row.selected,
            len(idx["list"]),
            len(idx["four"]),
            *(np.round(100 * v, 2) for v in (two[:, 0], two[:, 3], four[:, 0])),
        )
    for view in ({}, {"shift": True}, {"bank": 0}, {"bank": 1}):
        print(view or "center", "right wrong skip call4 %")
        for group in groups(rows[0].marks):
            values = [summary(row, group, **view) for row in rows]
            included = [v for v in values if v is not None]
            print(group, len(included))
            for method, v in zip(METHODS, np.mean(included, axis=0), strict=True):
                print(method, (100 * v).round(3))


if __name__ == "__main__":
    report(list(trials(*c.inputs())))
