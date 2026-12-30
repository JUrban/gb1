"""Select one question per independent replay and measure transfer to other photos."""

from typing import NamedTuple

import numpy as np


class State(NamedTuple):
    asked: np.ndarray
    untouched: np.ndarray
    prediction: np.ndarray
    best: np.ndarray
    stable: np.ndarray


def read(table, data, q, answers):
    # q is a matrix of starting galleries, one per replay.
    batch, k = q.shape
    idx = np.arange(batch)[:, None]
    scores = table.sim.T[q]
    pred = answers[idx, scores.argmax(1)]
    best = scores.max(1)
    del scores
    asked = np.zeros_like(pred, dtype=bool)
    asked[idx, q] = True
    used = np.zeros((batch, data.rows.max() + 1), dtype=bool)
    used[idx, data.rows[q]] = True
    stable = np.ones_like(asked)
    # At its best placement the example must beat each rival's worst.
    # Scale integer scores to put order into the low bits for ties.
    priority = np.arange(k)[None, :, None]
    for lo, hi in zip(table.low, table.high, strict=True):
        barrier = (k * lo.T[q] - priority).max(1, keepdims=True)
        possible = (k * hi.T[q] - priority) >= barrier
        stable &= ~np.any(possible & (answers[:, :, None] != pred[:, None, :]), axis=1)
    return State(asked, ~used[:, data.rows], pred, best, stable)


def coverage(sim, best, pairs, keep):
    """How much can this pair improve the visual match at unlabeled sites?"""
    a, b = pairs.T
    new = np.maximum(sim.T[a], sim.T[b])
    # Bound peak memory even on the photograph with 100 pairs.
    out = np.empty((len(best), len(a)), dtype=np.int64)
    for j in range(0, len(best), 64):
        k = slice(j, j + 64)
        gain = np.maximum(new[None, :, :] - best[k, None, :], 0)
        out[k] = (gain * keep[k, None, :]).sum(-1)
    return out


def choices(table, state, pairs, strict, recipients=None):
    a, b = pairs.T
    valid = ~(state.asked[:, a] | state.asked[:, b])
    repeat = valid & (state.prediction[:, a] == state.prediction[:, b])
    if strict:
        repeat &= state.stable[:, a] & state.stable[:, b]
    familiarity = state.best[:, a] + state.best[:, b]
    direct = table.direct[a, b]
    inf = np.iinfo(np.int64).max
    least = np.where(valid, familiarity, inf).argmin(1)
    n = repeat.sum(1)

    def prefer(score):
        return np.where(n, np.where(repeat, score, inf).argmin(1), least)

    policies = {
        "least": least,
        "first": np.where(n, repeat.argmax(1), least),
        "least-repeat": prefer(familiarity),
        "apart": prefer(direct),
        "alike": prefer(-direct),
    }
    if recipients is not None:
        gain = coverage(table.sim, state.best, pairs, recipients)
        unrestricted = np.where(valid, gain, -1).argmax(1)
        policies["early"] = valid.argmax(1)
        policies["reuse"] = unrestricted
        policies["reuse-repeat"] = np.where(n, prefer(-gain), unrestricted)
    return valid.any(1), n, policies


def teach(table, state, a, b, replies):
    # Append the two examples. The original gallery wins ties.
    sa, sb = table.sim.T[a], table.sim.T[b]
    proposed = np.where(sa >= sb, replies[:, 0, None], replies[:, 1, None])
    return np.where(np.maximum(sa, sb) > state.best, proposed, state.prediction)


def exact(data, correct):
    return np.logical_and.reduceat(
        correct[:, np.concatenate(data.groups)],
        np.cumsum([0] + list(map(len, data.groups[:-1]))),
        axis=1,
    )


def evaluate(table, data, q, y, strict=False, omit=None, controls=False):
    """Stack independent questions in photo order. Keep abstentions with zero gain."""
    batch = len(q)
    ix = np.arange(batch)
    state = read(table, data, q, y[q])
    base = state.prediction == y
    exact_before = exact(data, base)
    first = np.array([g[0] for g in data.groups])
    records = []
    for photo, pairs in enumerate(data.pairs):
        if photo == omit:
            continue
        keep = state.untouched & (data.photos != photo)
        if omit is not None:
            keep &= data.photos != omit
        spans = keep[:, first]
        valid, n, policies = choices(
            table, state, pairs, strict, keep if controls else None
        )
        result = {
            "photo": np.full(batch, photo),
            "trial": ix,
            "valid": valid,
            "repeats": n,
            "sites": keep.sum(1),
            "before": (base & keep).sum(1),
            "spans": spans.sum(1),
            "whole": (spans & exact_before).sum(1),
        }
        for name, j in policies.items():
            # A dummy pair may be indexed when none is valid. Never teach or
            # give credit in those trials.
            a, b = pairs[j].T
            new = teach(table, state, a, b, y[pairs[j]])
            after = np.where(valid[:, None], new == y, base)
            whole = exact(data, after)
            fixes = (keep & after & ~base).sum(1)
            harms = (keep & base & ~after).sum(1)
            different = (y[a] != y[b]) & valid
            right = base[ix, a] & base[ix, b] & valid
            novel = valid & ((y[a, None] != y[q]).all(1) | (y[b, None] != y[q]).all(1))
            metrics = {
                "a": np.where(valid, a, -1),
                "b": np.where(valid, b, -1),
                "different": different,
                "right": right,
                "novel": novel,
                "fix": fixes,
                "harm": harms,
                "net": fixes - harms,
                "exact": (spans & whole).sum(1) - result["whole"],
            }
            if controls:
                guesses = state.prediction[ix[:, None], pairs[j]]
                free = teach(table, state, a, b, guesses) == y
                metrics["unverified"] = (
                    (keep & free).sum(1) - result["before"]
                ) * valid
            result.update({(name, m): v for m, v in metrics.items()})
        records.append(result)
    return {k: np.concatenate([x[k] for x in records]) for k in records[0]}
