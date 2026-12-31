"""Choose one reference per digit without being told the query's role."""

import json
import sys
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "174-transfer"))
import compare174 as c

t = c.t
a = t.a
MODES = ("end", "formula", "coin", "size", "thickness", "both")
BANKS = ("subscripts", "denominators")


def inputs():
    marks, pages = t.inputs()
    photos = t.ink.f.pages()
    if {photos[r.page] for r in marks} & {photos[p] for p in (35, 39, 40)}:
        raise ValueError("query and formula references share a photograph")
    recs = json.loads((t.ink.f.ROOT / "annotations/pages_manifest.json").read_text())
    for r in recs:
        p = r["page"]
        if p in (39, 40):
            if r["photo"] != photos[p] or p in pages:
                raise ValueError("check development photographs")
            pages[p] = t.ink.ink_mask(t.ink.darkness(t.ink.from_original(r)))
    digits = a.DIGITS
    subscripts = t.examples(pages)[:3]
    den = [r for r in a.inventory() if r.page in (39, 40)]
    denom = [t.s.views(pages[r.page], r.box, (0, 0))[0][1] for r in den]
    samples = list(t.crops(marks, pages))
    return (
        marks,
        photos,
        samples,
        [(subscripts, digits), (denom, np.array([r.digit for r in den]))],
    )


def measurements(mask):
    """Tight width, height, and a stroke width proxy in pixels."""
    ink = (mask != 0).astype(np.uint8)
    d = cv2.distanceTransform(np.pad(ink, 1), cv2.DIST_L2, cv2.DIST_MASK_PRECISE)
    thickness = 4 * (d[d > 0].mean(dtype=float) - 0.5)
    height, width = ink.shape
    return np.log([width, height, thickness])


def weights(query, ends, formulas):
    """Marginals over all uniformly paired sources for a single digit.

    Axis order is method, query placement, reference. The first columns
    are page endings. A tied pair sends half its mass to each side.
    """
    n, m = len(ends), len(formulas)
    out = np.zeros((len(MODES), len(query), n + m))
    out[0, :, :n] = 1 / n
    out[1, :, n:] = 1 / m
    out[2] = (out[0] + out[1]) / 2
    diff = (query[:, None, :] - np.vstack((ends, formulas))[None, :, :]) ** 2
    for row, d in zip(
        out[3:], (diff[:, :, :2].sum(-1), diff[:, :, 2], diff.sum(-1)), strict=True
    ):
        delta = d[:, None, n:] - d[:, :n, None]
        left = np.where(abs(delta) <= 1e-10, 0.5, (delta > 0).astype(float))
        row[:, :n] = left.sum(axis=2) / (n * m)
        row[:, n:] = (1 - left).sum(axis=1) / (n * m)
    return out


def winners(scores):
    """Two views by placements by candidates in each of three lists."""
    two, four, eight = scores
    shape = (2, two.shape[1], two.shape[2], four.shape[2], eight.shape[2])
    values = np.stack(
        [
            np.broadcast_to(x, shape)
            for x in (
                two[:, :, :, None, None],
                four[:, :, None, :, None],
                eight[:, :, None, None, :],
            )
        ],
        axis=-1,
    )
    return a.vote(values)


def expectations(probs, calls, digit):
    """The three pairs are drawn independently. Score only after selection."""

    def total(event):
        return np.einsum("ksi,ksj,ksl,sijl->ks", *probs, event, optimize=True)

    right = total(calls == digit)
    skip = total(calls == 0)
    return np.stack([right, 1 - right - skip, skip], axis=-1)


def run(marks, photos, samples, banks, *, choices=None):
    """Optionally specify one selection method per digit in each trial."""
    n = len(t.SHIFTS)
    q = np.stack([measurements(x) for x in samples])
    centers = samples[t.CENTER :: n]
    for bank, (refs, labels) in zip(BANKS, banks, strict=True):
        geom = np.stack([measurements(x) for x in refs])
        raw = a.scores(samples, centers + list(refs))
        results = []
        for i, mark in enumerate(marks):
            ix = slice(i * n, (i + 1) * n)
            probs, values, ending = [], [], []
            for digit, idx in zip(a.DIGITS, c.groups(marks, photos, i), strict=True):
                j = np.flatnonzero(labels == digit)
                w = weights(q[ix], q[t.CENTER :: n][idx], geom[j])
                if choices is not None:
                    w = w[[row[len(probs)] for row in choices]]
                probs.append(w)
                ending.append(w[:, :, : len(idx)].sum(axis=-1))
                values.append(raw[:, ix, np.r_[idx, len(marks) + j]])
            outcomes = expectations(probs, winners(values), mark.digit)
            results.append(np.dstack((outcomes, np.mean(ending, axis=0))))
        yield bank, np.stack(results)


def report(marks, table):
    for group in ("end", "formula"):
        is_end = group == "end"
        for reduced in (False, True):
            omit = t.FLAGGED if is_end else (83,)
            ix = [
                i
                for i, r in enumerate(marks)
                if (r.name == "end") == is_end and (not reduced or r.page not in omit)
            ]
            role = int(not is_end)
            for placement, x in (
                ("center", table[ix, :, t.CENTER, :]),
                ("mean", table[ix].mean(axis=2)),
            ):
                totals = x[:, :, :3].sum(axis=0)
                rate = x[:, :, 3].mean(axis=0)
                print(group, len(ix), placement, "right wrong skip same-role%")
                for mode, v, p in zip(MODES, totals, rate, strict=True):
                    print(
                        mode,
                        *(f"{z:.4f}" for z in v),
                        f"{100 * (p if is_end else 1 - p):.2f}",
                    )
                gain = totals[role, 0] - totals[2, 0]
                recovery = (totals[-1, 0] - totals[2, 0]) / gain if gain > 0 else None
                print(
                    "recovery",
                    round(recovery, 4) if recovery is not None else "undefined",
                    "error change",
                    round(float(totals[-1, 1] - totals[2, 1]), 4),
                )


if __name__ == "__main__":
    data = inputs()
    for name, table in run(*data):
        print(name)
        report(data[0], table)
