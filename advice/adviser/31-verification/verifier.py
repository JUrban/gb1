"""An independent check of a supplied spelling using only the automatic token images at test time."""

from collections import defaultdict
from math import sqrt

import numpy as np
from scipy.linalg import cho_factor, cho_solve
from scipy.sparse import csr_matrix


def signature(w):
    if not w:
        raise ValueError("empty spelling")
    for level in (1, 2, 4):
        keys = sorted(
            {(level, (2 * j + 1) * level // (2 * len(w)), c) for j, c in enumerate(w)}
        )
        for k in keys:
            yield k, 0.5 / sqrt(len(keys))
    grams = sorted({(0, 0, a + b) for a, b in zip("^" + w, w + "$", strict=True)})
    for k in grams:
        yield k, 0.5 / sqrt(len(grams))


def encode(words, index=None):
    fit = index is None
    if fit:
        index = {}
    rows, cols, data = [], [], []
    for i, w in enumerate(words):
        for k, value in signature(w):
            if fit:
                index.setdefault(k, len(index))
            if k in index:
                rows.append(i)
                cols.append(index[k])
                data.append(value)
    return csr_matrix((data, (rows, cols)), shape=(len(words), len(index))), index


def unit(x):
    return x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-12)


class Verifier:
    def __init__(self, x, w):
        self.features = unit(x.astype(float))
        self.target, self.index = encode(w)
        self.by = defaultdict(list)
        for i, k in enumerate(w):
            self.by[k].append(i)
        gram = (self.features @ self.features.T) ** 2
        gram.flat[:: len(x) + 1] += 0.1
        self.fit = cho_factor(gram, lower=True, check_finite=True)

    def predict(self, q):
        sim = unit(q.astype(float)) @ self.features.T
        coef = cho_solve(self.fit, (sim**2).T)
        return sim, unit((self.target.T @ coef).T)

    def lookup(self, predicted, ids, words):
        sim, z = predicted
        if not len(ids):
            raise ValueError("no automatic tokens")
        phoc, _ = encode(words, self.index)
        letters = phoc @ z[ids].T
        cosine = np.zeros_like(letters)
        counts = []
        for i, w in enumerate(words):
            sources = self.by.get(w, [])
            counts.append(len(sources))
            if sources:
                cosine[i] = np.max(sim[np.ix_(ids, sources)], axis=1)
        return counts, letters, cosine


def region(values):
    m, n = values.shape
    delta = np.abs(
        (np.arange(m)[:, None] + 0.5) / m - (np.arange(n)[None, :] + 0.5) / n
    )
    use = delta <= 0.20 + 1e-12
    use[np.arange(m), delta.argmin(axis=1)] = True
    return np.max(np.where(use, values, -np.inf), axis=1)


def verify(v, predicted, ids, words):
    if not words:
        return []
    freq, letters, cosine = v.lookup(predicted, ids, words)
    return [
        {
            "frequency": n,
            "letter": float(a),
            "wide": float(b),
            "exact": float(c),
            "exact_wide": float(d),
        }
        for n, a, b, c, d in zip(
            freq,
            region(letters),
            letters.max(axis=1),
            region(cosine),
            cosine.max(axis=1),
            strict=True,
        )
    ]
