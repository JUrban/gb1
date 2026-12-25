"""Small API for using the pair scorer on real gb1 crops. No checkpoint needed.

The raw-crop adapter expects white foreground on black, as used in gb1's
wordbank.py. Fit fresh weights inside each split. A ranking score cannot
serve as a probability or a reason to force an edit.
"""

import numpy as np

from match import fit, pair_features
from sheets import features


def describe_ink(crop):
    """Return one descriptor or None if the cut is empty or unusable.

    Preserve native width and the vertical placement in a 96px line.
    Use the same convention on gallery and query images.
    """
    crop = np.asarray(crop)
    if crop.dtype != np.uint8 or crop.ndim != 2 or crop.shape[0] != 96:
        raise ValueError("use a 96 x width uint8 grayscale array, ink bright")
    if crop.shape[1] < 2 or (crop > 40).sum() < 4:
        return None
    with np.errstate(divide="ignore", invalid="ignore"):
        desc = features(255 - crop)
    return desc if all(np.isfinite(arr).all() for arr in desc) else None


def compare(query, exemplars):
    """K x 57 differences for one query and K descriptors, in candidate order."""
    rows = [query, *exemplars]
    if len(rows) < 2 or any(e is None for e in rows):
        raise ValueError("missing descriptor, keep a separate missing-evidence state")
    data = {
        name: np.stack(col)
        for name, col in zip(("unit", "size", "pos", "geometry"), zip(*rows))
    }
    return pair_features(data, np.array([0]), np.arange(1, len(rows))[None, :])[0]


def fit_ranker(X, correct, penalty=30.0):
    """Fit on fixed-size shortlists. X is M x K x 57, correct is M x K.

    Only rows containing a match inform ranking. Save all rows for the
    separate abstention / keep-current model.
    """
    X = np.asarray(X, dtype=float)
    correct = np.asarray(correct, dtype=bool)
    if (
        X.ndim != 3
        or X.shape[2] != 57
        or X.shape[1] < 2
        or X.shape[:2] != correct.shape
    ):
        raise ValueError("expected M x K x 57 differences and M x K labels with K >= 2")
    if not np.isfinite(X).all() or not correct.any() or (correct.sum(1) > 1).any():
        raise ValueError("check features, shortlists and labels")
    return fit(X, correct, penalty)
