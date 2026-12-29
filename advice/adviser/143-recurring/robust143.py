"""Photo-deletion and uniform controls for a sequential letter gallery."""

from collections import Counter
from random import Random

import numpy as np

import letters143 as r
import stream143 as s


def deletions(sites, y, sim):
    for drop in s.indexed(sites):
        keep = np.ones(len(y), bool)
        keep[drop] = False
        subset = [site for i, site in enumerate(sites) if keep[i]]
        order = s.indexed(subset)
        result = s.compare(sim[np.ix_(keep, keep)], y[keep], order)
        a, b = (result[k] for k in s.POLICIES)
        yield (
            sorted({sites[i].page for i in drop}),
            a["n"],
            np.subtract(a["scores"], b["scores"]),
        )


def uniform(sim, y, order, rng):
    choices = [int(rng.choice(ids)) for ids in order]
    current = np.full(len(y), "")
    for n, ids in enumerate(order, 1):
        current[ids] = s.read(sim, y, choices[:n], ids)[0]
    revisit = s.read(sim, y, choices, np.arange(len(y)))[0]
    return choices, np.stack((current, revisit))


def random_trials(y, sim, order, n=2048):
    rng = Random(143)
    chosen, _, now, later = s.pass_once(sim, y, order, "recurring")
    ref = np.stack((now, later)) == y
    for _ in range(n):
        queries, pred = uniform(sim, y, order, rng)
        keep = np.ones(len(y), bool)
        keep[queries + chosen] = False
        yield [
            int(keep.sum()),
            *ref[:, keep].sum(1),
            *(pred[:, keep] == y[keep]).sum(1),
        ]


def transfers(sites, y, sim):
    """Where did the useful and harmful later examples come from?"""
    order = s.indexed(sites)
    questions, _, now, later = s.pass_once(sim, y, order, "recurring")
    skip = set(questions + s.pass_once(sim, y, order, "unfamiliar")[0])
    events = Counter()
    for t, ids in enumerate(order):
        available = set(y[questions[: t + 1]])
        for i in ids:
            if i in skip or (now[i] == y[i]) == (later[i] == y[i]):
                continue
            j = max(questions, key=lambda q: sim[i, q])
            if j not in questions[t + 1 :]:
                raise ValueError("expected a later winner")
            events[
                (
                    "fix" if later[i] == y[i] else "harm",
                    sites[j].page,
                    sites[i].page,
                    str(y[j]),
                    "known" if y[j] in available else "new",
                )
            ] += 1
    return events


def report(sites, y, sim):
    print("transfer, source and destination pages, letter, prior availability")
    for key, n in sorted(transfers(sites, y, sim).items()):
        print(*key, n)
    print("omitted, common n, gain before/current/back")
    for row in deletions(sites, y, sim):
        print(*row)
    runs = np.asarray(list(random_trials(y, sim, s.indexed(sites))))
    print("mean n, recurring, random", runs.mean(0))
    diffs = runs[:, 1:3] - runs[:, 3:5]
    print("mean delta", diffs.mean(0))
    print("win/tie/loss", *(a.sum(0) for a in (diffs > 0, diffs == 0, diffs < 0)))


if __name__ == "__main__":
    sites, y = r.inventory()
    x = r.crops(sites)
    report(sites, y, r.optical.similarity(x, x))
