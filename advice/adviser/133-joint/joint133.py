"""Exact search over the polarity assignments in each connected proof."""

from dataclasses import dataclass
from itertools import product

import numpy as np

from reader133 import logic132

# isort: split
from check132 import IMPORT


def terms(s):
    return (s[0], s[2]) if s[1] == ">" else (s[1], s[2])


def encode(s, bits):
    a, b = (ch.lower() if v else ch for ch, v in zip(terms(s), bits, strict=True))
    return a + ">" + b if s[1] == ">" else s[0] + a + b


def components(keys, graph):
    remaining = set(keys)
    while remaining:
        group = {min(remaining)}
        while True:
            old = len(group)
            for k, ps in graph.items():
                if k in group or group.intersection(ps):
                    group.update(ps)
                    group.add(k)
            if len(group) == old:
                break
        if not group <= remaining:
            raise ValueError("invalid graph")
        remaining -= group
        yield tuple(sorted(group))


@dataclass
class Proof:
    nodes: tuple
    idx: np.ndarray
    options: np.ndarray


def compile_proofs(skeleton, graph, slots):
    if any(s != s.upper() for s in skeleton.values()):
        raise ValueError("masked input required")
    lookup = {slot: i for i, slot in enumerate(slots)}
    if len(lookup) != len(slots):
        raise ValueError("repeated site")
    result = []
    for nodes in components(skeleton, graph):
        binary = [k for k in nodes if len(skeleton[k]) == 3]
        idx = np.array(
            [lookup[k, side] for k in binary for side in range(2)], dtype=int
        )
        if len(idx) > 14:
            raise ValueError("unexpected component size")
        options = []
        for bits in product((0, 1), repeat=len(idx)):
            reading = {k: skeleton[k] for k in nodes}
            for i, k in enumerate(binary):
                reading[k] = encode(skeleton[k], bits[2 * i : 2 * i + 2])
            if all(
                logic132.valid(
                    tuple(sorted(reading[p] for p in graph[k])) + IMPORT.get(k, ()),
                    reading[k],
                )
                for k in nodes
                if k in graph
            ):
                options.append(bits)
        if not options:
            raise ValueError(f"no valid completion on {nodes}")
        result.append(Proof(nodes, idx, np.array(options, dtype=np.int64)))
    return result


def joint(scores, proofs):
    """Argmax returns the first maximizer in lexicographic bit order."""
    output = np.full(len(scores), -1, dtype=np.int64)
    for p in proofs:
        output[p.idx] = p.options[np.argmax(p.options @ scores[p.idx])]
    if np.any(output < 0):
        raise ValueError("unassigned position")
    return output
