"""Read short bars from the two photographs, holding out both sides together."""

import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "132-proof-bars"))
import ink132
import logic132

SCALE = 1_000_000


def photograph_ids(coords):
    pages = {x[0] for x in coords.values()}
    manifest = json.loads((ink132.ROOT / "annotations/pages_manifest.json").read_text())
    return {rec["page"]: rec["photo"] for rec in manifest if rec["page"] in pages}


def inputs(coords, skeleton):
    """The short-bar detector sees only centres, operator type and side."""
    if any(s != s.upper() for s in skeleton.values()):
        raise ValueError("mask all term polarities first")
    images = ink132.images(coords)
    photos = photograph_ids(coords)
    hits = {}
    features = []
    slots = []
    groups = []
    for k in sorted(coords):
        page, x, y = coords[k]
        ink = images[page]
        hits[k] = ink132.evidence(ink, x, y)
        formula = skeleton[k]
        if len(formula) == 2:
            continue
        arrow = formula[1] == ">"
        offsets = (-43, 44) if arrow else (-27, 41)
        for side, dx in enumerate(offsets):
            slots.append((k, side))
            groups.append(photos[page])
            features.append([side, *strokes(ink, x + dx, y)])
    graph = logic132.links(coords, ink132.detected(hits))
    return slots, np.array(features), np.array(groups), graph


def strokes(ink, x, y):
    """Search for a detached short bar. All coordinates are at half scale."""
    # Broadcast offset, slope, candidate height and horizontal sample.
    columns = np.arange(-29, 30)
    xs = x + np.arange(-18, 19, 2)[:, None, None, None] + columns
    # Rightmost proof on 49 approaches the edge. Only test complete windows.
    xs = xs[((xs >= 0) & (xs < ink.shape[1])).all(axis=(1, 2, 3))]
    rise = np.rint(np.array([-0.14, 0, 0.14])[:, None, None] * columns).astype(int)
    ys = y + rise - np.arange(6, 26)[:, None]
    if not len(xs) or ys.min() < 6 or ys.max() + 6 >= ink.shape[0]:
        raise ValueError("window outside page")

    def trace(offset):
        return (
            ink[ys + offset - 1, xs] | ink[ys + offset, xs] | ink[ys + offset + 1, xs]
        )

    mid = trace(0)
    # Discount horizontal extensions (inference lines), then discount tall ink.
    neighbors = 0.5 * (trace(-5).astype(float) + trace(5))
    values = []
    for length in (15, 25, 35):
        inside = np.abs(columns) <= length // 2
        flanks = (~inside) & (np.abs(columns) <= length // 2 + 12)
        scores = (
            mid[..., inside].mean(-1)
            - 0.65 * mid[..., flanks].mean(-1)
            - 0.25 * neighbors[..., inside].mean(-1)
        )
        for band in (slice(0, 5), slice(5, 12), slice(12, 20)):
            values.append(float(scores[..., band].max()))
    return values


def train_predict(train, y, test):
    # Fit the scaler strictly in fold. The intercept is unpenalized.
    if len(np.unique(y)) != 2:
        raise ValueError("training needs both classes")
    scale = train.std(axis=0)
    scale[scale < 1e-10] = 1
    mean = train.mean(axis=0)

    def design(x):
        return np.column_stack((np.ones(len(x)), (x - mean) / scale))

    a = design(train)

    def loss(w):
        z = a @ w
        cost = (np.logaddexp(0, z) - z * y).sum() + 0.5 * (w[1:] @ w[1:])
        grad = a.T @ (expit(z) - y)
        grad[1:] += w[1:]
        return cost, grad

    fit = minimize(
        loss, np.zeros(a.shape[1]), jac=True, method="L-BFGS-B", options={"ftol": 1e-12}
    )
    if not fit.success:
        raise RuntimeError(fit.message)
    return design(test) @ fit.x


def oof(x, truth, photos):
    """Out-of-photograph log odds, in integer millionths for stable ties."""
    pred = np.zeros(len(x))
    for photo in np.unique(photos):
        test = photos == photo
        pred[test] = train_predict(x[~test], truth[~test], x[test])
    return np.rint(pred * SCALE).astype(np.int64)
