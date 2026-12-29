"""Select one two-letter example in a target photograph and reuse its ink."""

import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "138-repeats"))
sys.path.insert(0, str(HERE.parent / "136-review"))
import archive136 as archive
import read138 as r


@dataclass
class PageSet:
    ops: dict
    alphabet: tuple
    scores: np.ndarray
    bars: np.ndarray
    groups: list
    sims: np.ndarray

    @property
    def keys(self):
        return sorted(self.ops)

    @property
    def outside(self):
        return set(self.ops).difference(*self.groups)

    def predict(self, alphabet, scores):
        return r.compose(self.ops, alphabet, scores, self.bars, self.groups)["proof"]

    def initial(self):
        return self.predict(self.alphabet, self.scores)

    def rank(self, policy, eligible=None):
        """Only candidate addresses are screened. Recipients still include unrouteable rows."""
        old = self.scores.max(axis=1)
        sites = self.outside if policy == "outside" else set(self.ops)
        allowed = sites if eligible is None else sites & eligible
        if policy == "unfamiliar":
            values = -old.reshape(-1, 2).sum(axis=1)
        elif policy in ("recurring", "outside"):
            # Left and right crops compete for each recipient position.
            best = self.sims.reshape(len(old), -1, 2).max(axis=2)
            gains = (
                np.maximum(0, best - old[:, None])
                .reshape(len(self.ops), 2, -1)
                .sum(axis=1)
            )
            np.fill_diagonal(gains, 0)
            values = gains[[k in sites for k in self.keys]].sum(0)
        else:
            raise ValueError(policy)
        return sorted(
            (
                (k, int(v))
                for k, v in zip(self.keys, values, strict=True)
                if k in allowed
            ),
            key=lambda p: (-p[1], p[0]),
        )

    def expand(self, ask, reply):
        """Return a fresh score matrix for just this simulated request."""
        if len(reply) != 2 or any(c not in "ABMPS" for c in reply):
            raise ValueError(reply)
        alphabet = tuple(sorted(set(self.alphabet).union(reply)))
        scores = np.zeros((len(self.scores), len(alphabet)), dtype=self.scores.dtype)
        scores[:, [alphabet.index(c) for c in self.alphabet]] = self.scores
        start = 2 * self.keys.index(ask)
        for i, c in enumerate(reply):
            incoming = self.sims[:, start + i].copy()
            incoming[start : start + 2] = 0
            j = alphabet.index(c)
            scores[:, j] = np.maximum(scores[:, j], incoming)
        return alphabet, scores

    def teach(self, ask, reply, outside=False):
        if reply is None:
            return self.initial()
        if outside and ask not in self.outside:
            raise ValueError(ask)
        result = self.predict(*self.expand(ask, reply))
        if outside:
            # The enlarged alphabet must not change any protected proof.
            result.update(
                {k: v for k, v in self.initial().items() if k not in self.outside}
            )
        return result


def photographs():
    coords, key, _ = r.reader.logic132.read()
    layout = {k: (r.operator(s), len(s) - 1) for k, s in key.items()}
    data = r.prepare(coords, layout)
    _, _, photos, _, crops = data
    for photo in sorted(set(photos)):
        test = photos == photo
        keys = [
            k
            for (k, side), keep in zip(data[0], test, strict=True)
            if keep and side == 0
        ]
        ops = {k: layout[k][0] for k in keys}
        examples = {k: s for k, s in key.items() if len(s) == 3 and k not in ops}
        _, args = r.fold(data, photo, ops, examples)
        yield (
            photo,
            PageSet(*args, r.similarity(crops[test], crops[test])),
            {k: key[k] for k in keys},
        )


def site(k, op):
    return int(k[:2]), int(k[3:5]), op


def addresses(ops):
    sites = {k: site(k, v) for k, v in ops.items()}
    counts = Counter(sites.values())
    gaps = {p: archive.gap_numbers(p) for p in {s[0] for s in counts}}
    return {k: s for k, s in sites.items() if counts[s] == 1 and s[1] in gaps[s[0]]}


def responses(sites, reader):
    """Index wave 1 by row and operator, without querying either letter name."""
    if reader not in ("c", "f"):
        raise ValueError(reader)
    answers = defaultdict(list)
    for p in sorted({s[0] for s in sites.values()}):
        rows = {row for page, row, _ in sites.values() if page == p}
        path = archive.GAPS / f"answers/wave1/{reader}05/page{p:03}.edits.tsv"
        for line in path.read_text().splitlines():
            col = line.split("\t")
            m = re.fullmatch(r"r(\d+)", col[0])
            if (
                not m
                or int(m[1]) not in rows
                or col[1].lower() not in ("formula", "insert", "replace")
            ):
                continue
            for tex in re.findall(r"\$([^$]+)\$", col[3]):
                if parsed := archive.parse(tex):
                    s = parsed[0]
                    answers[p, int(m[1]), r.operator(s)].append("".join(r.terms(s)))
    return {k: answers[s][0] for k, s in sites.items() if len(answers[s]) == 1}
