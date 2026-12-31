"""Choose a denominator from three development pages. No list targets here."""

import json
import sys
from itertools import combinations
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "180-bend"))
import bend180 as b

t = b.c.t
PANELS = ("peers", "subscripts", "83", "93")
REGIONS = ("upper", "lower", "whole")
ALL = tuple(range(8))
FOURS = tuple(combinations(ALL, 4))


def examples():
    """Only read the candidate and comparison photographs."""
    cv2.setNumThreads(1)
    photos = t.ink.f.pages()
    records = json.loads((t.ink.f.ROOT / "annotations/pages_manifest.json").read_text())
    wanted = {40, 83, 93}
    pages = {}
    for r in records:
        page = r["page"]
        if page in wanted:
            if r["photo"] != photos[page] or page in pages:
                raise ValueError("check development photograph")
            pages[page] = t.ink.ink_mask(t.ink.darkness(t.ink.from_original(r)))
    if set(pages) != wanted or len({photos[p] for p in pages}) != 3:
        raise ValueError("need three distinct photographs")

    def crop(page, box):
        return t.s.views(pages[page], box, (0, 0))[0][1]

    refs = {k: crop(40, box) for k, box in b.f.names_boxes().items()}
    subs = [r for r in t.inventory(photos) if r.digit == 2 and r.name != "end"]
    sources = np.array([r.page for r in subs])
    if len(refs) != 8 or sorted(sources) != [83] * 7 + [93]:
        raise ValueError("check reference inventory")
    return refs, [crop(r.page, r.box) for r in subs], sources


def similarities(refs, subs):
    """Candidate × comparison × region. Keep original feature normalization."""
    v = np.array(
        [[b.parts(x, keep) for x in [*refs.values(), *subs]] for keep in (False, True)]
    )
    halves = np.einsum("vihd,vjhd->ijh", v[:, : len(refs)], v) / len(v)
    return np.concatenate([halves, halves.sum(-1, keepdims=True)], axis=-1)


def means(pairs, sources, available):
    """Panel × available candidate × region."""
    peers = pairs[list(available)][:, list(available)]
    others = ~np.eye(len(available), dtype=bool)
    within = peers[others].reshape(len(available), len(available) - 1, 3).mean(1)
    outside = pairs[list(available), len(pairs) :]
    a, b93 = (outside[:, sources == p].mean(1) for p in (83, 93))
    return np.stack([within, (a + b93) / 2, a, b93])


def choose(scores, available):
    """First tied maximum in inventory order for each panel and region."""
    tied = scores >= scores.max(1, keepdims=True) - 1e-10
    return np.asarray(available)[tied.argmax(1)]


def select(pairs, sources):
    return {ids: choose(means(pairs, sources, ids), ids) for ids in (ALL, *FOURS)}


def report(refs, pairs, sources, picks):
    names = np.array(list(refs))
    scores = means(pairs, sources, ALL)
    print("Inventory", *names)
    for panel, values, indices in zip(PANELS, scores, picks[ALL], strict=True):
        for part, row, i in zip(REGIONS, values.T, indices, strict=True):
            print(panel, part, row.round(5), "pick", names[i])
    print("Sets of four, winner counts by inventory position")
    choices = np.stack([picks[ids] for ids in FOURS])
    for j, panel in enumerate(PANELS):
        for k, part in enumerate(REGIONS):
            print(panel, part, np.bincount(choices[:, j, k], minlength=len(refs)))


if __name__ == "__main__":
    refs, subs, sources = examples()
    pairs = similarities(refs, subs)
    report(refs, pairs, sources, select(pairs, sources))
