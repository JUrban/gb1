"""Locate a 2 using an entire two-digit box, with and without a count promise."""

import json
import sys
from pathlib import Path
from typing import NamedTuple

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "185-numbers"))
import numbers185 as n

ink = n.ink
FIXED = "40.03a"
RULES = ("closer2", "margin", "agree", "opposite")
TOL = 1e-10
SKIP = -1


class Box(NamedTuple):
    page: int
    row: int
    label: str
    bounds: tuple


def inventory(photos):
    boxes = [Box(*b) for b in n.inventory(photos)]
    for line in (HERE.parent / "162-count/matrix.tsv").read_text().splitlines():
        page, row, num, *bounds = line.split()
        if len(num) == 2 and "2" not in num:
            boxes.append(Box(int(page), int(row), num, tuple(map(int, bounds))))
    return sorted(boxes, key=lambda b: (b.page, b.row, b.bounds[0]))


def inputs():
    cv2.setNumThreads(1)
    photos = ink.f.pages()
    boxes = inventory(photos)
    wanted = {35, 40} | {b.page for b in boxes}
    manifest = json.loads((ink.f.ROOT / "annotations/pages_manifest.json").read_text())
    records = [r for r in manifest if r["page"] in wanted]
    if (
        len(wanted) != 7
        or len(records) != 7
        or len({r["photo"] for r in records}) != 7
        or any(r["photo"] != photos[r["page"]] for r in records)
    ):
        raise ValueError("need seven distinct development photographs")
    pages = {
        r["page"]: ink.ink_mask(ink.darkness(ink.from_original(r))) for r in records
    }

    def reference(page, bounds):
        return n.c.t.s.views(pages[page], bounds, (0, 0))[0][1]

    one = reference(35, n.c.t.s.x.r.boxes()[0])
    twos = {
        key: reference(40, bounds) for key, bounds in n.e.s.b.f.names_boxes().items()
    }
    views = []
    for b in boxes:
        x, y, u, v = b.bounds
        _, cuts = n.split(pages[b.page][y:v, x:u])
        views.append(cuts)
    return boxes, views, one, twos


def side(difference):
    """A positive difference favors the right side."""
    return np.select([difference < -TOL, difference > TOL], [0, 1], default=SKIP)


def decide(similarity):
    """View × box × side × example. Column 0 is the 1. Others are candidate 2s."""
    two = similarity[..., 1:]
    margin = two - similarity[..., :1]
    diff = two[:, :, 1] - two[:, :, 0]
    forced = side(diff.mean(0))
    relative = side((margin[:, :, 1] - margin[:, :, 0]).mean(0))
    votes = side(diff)
    agree = np.where(votes[0] == votes[1], votes[0], SKIP)
    positive = (margin > TOL).all(axis=0)
    negative = (margin < -TOL).all(axis=0)
    opposite = np.select(
        [positive[:, 0] & negative[:, 1], negative[:, 0] & positive[:, 1]],
        [0, 1],
        default=SKIP,
    )
    return np.stack([forced, relative, agree, opposite], axis=-1)


def locate(pairs, one, twos):
    """No locations, page identities or labels enter the comparisons."""
    scores = n.c.a.scores([im for pair in pairs for im in pair], [one, *twos])
    return decide(scores.reshape(2, len(pairs), 2, len(twos) + 1))


def trials(views, one, twos):
    """Use controls in the same batch. All subsets use the identical reader."""
    result = {}
    for key in (0, -2, 2, "parts"):
        eligible = np.array([key in v for v in views])
        pairs = [v[key] for v in views if key in v]
        calls = np.full((len(views), len(twos), len(RULES)), SKIP)
        calls[eligible] = locate(pairs, one, twos)
        result[key] = calls
    parts = np.array(["parts" in v for v in views])
    result["fallback"] = np.where(parts[:, None, None], result["parts"], result[0])
    return parts, result


def truth(boxes):
    return np.array(
        [b.label.index("2") if b.label.count("2") == 1 else SKIP for b in boxes]
    )


def counts(labels, calls):
    """Reference × rule × (right position, wrong position, pass, false single)."""
    single = labels[:, None, None] != SKIP
    correct = calls == labels[:, None, None]
    took = calls != SKIP
    return np.stack(
        [single & correct, single & ~correct & took, single & ~took, ~single & took],
        axis=-1,
    ).sum(0)


def report(boxes, views, one, twos):
    target = truth(boxes)
    parts, results = trials(views, one, list(twos.values()))
    k = list(twos).index(FIXED)
    print("rules", *RULES)
    print("counts: correct, wrong, pass on singles, and side calls on controls")

    def line(key, mask, calls):
        t = target[mask]
        table = counts(t, calls[mask])
        print(
            key,
            "single",
            sum(t != SKIP),
            "control",
            sum(t == SKIP),
            "right guess",
            sum(t == 1),
        )
        print("fixed", table[k].tolist())
        print("random", table.mean(0).tolist())

    all_boxes = np.ones(len(boxes), dtype=bool)
    for key in (0, -2, 2, "fallback"):
        line(key, all_boxes, results[key])
    line("same subset straight", parts, results[0])
    line("separate components", parts, results["parts"])
    for page in sorted({b.page for b in boxes}):
        line(f"page {page}", np.array([b.page == page for b in boxes]), results[0])
    for number in sorted({b.label for b in boxes}):
        line(number, np.array([b.label == number for b in boxes]), results[0])
    for name, row in zip(twos, counts(target, results[0]), strict=True):
        print(name, row.tolist())

    def code(x):
        return "".join({0: "L", 1: "R", SKIP: "."}[i] for i in x)

    print(
        "page row left label, centered/left shift/right shift/component (dash if unavailable)"
    )
    for j, box in enumerate(boxes):
        print(
            box.page,
            box.row,
            box.bounds[0],
            box.label,
            *(
                code(results[key][j, k]) if key in views[j] else "-"
                for key in (0, -2, 2, "parts")
            ),
        )


if __name__ == "__main__":
    report(*inputs())
