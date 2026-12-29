"""Select one example without target labels. No photographs are written."""

import json
import re
import sys
from pathlib import Path
from typing import NamedTuple

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
for folder in ("104-contrast", "138-repeats"):
    sys.path.insert(0, str(HERE.parent / folder))
import point104 as locations
import read138 as optical

RESERVED = {25, 45, 64, 85, 91, 113}


class Site(NamedTuple):
    photo: str
    page: int
    row: int
    x: int
    y: int


def inventory():
    records = json.loads(
        (HERE.parents[2] / "annotations/pages_manifest.json").read_text()
    )
    photos = {r["page"]: r["photo"] for r in records}
    excluded = {photos[p] for p in RESERVED}
    sites = []
    symbols = []
    for row, (page, line, slots) in enumerate(locations.inventory()):
        if photos[page] in excluded:
            continue
        if photos[page] != locations.h.prev.PAGES[page]["photo"]:
            raise ValueError("inconsistent camera ID")
        for n, symbol, _, point in line:
            if slots[n][1] % 2 and re.fullmatch("[a-zA-Z]", symbol):
                sites.append(Site(photos[page], page, row, *point[:2]))
                symbols.append(symbol)
    if (
        len(sites),
        len({s.photo for s in sites}),
        len({(s.page, s.x, s.y) for s in sites}),
    ) != (246, 16, 246):
        raise ValueError("changed development inventory")
    return sites, np.asarray(symbols)


def crops(sites):
    masks = {}
    cv2.setNumThreads(1)
    ink = optical.reader.ink132
    for s in sites:
        if s.page not in masks:
            rgb = locations.h.prev.camera(s.page)
            mask = ink.ink_mask(ink.darkness(rgb))
            h, w = mask.shape[0] // 2, mask.shape[1] // 2
            masks[s.page] = mask[: 2 * h, : 2 * w].reshape(h, 2, w, 2).max((1, 3)) > 0
    return np.stack([optical.patch(masks[s.page], s.x // 2, s.y // 2) for s in sites])


class Trial(NamedTuple):
    ids: np.ndarray
    gallery: np.ndarray
    baseline: np.ndarray
    score: np.ndarray
    local: np.ndarray
    requests: dict


def select(score, local):
    gain = np.maximum(0, local - score[:, None])
    np.fill_diagonal(gain, 0)
    return {"recurring": int(gain.sum(0).argmax()), "unfamiliar": int(score.argmin())}


def prepare(sim, ids, gallery, labels):
    if len(np.intersect1d(ids, gallery)) or len(labels) != len(gallery):
        raise ValueError("expected separate gallery with one label per site")
    block = sim[np.ix_(ids, gallery)]
    closest = block.argmax(1)
    local = sim[np.ix_(ids, ids)]
    score = block.max(1)
    return Trial(ids, gallery, labels[closest], score, local, select(score, local))


def trials(sites, sim, y, full):
    photo = np.array([s.photo for s in sites])
    for key in sorted(set(photo)):
        ids = np.flatnonzero(photo == key)
        sources = sorted(set(photo) - {key})
        for name in ["all"] if full else sources:
            gallery = np.flatnonzero(photo != key if full else photo == name)
            yield key, name, prepare(sim, ids, gallery, y[gallery])


def teach(trial, ask, answer):
    win = trial.local[:, ask] > trial.score
    win[ask] = False
    return np.where(win, answer, trial.baseline)


def recipients(trial, rows, other_rows=False):
    idx = list(trial.requests.values())
    if other_rows:
        return ~np.isin(rows, rows[idx])
    keep = np.ones(len(rows), bool)
    keep[idx] = False
    return keep


def shuffled_net(score, sim, right, answer_right):
    """Marginal probability of winning suffices by linearity of expectation."""
    if len(score) == 0:
        return 0.0
    prob = (sim[None, :] > score[:, None]).mean(1)
    return float(prob @ (answer_right.astype(int) - right.astype(int)))
