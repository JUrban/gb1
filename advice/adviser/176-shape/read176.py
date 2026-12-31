"""Vary only the choice of example for 4. See plan.md."""

import json
import re
import sys
from pathlib import Path

import numpy as np

import shape176 as h

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "175-size"))
import select175 as s

t, a = s.t, s.a
MODES = ("size", "slant", "bar", "shape", "formula")


def inventory(photos):
    blocked = {photos[p] for p in (35, 39, 40)}
    wanted = [
        (p, row, int(digit))
        for (p, row), (layer, line) in t.ink.f.rows(photos).items()
        if layer == "T" and photos[p] not in blocked
        for digit in re.findall(r"(?<!\d)[248](?!\d)", re.sub(r"\$[^$]*\$", " ", line))
    ]
    wanted.remove((8, 2, 2))  # See locations.md
    rows = [
        list(map(int, x.split()))
        for x in (HERE / "boxes.tsv").read_text().splitlines()[1:]
    ]
    if sorted(wanted) != [tuple(x[:3]) for x in rows] or len(rows) != 20:
        raise ValueError("recheck text locations")
    return [a.Mark(p, f"text{row:02}", tuple(box), d) for p, row, d, *box in rows]


def inputs():
    marks, photos, samples, banks = s.inputs()
    fresh = inventory(photos)
    needed = {r.page for r in fresh}
    pages = {}
    ink = t.ink
    for rec in json.loads((ink.f.ROOT / "annotations/pages_manifest.json").read_text()):
        p = rec["page"]
        if p in needed:
            if photos[p] != rec["photo"] or p in pages:
                raise ValueError("check development photographs")
            pages[p] = ink.ink_mask(ink.darkness(ink.from_original(rec)))
    return marks + fresh, photos, samples + list(t.crops(fresh, pages)), banks


def run(marks, photos, samples, banks):
    """Return mark × method × shift × (right, wrong, skip, call 4, use formula 4)."""
    n = len(t.SHIFTS)
    centers = samples[t.CENTER :: n]
    size = np.stack([s.measurements(x) for x in samples])
    shape = np.stack([h.features(x) for x in samples])
    for bank, (refs, labels) in zip(s.BANKS, banks, strict=True):
        rsize = np.stack([s.measurements(x) for x in refs])
        rshape = np.stack([h.features(x) for x in refs])
        scores = a.scores(samples, centers + list(refs))
        results = []
        for i, r in enumerate(marks):
            ix = slice(i * n, (i + 1) * n)
            probs, values = [], []
            for digit, idx in zip(a.DIGITS, s.c.groups(marks, photos, i), strict=True):
                j = np.flatnonzero(labels == digit)
                w = s.weights(size[ix], size[t.CENTER :: n][idx], rsize[j])
                if digit == 4:
                    alt = h.selection(shape[ix], shape[t.CENTER :: n][idx], rshape[j])
                    choose = np.concatenate((w[-1:], alt, w[1:2]))
                    formula = choose[:, :, len(idx) :].sum(-1)
                else:
                    choose = np.broadcast_to(w[-1], (len(MODES), *w.shape[1:]))
                probs.append(choose)
                values.append(scores[:, ix, np.r_[idx, len(marks) + j]])
            calls = s.winners(values)
            outcomes = s.expectations(probs, calls, r.digit)
            call4 = s.expectations(probs, calls, 4)[:, :, 0]
            results.append(np.dstack([outcomes, call4, formula]))
        yield bank, np.stack(results)


def groups(marks):
    for name, select in (
        ("text 4", lambda r: r.name.startswith("text") and r.digit == 4),
        ("text other", lambda r: r.name.startswith("text") and r.digit != 4),
        ("end 4", lambda r: r.name == "end" and r.digit == 4),
        ("end other", lambda r: r.name == "end" and r.digit != 4),
        ("inline 4", lambda r: r.page in (47, 99)),
        ("subscript 4", lambda r: r.page == 11),
        ("subscript 2", lambda r: r.page in (83, 93)),
    ):
        yield name, [i for i, r in enumerate(marks) if select(r)]


def report(marks, table):
    print("right wrong skip calls-of-4 formula-4 (center, then mean over shifts)")
    for name, idx in groups(marks):
        print(name, len(idx))
        v = table[idx].sum(0)
        for mode, x in zip(MODES, v, strict=True):
            print(mode, x[t.CENTER].round(4), x.mean(0).round(4))
    print("text marks, center: P(call 4), P(use formula 4) in method order")
    for r, x in zip(marks, table, strict=True):
        if r.name.startswith("text"):
            print(
                r.page,
                r.name,
                r.digit,
                x[:, t.CENTER, 3].round(4),
                x[:, t.CENTER, 4].round(4),
            )


if __name__ == "__main__":
    data = inputs()
    for name, table in run(*data):
        print(name)
        report(data[0], table)
