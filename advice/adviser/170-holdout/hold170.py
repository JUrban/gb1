"""Calibrate an exception cutoff without either photographed test premise."""

import argparse
import sys
from collections import defaultdict
from functools import cache
from itertools import product
from pathlib import Path
from typing import NamedTuple

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "169-exceptions"))
import margin169 as g

m, q, t = g.m, g.q, g.t
PAIR = (11, 12)
REST = np.delete(np.arange(24), PAIR)
KEY = m.f.reference()
QUARTERS, HALVES = (m.CLEAR[KEY[m.CLEAR] == v] for v in (2, 4))
FOLDS = list(product(QUARTERS, HALVES))


def sources(held):
    """Last two rows test the held marks intact and reversed. Same context."""
    pairs = [(i, j) for i, j in FOLDS if i != held[0] and j != held[1]]
    ids = np.arange(24)
    for slot, donor in zip(PAIR, held, strict=True):
        ids[[slot, donor]] = ids[[donor, slot]]
    tables = np.tile(ids, (len(pairs) + 2, 1))
    tables[:, PAIR] = pairs + [held, held[::-1]]
    if np.isin(tables[:-2], held).any():
        raise ValueError("test ink in calibration")
    return tables


@cache
def candidates(order_only):
    if not order_only:
        return t.pool()
    strict = q.linked()[1]
    variants = [strict]
    for j in (11, 16):
        flipped = strict.copy()
        flipped[:, [j, j + 1]] = strict[:, [j + 1, j]]
        variants.append(flipped)
    return np.vstack(variants), len(strict)


@cache
def groups(order_only):
    # Within each group both new contributions are constant across candidates.
    rows, cut = candidates(order_only)
    tags = np.column_stack([np.arange(len(rows)) >= cut, rows[:, PAIR] - 1])
    labels, codes = np.unique(tags, axis=0, return_inverse=True)
    members = [np.flatnonzero(codes == i) for i in range(len(labels))]
    return members, labels[:, 1:], int((labels[:, 0] == 0).sum())


def search(ink, tables, order_only=False):
    """Batch of related tables x example sets. Return row IDs and score gain."""
    rows, _ = candidates(order_only)
    members, labels, cut = groups(order_only)
    if (tables[:, REST] != tables[0, REST]).any():
        raise ValueError("background changed")
    base = q.totals(ink, tables[0, REST], rows[:, REST])
    batch = np.arange(ink.shape[-1])
    winners, ties = [], []
    for ids in members:
        block = base[ids]
        winners.append(ids[block.argmax(axis=0)])
        ties.append(q.tied(block))
    winners, ties = np.stack(winners), np.stack(ties)
    scores = base[winners, batch][:, None, :] + sum(
        ink[tables[:, j], col[:, None]] for j, col in zip(PAIR, labels.T, strict=True)
    )

    def best(pool):
        index = pool.argmax(axis=0)
        tied = q.tied(pool) | ties[index, batch]
        return np.where(tied, -1, winners[index, batch]), pool.max(axis=0)

    one, score = best(scores)
    strict, baseline = best(scores[:cut])
    return one, strict, score - baseline


class Trial(NamedTuple):
    gain: np.ndarray  # calibration followed by two test rows
    exact: np.ndarray  # test rows only
    baseline: np.ndarray
    ties: np.ndarray  # extended and strict, counts by setting


def evaluate(inks, tables, order_only=False):
    square, aspect = (search(ink, tables, order_only) for ink in inks)
    if any((ids[-2:] < 0).any() for pair in (square, aspect) for ids in pair[:2]):
        raise ValueError("tied test maximum")
    minimum = np.minimum(square[2], aspect[2])
    tied = (square[0] < 0) | (aspect[0] < 0)
    common = np.where((square[0] == aspect[0]) & ~tied, minimum, 0)
    upper = np.where(tied, minimum, common)
    rows, _ = candidates(order_only)
    target = KEY[tables[-2:, m.CLEAR]]

    def correct(index):
        return (rows[index[-2:]][:, :, m.CLEAR] == target[:, None, :]).all(axis=-1)

    for name, (one, strict, gain) in [
        ("square", square),
        ("aspect", aspect),
        ("both", (*square[:2], common)),
        ("upper", (*square[:2], upper)),
    ]:
        ambiguous = np.stack([one < 0, strict < 0])
        if name in ("both", "upper"):
            ambiguous |= np.stack([aspect[0] < 0, aspect[1] < 0])
        yield name, Trial(gain, correct(one), correct(strict), ambiguous.sum(axis=1))


def run(images, order_only=False):
    banks = [m.a.galleries(images[39], k) for k in (False, True)]
    data = defaultdict(list)
    for shift in m.s.SHIFTS:
        inks = [
            m.views(images[40], bank, shift, bool(k))[1] for k, bank in enumerate(banks)
        ]
        for held in FOLDS:
            for mode, trial in evaluate(inks, sources(held), order_only):
                data[mode, held].append(trial)
    return {
        k: Trial(*(np.concatenate(x, axis=1) for x in zip(*v, strict=True)))
        for k, v in data.items()
    }


def limit(gain):
    return np.sort(gain.ravel())[-(gain.size // 20 + 1)]


def counts(trial, threshold):
    flags = trial.gain[-2:] > threshold + q.TOL
    exact = np.where(flags, trial.exact, trial.baseline)
    fixed = exact[0] & ~trial.baseline[0]
    spoiled = ~exact[0] & trial.baseline[0]
    return np.array(
        [
            flags[0].sum(),
            flags[1].sum(),
            exact[1].sum(),
            exact[0].sum(),
            fixed.sum(),
            spoiled.sum(),
        ]
    )


def report(data):
    print(
        "columns: false alarms, detections, exact reversed, exact intact, fixed, spoiled"
    )
    for mode in ("square", "aspect", "both", "upper"):
        old = limit(data[mode, PAIR].gain[-2])
        ties = sum(data[mode, h].ties.sum(axis=1) for h in FOLDS)
        print(mode, "original cutoff", old, "calibration ties (extended, strict)", ties)
        for source in ("original", "withheld"):
            results = []
            for held in FOLDS:
                trial = data[mode, held]
                threshold = old if source == "original" else limit(trial.gain[:-2])
                v = counts(trial, threshold)
                results.append(v)
                if source == "withheld":
                    print(*(i + 1 for i in held), round(threshold, 6), *v)
            x = np.stack(results)
            safe, detect = x[:, 0] <= 90, x[:, 1] >= 900
            print(
                mode,
                source,
                "sum",
                x.sum(axis=0),
                "min",
                x.min(axis=0),
                "max",
                x.max(axis=0),
            )
            print(
                "folds meeting alarm, detection, both",
                safe.sum(),
                detect.sum(),
                (safe & detect).sum(),
            )
            grid = x.reshape(len(QUARTERS), len(HALVES), -1)
            print(
                "quarter sums",
                grid.sum(axis=1),
                "half sums",
                grid.sum(axis=0),
                sep="\n",
            )


if __name__ == "__main__":
    cv2.setNumThreads(1)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--order-only", action="store_true", help="omit single replacements"
    )
    args = parser.parse_args()
    print("order only", args.order_only)
    report(run(m.f.d.l.masks(), args.order_only))
