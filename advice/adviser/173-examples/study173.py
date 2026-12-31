"""Add one denominator from a different photograph to the study 172 reader."""

import json
import sys
from pathlib import Path
from typing import NamedTuple

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "172-hidden"))
import first172 as f

b, m, s = f.b, f.m, f.s
ink = m.f.d.l.a.ink
DIGITS = np.array([2, 4, 8])


def photos():
    cv2.setNumThreads(1)
    allowed = ink.f.pages()
    records = json.loads((ink.f.ROOT / "annotations/pages_manifest.json").read_text())
    wanted = {29, 30, 35, 39, 40}
    chosen = [r for r in records if r["page"] in wanted]
    if (
        len(chosen) != len(wanted)
        or {r["page"] for r in chosen} != wanted
        or any(allowed.get(r["page"]) != r["photo"] for r in chosen)
        or len({r["photo"] for r in chosen}) != len(wanted)
    ):
        raise ValueError("need five distinct development photographs")
    return {r["page"]: ink.ink_mask(ink.darkness(ink.from_original(r))) for r in chosen}


class Mark(NamedTuple):
    page: int
    name: str
    box: tuple
    digit: int


def inventory():
    twos = []
    for line in (HERE / "examples.tsv").read_text().splitlines()[1:]:
        name, *bounds = line.split()
        twos.append(Mark(int(name[:2]), name, tuple(map(int, bounds)), 2))
    prior = m.f.boxes()[0]
    controls = [Mark(39, f"39.17d{d}", tuple(prior[17, d]), d) for d in (4, 8)]
    boxes = m.boxes()
    table = [
        Mark(40, f"p{j + 1}", tuple(boxes[j + 24]), m.f.DENS[b.h.KEY[j]])
        for j in m.CLEAR
    ]
    return table + controls + twos


def sources(marks):
    return [r for r in marks if r.page in (29, 30)]


def examples(pages, donor):
    return [s.x.tight(pages[35], s.x.r.boxes()[i], (0, 0)) for i in (1, 3, 7)] + [
        s.x.tight(pages[donor.page], donor.box, (0, 0))
    ]


def scores(masks, refs):
    def features(items, keep):
        return np.stack([s.r.descriptor(im, keep) for im in items])

    return np.stack([features(masks, k) @ features(refs, k).T for k in (False, True)])


def vote(values):
    """Collapse examples within a class before checking for between-class ties."""
    win = values.argmax(axis=-1)
    unique = (values >= values.max(axis=-1, keepdims=True) - b.h.q.TOL).sum(
        axis=-1
    ) == 1
    return np.where(unique.all(axis=0) & (win[0] == win[1]), DIGITS[win[0]], 0)


def read(pages, query, donor):
    if donor.page in {r.page for r in query} or any(r.page == 35 for r in query):
        raise ValueError("training photograph in query")
    crops = [s.views(pages[r.page], r.box, sh)[0][1] for r in query for sh in s.SHIFTS]
    raw = scores(crops, examples(pages, donor))
    original = raw[:, :, :3]
    replace = raw[:, :, [3, 1, 2]]
    return {
        mode: vote(values).reshape(len(query), len(s.SHIFTS))
        for mode, values in (
            ("base", original),
            ("add", np.maximum(original, replace)),
            ("replace", replace),
        )
    }


def counts(votes):
    return tuple(map(int, np.bincount(votes.ravel(), minlength=9)[[2, 4, 8, 0]]))


def report(query, results):
    base = results["base"]
    table = np.array([r.name.startswith("p") for r in query])
    positive = np.array([r.digit == 2 for r in query])
    target = table & positive
    for mode, ans in results.items():
        old, new = base[target] == 2, ans[target] == 2
        gain, loss = int((~old & new).sum()), int((old & ~new).sum())
        false = int((ans[~positive] == 2).sum())
        print(
            mode,
            "recovered/lost/false",
            gain,
            loss,
            false,
            "success",
            gain >= 15 and loss == false == 0,
        )
        for group, mask in (
            ("target", target),
            ("4", [r.digit == 4 for r in query]),
            ("8", [r.digit == 8 for r in query]),
            ("40.03", positive & ~table & [r.page == 40 for r in query]),
            ("other page", [r.page in (29, 30) for r in query]),
        ):
            print(group, *counts(ans[mask]))
        for r, before, after in zip(query, base, ans, strict=True):
            if r.name in ("p5", "p17", "p23") or not np.array_equal(before, after):
                print(r.name, *counts(before), "->", *counts(after))


if __name__ == "__main__":
    pages = photos()
    marks = inventory()
    print("Counts in order 2, 4, 8, pass")
    for donor in sources(marks):
        print("Source", donor.name)
        query = [r for r in marks if r.page != donor.page]
        report(query, read(pages, query, donor))
