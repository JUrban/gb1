"""Measure slant and crossbar position on a tight mask. See plan.md."""

import numpy as np


def features(mask):
    ink = mask != 0
    n = ink.sum(axis=1)
    if not n.any():
        raise ValueError("empty mask")
    h, w = ink.shape
    y = (np.arange(h) + 0.5) / h

    def rows(low, high):
        keep = (y >= low) & (y < high) & (n > 0)
        if not keep.any():
            distance = np.where(n > 0, np.abs(y - (low + high) / 2), np.inf)
            keep[np.flatnonzero(distance <= distance.min() + 1e-12)[0]] = True
        return keep

    right = w - 1 - np.argmax(ink[:, ::-1], axis=1)
    top = np.median(right[rows(0.2, 0.4)])
    bottom = np.median(right[rows(0.75, 0.95)])
    band = rows(0.3, 0.8)
    bar = np.average(y[band], weights=n[band].astype(float) ** 4)
    return np.array([(top - bottom) / h, bar])


def selection(query, endings, formulas):
    """Mass for each reference over uniform pairs. Slant, bar, then both."""
    delta = (query[:, None, :] - np.vstack((endings, formulas))[None, :, :]) ** 2
    n = len(endings)
    answer = []
    for d in (delta[:, :, 0], delta[:, :, 1], delta.sum(axis=2)):
        margin = d[:, None, n:] - d[:, :n, None]
        left = np.where(abs(margin) <= 1e-10, 0.5, margin > 0)
        answer.append(
            np.concatenate(
                [left.mean(axis=2) / n, (1 - left).mean(axis=1) / len(formulas)], axis=1
            )
        )
    return np.stack(answer)
