"""Separate selection from letter naming. Selection uses no transcription."""

import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
for folder in ("143-recurring", "140-endpoints"):
    sys.path.insert(0, str(HERE.parent / folder))
import ends140 as ends
import stream143 as stream

# isort: split
import example139 as archive

r = stream.r
METHODS = ("full", "centre", "flanks")


def patch_view(x, method):
    if method == "full":
        return x
    if method not in METHODS or x.shape[1:] != (31, 45):
        raise ValueError("unknown mask or window")
    inside = np.abs(np.arange(45) - 22) <= 10
    out = x * (inside if method == "centre" else ~inside)
    norm = np.linalg.norm(out, axis=(1, 2), keepdims=True)
    return out / np.where(norm > 0, norm, 1)


def similarities(x):
    result = {}
    for method in METHODS:
        v = patch_view(x, method)
        result[method] = r.optical.similarity(v, v)
        print(method, "empty", int(np.count_nonzero(~v.any((1, 2)))))
    return result


def typed_patterns(sites):
    lookup = {}
    for page, line, slots in r.locations.inventory():
        for n, symbol, _, point in line:
            _, math, left, right = slots[n]
            if math % 2 and re.fullmatch("[a-zA-Z]", symbol):
                lookup[page, *point[:2]] = 2 * int(left) + int(right)
    return np.array([lookup[s.page, s.x, s.y] for s in sites])


def diagrams():
    """Only operators and expression centres are needed for the positions."""
    coords, key, _ = ends.reader.logic132.read()
    items = {k: (*v, form) for k, v in coords.items() if len(form := key[k]) == 3}
    table = ends.lists.locations()
    items.update(list(table.items())[:22])
    sites, labels, slots = [], [], []
    for k, (page, x, y, form) in sorted(items.items()):
        for side in (0, 1):
            if (k, side) == ("47.13d", 1):
                continue
            _, u, v = ends.point((page, x, y), form, side)
            photo = r.locations.h.prev.PAGES[page]["photo"]
            sites.append(r.Site(photo, page, 100 * page + int(k[3:5]), 2 * u, 2 * v))
            labels.append(ends.terms(form)[side].upper())
            slots.append((k, side))
    if len(sites) != 157 or len(set(slots)) != 157:
        raise ValueError("diagram inventory changed")
    return sites, np.array(labels), slots


def archived_labels(slots, reader):
    _, key, _ = ends.reader.logic132.read()
    ops = {k: r.optical.operator(v) for k, v in key.items() if len(v) == 3}
    addresses = archive.addresses(ops)
    answers = archive.responses(addresses, reader)
    return np.array([answers[k][s].upper() if k in answers else "" for k, s in slots])


def ask(block, old, rows, other):
    gain = np.maximum(0, block - old[:, None])
    np.fill_diagonal(gain, 0)
    if other:
        different = gain * (rows[:, None] != rows[None, :])
        if different.any():
            return int(different.sum(0).argmax()), False
    return int(gain.sum(0).argmax()), other


def choose(sim, order, rows, other):
    questions = []
    fallback = []
    for ids in order:
        old = sim[np.ix_(ids, questions)].max(1) if questions else np.zeros(len(ids))
        j, used = ask(sim[np.ix_(ids, ids)], old, rows[ids], other)
        questions.append(int(ids[j]))
        if used:
            fallback.append(int(ids[j]))
    return questions, fallback


def policies(matrices, sites):
    order = stream.indexed(sites)
    rows = np.array([s.row for s in sites])
    return {
        (name, other): choose(matrices[name], order, rows, other)
        for name in ("full", "centre")
        for other in (False, True)
    }


def predict(sim, order, answers, questions):
    """Questions are fixed. If an answer is unavailable, omit its example."""
    now = np.full(len(answers), "")
    usable = []
    for ids, q in zip(order, questions, strict=True):
        if q not in ids:
            raise ValueError("wrong photo")
        if answers[q]:
            usable.append(q)
        now[ids] = stream.read(sim, answers, usable, ids)[0]
    later = stream.read(sim, answers, usable, np.arange(len(answers)))[0]
    return now, later


def keep(n, question_sets):
    ok = np.ones(n, dtype=bool)
    for qs in question_sets:
        ok[qs] = False
    return ok


def gallery(sim, sites):
    """Nearest site on a different photograph."""
    photo = np.array([s.photo for s in sites])
    return np.where(photo[:, None] == photo[None, :], -1, sim).argmax(1)


def hard(sim, sites, y, patterns):
    photo = np.array([s.photo for s in sites])
    eligible = photo[:, None] != photo[None, :]
    same = y[:, None] == y[None, :]
    paren = patterns[:, None] == patterns[None, :]
    positive = np.where(eligible & same & ~paren, sim, -1).max(1)
    negative = np.where(eligible & ~same & paren, sim, -1).max(1)
    mask = (positive >= 0) & (negative >= 0)
    return mask, np.sign(positive - negative)
