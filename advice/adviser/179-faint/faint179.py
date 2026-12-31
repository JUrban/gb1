"""Vary reference ink only. See plan.md and 178's fixed source comparison."""

import json
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "178-list"))
import list178 as m

c = m.c
ink = c.t.ink
SCALES = (0.5, 0.625, 0.75, 0.875, 1.0, 1.125, 1.25)
SETTINGS = {f"{100 * k:g}%": (k, k) for k in SCALES}
SETTINGS.update({"high": (0.75, 1.0), "low": (1.0, 0.75)})


def reference_page():
    cv2.setNumThreads(1)
    photos = ink.f.pages()
    records = json.loads((ink.f.ROOT / "annotations/pages_manifest.json").read_text())
    (r,) = [r for r in records if r["page"] == 40]
    if r["photo"] != photos[40]:
        raise ValueError("check development photograph")
    dark = ink.darkness(ink.from_original(r))
    pixels = (dark[dark > 0.08] * 255).astype(np.uint8)
    high = (
        cv2.threshold(pixels[:, None], 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[0]
        / 255
    )
    if not np.array_equal(ink.ink_mask(dark), ink.ink_mask(dark, hi=high)):
        raise ValueError("default threshold changed")
    return dark, high


def names_boxes():
    return {r.name: r.box for r in c.a.inventory() if r.page == 40 and r.digit == 2}


def variants(dark, high):
    """Store only boxes. Both thresholds are absolute multiples of the defaults."""
    boxes = names_boxes()
    out = {name: {} for name in boxes}
    for key, (h, l) in SETTINGS.items():
        mask = ink.ink_mask(dark, hi=high * h, lo_frac=0.55 * l / h)
        for name, (x, y, u, v) in boxes.items():
            out[name][key] = mask[y:v, x:u].copy()
    for views in out.values():
        old, new = views["100%"], views["75%"]
        mid = len(old) // 2
        views["top"] = np.vstack((new[:mid], old[mid:]))
        views["bottom"] = np.vstack((old[:mid], new[mid:]))
    return out


def clean(box):
    """The untrimmed Small view, for counting ink in the original frame."""
    ids, sizes = c.t.s.components(box)
    keep = 10 * sizes >= sizes[1:].max()
    keep[0] = False
    return box * keep[ids]


def counts(box):
    return tuple(int(np.count_nonzero(a)) for a in np.split(box, [len(box) // 2]))


def rates(text, photos, pool, twos):
    """Return percentages by 2 reference for center and mean query placement."""
    x = m.direct(text, pool, pool.names.index("40.p2"), twos).mean(axis=0)
    # Same list omissions as 178. No donated list mark enters the reader.
    trials = []
    for page in m.LIST:
        keep = [i for i, r in enumerate(text.marks) if photos[r.page] != photos[page]]
        g = m.groups([text.marks[i] for i in keep])
        two = x[keep][g["list"]].mean(0)
        four = x[keep][g["four"]].mean(0)
        trials.append(np.concatenate((two, four[..., :3]), axis=-1))
    scores = 100 * np.mean(trials, axis=0)
    return scores[m.CENTER], scores.mean(0)


def run(text, photos, pool, boxes):
    keys = [(name, k) for name, views in boxes.items() for k in views]
    twos = [c.t.s.trim(clean(boxes[name][k])) for name, k in keys]
    refs, digits = pool.banks[1]
    expected = [refs[j] for j in np.flatnonzero(digits == 2)]
    default = [x for x, (_, key) in zip(twos, keys, strict=True) if key == "100%"]
    for actual, old in zip(default, expected, strict=True):
        np.testing.assert_array_equal(actual, old)
    center, mean = rates(text, photos, pool, twos)
    return {k: (v, w) for k, v, w in zip(keys, center, mean, strict=True)}


def report(boxes, results):
    print(
        "reference mask raw(top,bottom) Small(top,bottom) list right wrong skip false4, true4 right wrong skip (%)"
    )
    for (name, key), (center, mean) in results.items():
        box = boxes[name][key]
        print(name, key, counts(box), counts(clean(box)), center.round(3))
        if key in ("75%", "100%"):
            print("shift mean", mean.round(3))


if __name__ == "__main__":
    darkness, H = reference_page()
    print("default high and low", H, 0.55 * H)
    masks = variants(darkness, H)
    _, text, photos, pool = c.inputs()
    report(masks, run(text, photos, pool, masks))
