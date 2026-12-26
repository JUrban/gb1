"""Count and compare the examples actually visible after the sheet's fit test."""

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "02-comparator"))
from sheets import features


def fits(width, x, image):
    """Call in compose with current x, before pasting or advancing x."""
    return x + image.width <= width - 10


def describe(image):
    """Input is one already rendered black-on-white crop, without frame or text."""
    if image.mode != "L" or image.height not in (288, 211):
        raise ValueError("expected a single displayed sign at height 288 or 211")
    box = ImageOps.invert(image).getbbox()
    if not box:
        raise ValueError("empty displayed sign")
    # Remove external white columns, leave register in the row unchanged.
    strip = image.crop((box[0], 0, box[2], image.height))
    scale = 96 / image.height
    norm = strip.resize(
        (max(1, round(strip.width * scale)), 96), Image.Resampling.LANCZOS
    )
    cell = np.asarray(ImageOps.expand(norm, (4, 0), 255))
    ink = np.maximum((255.0 - cell) / 255.0 - 0.12, 0)
    mass = ink.sum(axis=0).cumsum()
    if not mass[-1] > 0:
        raise ValueError("no retained ink")
    left, right = np.searchsorted(mass, [0.02 * mass[-1], 0.98 * mass[-1]])
    vector = np.concatenate(features(cell)[:3]) / np.sqrt(3)
    if not np.isclose(vector @ vector, 1):
        raise ValueError("invalid descriptor")
    return int(right - left + 1), vector


def evidence(queries, sides):
    """Return A minus B maxima. Receives sizes and vectors, no words or addresses."""
    if len(sides) != 2 or not all(sides) or not queries:
        raise ValueError("need targets and two populated example groups")
    size, x = zip(*queries, strict=True)
    matches = []
    for side in sides:
        widths, y = zip(*side, strict=True)
        delta = np.abs(np.log(np.array(size)[:, None] / np.array(widths)))
        matches.append(
            np.column_stack(
                (-delta.min(axis=1), (np.stack(x) @ np.stack(y).T).max(axis=1))
            )
        )
    return matches[0] - matches[1]


def decide(margin):
    return "A" if margin > 1e-10 else "B" if margin < -1e-10 else "="


def rendered(big, groups):
    """For a private evaluator just after the masked layout. No file access or logging."""
    if len(groups) != 2:
        raise ValueError("expected two example lists")
    if not all(groups):
        return None
    if big.height != 288 or any(im.height != 211 for group in groups for im in group):
        raise ValueError("wrong display scale")
    sides = [list(map(describe, group)) for group in groups]
    width, shape = evidence([describe(big)], sides)[0]
    return {
        "width": decide(width),
        "shape": decide(shape),
        "count": decide(len(groups[0]) - len(groups[1])),
    }
