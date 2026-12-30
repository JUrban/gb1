"""Compare whole readings using only source and instruction letter examples."""

import sys
from pathlib import Path

import numpy as np

from solve151 import cases, f

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "148-repetition"))
import pairs148 as p


def positions(page, source, operands, hypotheses):
    points = [
        list(map(int, line.split()))
        for line in (HERE / "points.tsv").read_text().splitlines()
    ]
    photos = f.pages()
    sites = [p.r.Site(photos[q], q, r, x, y) for q, r, x, y in points if q == page]
    names = np.array(list(source + operands))
    choices = np.array([list(v) for v in hypotheses.values()])
    rows = [9, 10, 12] if page == 62 else [20, 21, 23]
    if [s.row for s in sites] != np.repeat(
        rows, [len(source), len(operands), choices.shape[1]]
    ).tolist():
        raise ValueError("gallery or target size changed")
    gallery, target = sites[: len(names)], sites[len(names) :]
    return gallery, target


def matching(pages, page, target, hypotheses, donor, gallery, source, operands):
    if (page != donor) != (target[0].photo != gallery[0].photo):
        raise ValueError("photo overlap")
    choices = np.array([list(v) for v in hypotheses.values()])
    names = np.array(list(source + operands))
    active = np.flatnonzero((choices != choices[0]).any(axis=0))
    ink = p.ink
    xs = np.array([s.x // 2 for s in gallery])
    images = np.concatenate(
        [ink.p.patches(gallery, pages, xs + i) for i in range(-2, 3)]
    )
    models = {
        "pooled": np.ones(len(names), bool),
        "source": np.arange(len(names)) < len(source),
        "cue": np.arange(len(names)) >= len(source),
    }
    if donor != page:
        models = {"transfer": models["pooled"]}
    print(page, "from", donor, "slots", active + 1, "options", *hypotheses)
    for dx in (0, -8, 8):
        base = ink.p.patches(target, pages, np.array([(s.x + dx) // 2 for s in target]))
        scores = sum(ink.scores(base, images, v) for v in ("full", "centre"))
        scores = scores.reshape(len(target), 5, len(gallery)).mean(1) / 2
        scores /= ink.c.r.optical.reader.SCALE
        for tag, keep in models.items():
            if not set(choices[:, active].ravel()) <= set(names[keep]):
                continue
            ranked = np.array(
                [
                    [scores[j, keep & (names == pred[j])].mean() for j in active]
                    for pred in choices
                ]
            )
            if not np.isfinite(ranked).all():
                raise ValueError("bad match")
            yield dx, tag, active, ranked, choices


def describe(dx, tag, active, ranked, choices, page):
    # The last hypothesis versus the opposite letter, without target keys.
    print(
        dx,
        tag,
        "means",
        ranked.mean(1).round(5),
        "last vs best different name",
        np.array(
            [
                ranked[-1, j] - ranked[choices[:, k] != choices[-1, k], j].max()
                for j, k in enumerate(active)
            ]
        ).round(5),
    )
    # Post hoc. Remove the outer z, then all declarations.
    if page == 94:
        print(
            "no first",
            ranked[:, active != 0].mean(1).round(5),
            "only arguments",
            ranked[:, active >= 3].mean(1).round(5),
        )


def run():
    data = {
        page: (source, operands, options)
        for page, source, operands, options, _, _ in cases()
    }
    sites = {page: positions(page, *args) for page, args in data.items()}
    pages = p.ink.p.placement.masks(
        [s for pair in sites.values() for group in pair for s in group]
    )
    for transfer in (False, True):
        for page, (_, _, options) in data.items():
            for donor, (source, operands, _) in data.items():
                if (page != donor) == transfer:
                    for result in matching(
                        pages,
                        page,
                        sites[page][1],
                        options,
                        donor,
                        sites[donor][0],
                        source,
                        operands,
                    ):
                        yield page, donor, result


if __name__ == "__main__":
    for page, donor, result in run():
        describe(*result, page)
