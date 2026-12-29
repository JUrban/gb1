"""Group proof positions by equality or opposition across every legal reading."""

from collections import defaultdict
from dataclasses import dataclass

import numpy as np


@dataclass
class Group:
    proof: str
    photo: str
    indices: np.ndarray
    bits: np.ndarray
    kind: str


def partition(proofs, photos):
    groups = []
    for proof in proofs:
        if len(set(photos[proof.idx])) != 1:
            raise ValueError("proof spans photographs")
        photo = str(photos[proof.idx[0]])
        bins = defaultdict(list)
        for j, col in enumerate(proof.options.T):
            # Same signature iff two columns agree always or disagree always.
            bins[tuple(col ^ col[0])].append(j)
        free = 0
        for signature, js in bins.items():
            bits = proof.options[0, js]
            kind = "fixed"
            if any(signature):
                free += 1
                if bits[0]:
                    raise ValueError("first solution must be lexicographic")
                if len(set(bits)) > 1:
                    kind = "contrast"
                else:
                    kind = "repeat" if len(bits) > 1 else "singleton"
            groups.append(Group(proof.nodes[0], photo, proof.idx[js], bits, kind))
        # Each legal row chooses a bit per free group. Check the Cartesian
        # product before deciding each group independently.
        if (
            len(np.unique(proof.options, axis=0)) != len(proof.options)
            or len(proof.options) != 2**free
        ):
            raise ValueError("legal readings have higher order constraints")
    if sorted(i for g in groups for i in g.indices) != list(range(len(photos))):
        raise ValueError("positions must form a partition")
    return groups


def means(g, peak):
    values = peak[g.indices]
    if g.kind == "contrast":
        return tuple(values[g.bits == bit].mean() for bit in (0, 1))
    return (values.mean(),)


def calibration(groups, averages, mode):
    """One threshold for each omitted proof. No reference labels."""
    if mode not in ("local", "repeat", "away"):
        raise ValueError(mode)
    donor = "repeat" if mode == "repeat" else "contrast"
    votes = defaultdict(list)
    for g, side in zip(groups, averages, strict=True):
        if g.kind == donor:
            votes[g.photo].append((g.proof, sum(side) / len(side)))
    thresholds = {}
    for target in groups:
        if target.proof in thresholds:
            continue
        usable = [
            v
            for photo, donors in votes.items()
            if (target.photo != photo) == (mode == "away")
            for other, v in donors
            if other != target.proof
        ]
        if not usable:
            raise ValueError("no calibration groups")
        thresholds[target.proof] = float(np.median(usable))
    return thresholds


def decode(groups, peak, mode="local"):
    """Use integer millionths for peak scores. Ties take the first reading."""
    averages = [means(g, peak) for g in groups]
    thresholds = calibration(groups, averages, mode)
    pred = np.empty(len(peak), dtype=int)
    independent = np.empty_like(pred)
    for g, side in zip(groups, averages, strict=True):
        cut = thresholds[g.proof]
        independent[g.indices] = peak[g.indices] > cut
        if g.kind == "contrast":
            pred[g.indices] = g.bits ^ int(side[0] > side[1])
        elif g.kind == "fixed":
            pred[g.indices] = g.bits
        else:
            pred[g.indices] = int(side[0] > cut)
    return pred, independent, thresholds
