"""Evaluate independent predictions of the two signs next to a known letter."""

import re
import sys
from pathlib import Path
from typing import NamedTuple

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "104-contrast"
sys.path.insert(0, str(PRIOR))
import visual104 as v  # noqa: E402

CENTRE = v.OFFSETS.index((0, 0))
SIDES = ("left", "right")
OFFSETS = sorted({(x + dx, y + dy) for x, y in v.OFFSETS for dx, dy in v.OFFSETS})
WINDOWS = np.array(
    [[OFFSETS.index((x + dx, y + dy)) for dx, dy in v.OFFSETS] for x, y in v.OFFSETS]
)


class Letter(NamedTuple):
    photo: str
    page: int
    row: int
    symbol: str
    left: bool
    right: bool

    @property
    def pair(self):
        return self.left and self.right


def grid(gray, x, y):
    return np.stack([v.features(gray, x + dx, y + dy)["sides"] for dx, dy in OFFSETS])


def develop():
    """Same target selection and photographs as 104, keeping both labels."""
    data, pixels = [], []
    last = None
    for row, (page, line, slots) in enumerate(v.inventory()):
        if page != last:
            photo = v.h.prev.PAGES[page]["photo"]
            gray = cv2.cvtColor(v.h.prev.camera(page), cv2.COLOR_RGB2GRAY)
            last = page
        for n, symbol, _, target in line:
            _, math, left, right = slots[n]
            if math % 2 and re.fullmatch("[A-Za-z]", symbol):
                data.append(Letter(photo, page, row, symbol, left, right))
                pixels.append(grid(gray, *target[:2]))
    return data, np.stack(pixels)


def queries():
    """Score the two already identified contrast types without exporting keys or locations."""
    real, _ = v.e.candidates()
    affected, side = v.e.displaced(real)
    pairs = {name for name, (x, y) in real.items() if v.e.terminal_pair(x, y)}
    if len(pairs) != 2 or affected not in pairs or side != 1:
        raise ValueError("unexpected contrasts")
    names, pixels = [], []
    for row, _, boxes in v.h.packet_rows():
        if row["name"] not in pairs:
            continue
        panel = "displaced" if row["name"] == affected else "other"
        gray = cv2.cvtColor(v.h.wide(row["photo side"]), cv2.COLOR_RGB2GRAY)
        for reader, (x0, y0, x, y) in zip(v.h.READERS, boxes, strict=True):
            if x <= x0 or y0 != y:
                raise ValueError("expected a range")
            names.append(f"{panel}/{reader}")
            pixels.append(grid(gray, x, y))
    if len(set(names)) != 4:
        raise ValueError("incomplete grid")
    return names, np.stack(pixels)


def bands(samples):
    """Study 104 flattens row, column and angle in that order."""
    cells = samples.reshape(*samples.shape[:-1], 12, 12, 9)
    for k, block in zip(SIDES, np.split(cells, 2, axis=-2), strict=True):
        yield k, v.unit(block.reshape(*block.shape[:-3], -1))


def views(raw):
    """Use the same nine-point local average at every probe, also on the perimeter."""
    arrays = {}
    for key, x in [("joint", raw), *bands(raw)]:
        arrays[key] = x[:, WINDOWS[:, CENTRE]]
        arrays[key + "_avg"] = v.unit(
            np.stack([x[:, indices].mean(1) for indices in WINDOWS], axis=1)
        )
    return arrays


def project(reference, query, label, midpoint=False):
    """Mean cosine difference. Every reference contributes once per evaluated position."""
    if not label.any() or label.all():
        return np.full(query.shape[:-1], np.nan)
    pos, neg = reference[label].mean(0), reference[~label].mean(0)
    cutoff = (pos @ pos - neg @ neg) / 2 if midpoint else 0
    return query @ (pos - neg) - cutoff


def outside_paired_photos(data, train):
    """Exploratory stricter control. Only training labels decide photo eligibility."""
    paired = {data[i].photo for i in train if data[i].pair}
    return np.array([data[i].photo not in paired for i in train], dtype=bool)


def fit(data, inputs, train, test):
    """Fit only on given examples. Test indices can also refer to unlabelled locations."""
    labels = {
        k: np.array([getattr(data[i], k) for i in train], bool)
        for k in (*SIDES, "pair")
    }

    masks = {
        "unpaired_avg": ~labels["pair"],
        "unpaired_photos_avg": outside_paired_photos(data, train),
    }

    def predict(feature, label, name=None, midpoint=False):
        keep = masks.get(name, np.ones(len(train), bool))
        x = inputs[feature]
        return project(x[train[keep], CENTRE], x[test], labels[label][keep], midpoint)

    out = {key: {"pair": predict(key, "pair")} for key in ("joint", "joint_avg")}
    out["joint_mid"] = {"pair": predict("joint_avg", "pair", midpoint=True)}
    for name in (
        "separate",
        "separate_avg",
        "opposite_avg",
        *masks,
        "separate_mid",
        "unpaired_mid",
    ):
        result = {}
        midpoint = name.endswith("_mid")
        base = name.removesuffix("_mid") + "_avg" if midpoint else name
        for k, other in zip(SIDES, SIDES[::-1], strict=True):
            feature = other if base == "opposite_avg" else k
            if base.endswith("_avg"):
                feature += "_avg"
            result[k] = predict(feature, k, base, midpoint)
        result["pair"] = np.minimum(result["left"], result["right"])
        out[name] = result
    return out


def out_of_photo(data, inputs):
    photos = np.array([r.photo for r in data])
    all_scores = {}
    for photo in sorted(set(photos)):
        train = np.flatnonzero(photos != photo)
        test = np.flatnonzero(photos == photo)
        for key, values in fit(data, inputs, train, test).items():
            model = all_scores.setdefault(key, {})
            for k, scores in values.items():
                if k not in model:
                    model[k] = np.full((len(data), len(v.OFFSETS)), np.nan)
                model[k][test] = scores
    return all_scores
