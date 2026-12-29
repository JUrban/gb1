"""Find contrapositive steps from operators and arities, then compare their readings."""

import sys
from collections import Counter
from dataclasses import dataclass
from itertools import combinations, permutations, product
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "141-junctions"))
import shift141 as shift

# isort: split
from joint133 import compile_proofs, encode, joint, terms

t = shift.t
reader = t.e.reader


def layout(statement):
    return (">" if statement[1] == ">" else statement[0], len(statement) - 1)


def matches(graph, pages, shapes, reverse=True):
    """Each tuple starts with the left conclusion. A swap moves both conclusions."""
    candidates = []
    degree = Counter()
    for a, b in combinations(sorted(graph), 2):
        left = (a, *sorted(graph[a]))
        right = (b, *sorted(graph[b]))
        if pages[a] != pages[b] or len(left) != len(right) or set(left) & set(right):
            continue
        for perm in permutations(right):
            if (perm[0] != b) != reverse:
                continue
            pairs = tuple(zip(left, perm, strict=True))
            for i, j in pairs:
                op, n = shapes[i]
                if (i == a) != (j == b):
                    op = {"+": "-", "-": "+"}.get(op)
                if (op, n) != shapes[j]:
                    break
            else:
                degree.update([a, b])
                candidates.append(((a, b), pairs))
    unique = [p for (a, b), p in candidates if degree[a] == degree[b] == 1]
    return candidates, unique


def names(s):
    return "".join(terms(s)).upper() if len(s) == 3 else s[1].upper()


def slots_for(pairs, slots):
    pos = {site: i for i, site in enumerate(slots)}
    return [(pos[a, j], pos[b, j]) for a, b in pairs if (a, 0) in pos for j in (0, 1)]


@dataclass
class Link:
    idx: np.ndarray
    options: np.ndarray
    pairs: tuple


def compile_links(groups, proofs, skeleton, slots):
    """Join local proof alternatives without selecting any particular polarity."""
    owner = {k: i for i, p in enumerate(proofs) for k in p.nodes}
    used = set()
    result = []
    for pairs in groups:
        if any(names(skeleton[a]) != names(skeleton[b]) for a, b in pairs):
            continue
        ids = {owner[k] for pair in pairs for k in pair}
        if len(ids) != 2 or used & ids:
            raise ValueError("expected independent pairs of proofs")
        used.update(ids)
        p, q = (proofs[i] for i in sorted(ids))
        idx = np.r_[p.idx, q.idx]
        position = {i: j for j, i in enumerate(idx)}
        eq = [(position[i], position[j]) for i, j in slots_for(pairs, slots)]
        options = np.array([np.r_[x, y] for x, y in product(p.options, q.options)])
        kept = [v for v in options if all(v[i] == v[j] for i, j in eq)]
        if not kept:
            raise ValueError("no shared option")
        result.append(Link(idx, np.array(kept), pairs))
    return result


def combine(scores, proofs, links, evidence):
    """No transfer on ties. Veto the whole paired update if it erases a detected bar."""
    local = joint(scores, proofs)
    paired = local.copy()
    guarded = local.copy()
    ties = 0
    for link in links:
        ix = link.idx
        values = link.options @ scores[ix]
        best = link.options[values == values.max()]
        if len(best) != 1:
            ties += 1
            continue
        candidate = best[0]
        paired[ix] = candidate
        if not np.any((local[ix] > candidate) & (evidence[ix] > 0)):
            guarded[ix] = candidate
    return local, paired, guarded, ties


def hidden(pred, groups, slots, scores):
    """Use only matching predicted binary names and their two image scores."""
    result = pred.copy()
    used = []
    index = {site: i for i, site in enumerate(slots)}
    for pairs in groups:
        for a, b in pairs:
            if a not in pred or b not in pred or names(pred[a]) != names(pred[b]):
                continue
            if len(pred[a]) != 3:
                continue
            used.append((a, b))
            sums = [int(scores[index[a, j]]) + int(scores[index[b, j]]) for j in (0, 1)]
            for k in (a, b):
                result[k] = encode(
                    pred[k].upper(),
                    [
                        v > 0 if v else c.islower()
                        for v, c in zip(sums, terms(pred[k]), strict=True)
                    ],
                )
    return result, used


def setup(d):
    coords, _, _ = reader.logic132.read()
    shapes = {k: layout(v) for k, v in d.skeleton.items()}
    pages = {k: xyz[0] for k, xyz in coords.items()}
    proofs = compile_proofs(d.skeleton, d.graph, d.slots)
    _, groups = matches(d.graph, pages, shapes)
    links = compile_links(groups, proofs, d.skeleton, d.slots)
    return coords, shapes, pages, proofs, groups, links
