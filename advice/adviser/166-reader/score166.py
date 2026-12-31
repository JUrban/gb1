"""Replay one blind answer at 165's first disagreement. Print aggregates only."""

import hashlib
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

import packet166 as p

n = p.n
PAGES = n.q.PAGES
PASS, NEITHER = 0, -1
METHODS = (
    "raw",
    "definitions",
    "folios",
    "ocr",
    "names",
    "replies",
    "pair only",
    "wrong ink",
    "perfect",
)
INPUT = "2d877fccf054b8929376045a4bf3c7a35a2c57485aafd2e81c3f8c5c90dca113"
RESPONSE = "854da169f819286b4c4835df42befb01afb15d1d1f570a35d5ad094e00fdc3b0"


def load(folder):
    blob = (folder / "calls.json").read_bytes()
    payload = json.loads(blob)
    if payload["inputs"] != INPUT or hashlib.sha256(blob).hexdigest() != RESPONSE:
        raise ValueError("different inputs or predictions, check versions")
    values = np.array(payload["answers"])
    if values.shape != (len(p.order()), 3) or not np.isin(values, range(12)).all():
        raise ValueError("unexpected answers")
    calls = np.empty_like(values)
    calls[p.order()] = values
    return calls.reshape(-1, p.WIDTH, 3)


def agree(d, f):
    return d if d == f else PASS


def reply(v, pair):
    if v == PASS:
        return PASS
    return v if v in pair else NEITHER


def answers(calls, slot, pair):
    d, f, t = calls[slot]
    # Rotate in manuscript order before a simulation moves the source.
    other = agree(*calls[(slot + 1) % len(calls), :2])
    a, b, c, both, wrong = [reply(v, pair) for v in (d, f, t, agree(d, f), other)]
    # Two different guesses can both map to NEITHER. Only replies accepts this.
    pair_only = PASS if both == NEITHER else both
    return PASS, a, b, c, both, agree(a, b), pair_only, wrong


def unique(scores, mask):
    if not mask.any():
        return None
    winners = np.flatnonzero(mask & (scores >= scores[mask].max() - n.TOL))
    return int(winners[0]) if len(winners) == 1 else None


def options(scores, j, pair):
    column = PAGES[:, j]
    a, b = pair
    return {
        PASS: None,
        a: unique(scores, column == a),
        b: unique(scores, column == b),
        NEITHER: unique(scores, (column != a) & (column != b)),
    }


def isolated(calls):
    d, f, t = calls.transpose(2, 0, 1)
    both = np.where(d == f, d, PASS)
    print("hits / errors / passes at center, all placements, slot 12, slot 9")
    for name, guess in zip(METHODS[1:5], (d, f, t, both), strict=True):
        hits = guess == n.p.REAL
        counts = np.stack([hits, ~hits & (guess != PASS), guess == PASS], axis=-1)
        print(
            name,
            counts[p.x.r.SHIFTS.index(p.CENTER)].sum(axis=0),
            counts.sum(axis=(0, 1)),
            counts[:, 12].sum(axis=0),
            counts[:, 9].sum(axis=0),
        )


def trial(scores, calls, ids, key, rng):
    site = n.question(scores)
    j = site.pos
    pair = list(PAGES[[site.best, site.second], j])
    rng.shuffle(pair)
    slot = ids[j]
    replies = answers(calls, slot, pair)
    if replies != answers(calls, slot, pair[::-1]):
        raise ValueError("order dependent")
    choices = options(scores, j, pair)
    # Key used only for perfect benchmark and evaluation.
    truth = reply(key[j], pair)
    (target,) = np.flatnonzero((PAGES == key).all(axis=1))
    raw = site.best == target
    rows = []
    for r in (*replies, truth):
        passed = choices[r] is None
        hit = (site.best if passed else choices[r]) == target
        gain = hit and not raw
        loss = raw and not hit
        rows.append(
            (
                hit,
                gain,
                loss,
                r == PASS,
                passed and r != PASS,
                r == NEITHER,
                gain and r == NEITHER,
                loss and r == NEITHER,
            )
        )
    return slot, np.array(rows, dtype=float)


def results(image, calls, keep):
    rng = random.Random(166)
    trials = list(n.cases())
    out = defaultdict(lambda: np.zeros((p.WIDTH, len(METHODS), 8)))
    for shift, readings in zip(p.x.r.SHIFTS, calls, strict=True):
        matrix = n.scores(image, shift, keep)
        for group, ids, key, w in trials:
            scores = matrix[ids, PAGES - 1].sum(axis=1)
            slot, stats = trial(scores, readings, ids, key, rng)
            out[group][slot] += (
                stats * w * (1 if group == "changed" else 100) / len(calls)
            )
    return out


def report(calls):
    isolated(calls)
    image = p.x.r.mask()
    for keep in (False, True):
        for group, by_slot in results(image, calls, keep).items():
            print(
                "aspect",
                keep,
                group,
                "per 100, exact gain loss pass blocked neither gain-N loss-N",
            )
            for i, name in enumerate(METHODS):
                print(name, *(f"{v:.2f}" for v in by_slot[:, i].sum(axis=0)))
                if name in ("names", "replies", "pair only"):
                    print(
                        "gains by source",
                        n.slots(by_slot[:, i, 1]),
                        "losses",
                        n.slots(by_slot[:, i, 2]),
                    )


if __name__ == "__main__":
    report(load(Path(sys.argv[1])))
