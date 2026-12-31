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
    other = agree(*calls[(slot + 1) % len(calls), :2])
    a, b, c, both, wrong = [reply(v, pair) for v in (d, f, t, agree(d, f), other)]
    return PASS, a, b, c, both, agree(a, b), max(PASS, both), wrong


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
