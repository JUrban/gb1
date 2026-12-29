"""Read two terms at a time using only examples from the other photograph."""

import sys
from functools import lru_cache
from itertools import permutations, product
from pathlib import Path
from string import ascii_uppercase

import cv2
import numpy as np
from scipy.optimize import linear_sum_assignment

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "133-joint"))
import reader133 as reader
from joint133 import encode, terms


def operator(s):
    """Symbols have the form A>B, +AB, -AB or unary +A, -A."""
    return ">" if s[1] == ">" else s[0]


def pair(op, a, b):
    return a + ">" + b if op == ">" else op + a + b


def patch(mask, x, y):
    pad = np.pad(mask, ((15, 15), (22, 22)))
    crop = pad[y : y + 31, x : x + 45].astype(float)
    blurred = cv2.GaussianBlur(crop, (0, 0), 1.5, borderType=cv2.BORDER_CONSTANT)
    norm = np.linalg.norm(blurred)
    return blurred / norm if norm else blurred


def similarity(target, source):
    """All displacements use the full norms, even at the edges."""
    source_flat = np.asarray(source).reshape(len(source), -1)
    best = []
    for a in target:
        views = np.lib.stride_tricks.sliding_window_view(
            np.pad(a, ((5, 5), (10, 10))), a.shape
        )
        scores = views.reshape(231, -1) @ source_flat.T
        best.append(scores.max(0))
    return np.rint(reader.SCALE * np.array(best)).astype(np.int64)


def copy_examples(target_ops, examples, sim, reuse):
    """Rows and columns of sim alternate left and right."""
    keys, bank = sorted(target_ops), sorted(examples)
    out = dict.fromkeys(keys)
    scores = sim[::2, ::2] + sim[1::2, 1::2]
    for op in sorted(set(target_ops.values())):
        rows = [i for i, k in enumerate(keys) if target_ops[k] == op]
        cols = sorted(
            (j for j, k in enumerate(bank) if operator(examples[k]) == op),
            key=lambda j: (examples[bank[j]], bank[j]),
        )
        if not cols:
            continue
        block = scores[np.ix_(rows, cols)]
        if reuse:
            ii, jj = range(len(rows)), block.argmax(1)
        else:
            ii, jj = linear_sum_assignment(block, maximize=True)
        for i, j in zip(ii, jj, strict=True):
            out[keys[rows[i]]] = examples[bank[cols[j]]]
    return out


def triples(keys, graph):
    """Keep two binary premises leading to a binary conclusion."""
    groups = []
    used = set()
    for end, parents in sorted(graph.items()):
        if len(parents) != 2 or end not in keys or not parents <= keys:
            continue
        group = (*sorted(parents), end)
        if used.intersection(group):
            raise ValueError("overlapping triples")
        used.update(group)
        groups.append(group)
    return groups


@lru_cache(None)
def triangles(n):
    """The first pair shares b with the second, and a with the conclusion."""
    out = []
    for a, b, c in permutations(range(n), 3):
        for p, q, r in product(((a, b), (b, a)), ((b, c), (c, b)), ((a, c), (c, a))):
            out.append(p + q + r)
    return np.asarray(sorted(out))


@lru_cache(None)
def legal(pattern):
    options = []
    for bits in product((0, 1), repeat=6):
        p, q, r = [encode(s, bits[2 * i : 2 * i + 2]) for i, s in enumerate(pattern)]
        if reader.logic132.valid(tuple(sorted((p, q))), r):
            options.append(bits)
    return np.asarray(options, dtype=np.int64).reshape(-1, 6)


def settle(forms, scores):
    """Canonicalize predicate names for the cache. No existence assumptions."""
    abc = sorted(set("".join(forms)) & set(ascii_uppercase))
    if len(abc) != 3:
        raise ValueError("expected a triangle")
    table = str.maketrans("".join(abc), "ABC")
    options = legal(tuple(s.translate(table) for s in forms))
    if not len(options):
        return scores > 0
    return options[np.argmax(options @ scores)]


def compose(ops, alphabet, scores, bars, groups, restrictions=None):
    keys = sorted(ops)
    starts = {k: 2 * i for i, k in enumerate(keys)}

    def read(letters, signs):
        return {
            k: encode(
                pair(ops[k], alphabet[letters[i]], alphabet[letters[i + 1]]),
                signs[i : i + 2],
            )
            for k, i in starts.items()
        }

    letters = scores.argmax(1)
    raw = read(letters, bars > 0)
    bits = (bars > 0).astype(int)
    for group in groups:
        choices = (
            triangles(len(alphabet)) if restrictions is None else restrictions[group]
        )
        rows = np.array([starts[k] + side for k in group for side in range(2)])
        totals = scores[rows, choices].sum(1)
        letters[rows] = choices[totals.argmax()]
        forms = tuple(
            pair(ops[k], alphabet[letters[i]], alphabet[letters[i + 1]])
            for k, i in zip(group, rows[::2], strict=True)
        )
        bits[rows] = settle(forms, bars[rows])
    return {
        "parts": raw,
        "triangle": read(letters, bars > 0),
        "proof": read(letters, bits),
    }


def prepare(coords, layout):
    """layout gives only operator and arity, including for unary context."""
    dummy = {
        k: pair(op, "X", "X") if n == 2 else op + "X" for k, (op, n) in layout.items()
    }
    slots, x, photos, graph = reader.inputs(coords, dummy)
    images = reader.ink132.images(coords)
    crops = []
    for k, side in slots:
        p, u, v = coords[k]
        dx = ((-43, 44) if layout[k][0] == ">" else (-27, 41))[side]
        crops.append(patch(images[p], u + dx, v))
    return slots, x, photos, graph, np.array(crops)


def fold(prepared, photo, ops, examples):
    """Read a target photograph given its operators and the other photo’s key."""
    slots, x, photos, graph, crops = prepared
    test = photos == photo
    for flag, keys in ((True, ops), (False, examples)):
        if [slot for slot, t in zip(slots, test, strict=True) if t == flag] != [
            (k, i) for k in sorted(keys) for i in range(2)
        ]:
            raise ValueError("photo split or slot order")
    source = [c for k in sorted(examples) for c in terms(examples[k])]
    labels = np.array([c.upper() for c in source])
    alphabet = tuple(sorted(set(labels.tolist())))
    y = np.array([int(c.islower()) for c in source])
    bars = np.rint(reader.SCALE * reader.train_predict(x[~test], y, x[test])).astype(
        np.int64
    )
    sim = similarity(crops[test], crops[~test])
    scores = np.column_stack([sim[:, labels == c].max(1) for c in alphabet])
    copies = {
        name: copy_examples(ops, examples, sim, reuse)
        for name, reuse in (("once", False), ("reuse", True))
    }
    return copies, (ops, alphabet, scores, bars, triples(set(ops), graph))
