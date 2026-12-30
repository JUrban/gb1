"""Separate the positions, stroke detector, visual scores and answer keys."""

import sys
from pathlib import Path
from typing import NamedTuple

import numpy as np

HERE = Path(__file__).resolve().parent
for folder in ("146-stability", "141-junctions"):
    sys.path.insert(0, str(HERE.parent / folder))
import ink146 as ink
import trace141 as trace


class Layout(NamedTuple):
    keys: list
    ids: np.ndarray
    plus: np.ndarray
    side: np.ndarray
    rows: np.ndarray


class Evidence(NamedTuple):
    sim: np.ndarray
    ranges: list
    bars: np.ndarray


class Answers(NamedTuple):
    names: np.ndarray
    bars: np.ndarray
    archive: dict


def labels(y):
    # Reserve zero for a pass.
    return np.array([ord(a) if a else 0 for a in y], dtype=np.int16)


def structure():
    sites, y, slots = ink.c.diagrams()
    _, forms, _ = ink.c.ends.reader.logic132.read()
    keys = sorted(k for k, f in forms.items() if len(f) == 3)
    idx = {s: j for j, s in enumerate(slots)}
    ids = np.array([[idx[k, 0], idx[k, 1]] for k in keys])
    plus = np.array([forms[k][0] == "+" for k in keys])
    side = np.array([sites[i].page != 49 for i in ids[:, 0]])
    rows = np.array([s.row for s in sites])
    layout = Layout(keys, ids, plus, side, rows)
    if len(keys) != 57 or not np.array_equal(rows[ids[:, 0]], rows[ids[:, 1]]):
        raise ValueError("expected the 57 complete statements of study 132")
    if (
        len({sites[i].photo for i in ids[:, 0]}) != 2
        or len({(sites[i].photo, f) for i, f in zip(ids[:, 0], side, strict=True)}) != 2
    ):
        raise ValueError("unexpected split of proof photos")
    points = {
        slots[i]: (sites[i].page, sites[i].x // 2, sites[i].y // 2) for i in ids.ravel()
    }
    bars = np.array([[s.islower() for s in ink.c.ends.terms(forms[k])] for k in keys])
    archive = {r: labels(ink.c.archived_labels(slots, r)) for r in ("c", "f")}
    return layout, points, Answers(labels(y), bars, archive)


def detect(points, keys):
    """No reference probes, learned classifier or term names."""
    lines = [trace.kernel(rise, 45, 3) for rise in (-12, -6, 0, 6, 12)]
    values, _, _ = trace.measure(points, {}, lines)
    return np.array([[values[k, j][1] for j in (0, 1)] for k in keys])


def prepare(panel, strength):
    views = [ink.windows(v, 2, True) for v in (panel.full, panel.narrow)]
    sim = views[0][:, :, 2] + views[1][:, :, 2]
    ranges = [(v.min(-1), v.max(-1)) for v in views]
    return Evidence(sim, ranges, strength >= 0.5)


if __name__ == "__main__":
    layout, points, key = structure()
    value = detect(points, layout.keys)
    print(
        "detected, true, agree",
        int((value >= 0.5).sum()),
        int(key.bars.sum()),
        int(((value >= 0.5) == key.bars).sum()),
    )
    for i, name in enumerate(layout.keys):
        print(name, *value[i].round(4), *key.bars[i].astype(int))
