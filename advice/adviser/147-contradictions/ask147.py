"""Select with only initial replies, optical similarities, layout and predicted signs."""

from typing import NamedTuple

import numpy as np


class Reading(NamedTuple):
    queries: np.ndarray
    names: np.ndarray
    score: np.ndarray
    current: np.ndarray
    stable: np.ndarray
    eligible: np.ndarray


def initial(evidence, q, answers, extra=None):
    """Rows are trials. A zero in stable means more than one name is possible."""
    batch = np.arange(len(q))[:, None]
    scores = evidence.sim.T[q]
    best = scores.max(1)
    current = answers[batch, scores.argmax(1)]
    # Different exemplars of the same name can win in each view while
    # a third wins the summed score. Anchor to an actual single-view winner.
    anchor = answers[batch, evidence.ranges[0][0].T[q].argmax(1)]
    stable = np.ones_like(best, bool)
    for low, high in evidence.ranges:
        worst = low.T[q]
        for j in range(3):
            peak = high.T[q[:, j]]
            possible = np.ones_like(stable)
            for h in range(3):
                if h != j:
                    possible &= peak > worst[:, h] if h < j else peak >= worst[:, h]
            stable &= ~possible | (anchor == answers[:, j, None])
    eligible = np.ones_like(stable)
    eligible[batch, q] = False
    if extra is not None:
        eligible &= extra
    return Reading(q, answers, best, current, np.where(stable, anchor, 0), eligible)


def first(mask):
    return np.where(mask.any(1), mask.argmax(1), -1)


def choose(layout, read, side, signs):
    """The signs dict may include reference signs only as a separate diagnostic."""
    a, b = layout.ids.T
    allowed = (layout.side == side) & read.eligible[:, a] & read.eligible[:, b]
    candidate = allowed & (read.stable[:, a] != 0) & (read.stable[:, b] != 0)
    same = candidate & (read.stable[:, a] == read.stable[:, b])
    repeated = same & layout.plus
    cost = read.score[:, a] + read.score[:, b]
    choices = {
        name: first(repeated & (bits[:, 0] != bits[:, 1]))
        for name, bits in signs.items()
    }
    choices["plus"] = first(repeated)
    choices["same"] = first(same)
    choices["unfamiliar"] = np.where(
        candidate.any(1), np.where(candidate, cost, np.inf).argmin(1), -1
    )
    return choices


def append(sim, read, asked, reply):
    """Add two examples together, keeping the earlier requests on exact ties."""
    left, right = asked.T
    a, b = sim.T[left], sim.T[right]
    pred = np.where(a >= b, reply[:, 0, None], reply[:, 1, None])
    valid = (reply != 0).all(1)
    return np.where(
        (np.maximum(a, b) > read.score) & valid[:, None], pred, read.current
    )
