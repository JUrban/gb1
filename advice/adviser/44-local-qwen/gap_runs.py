"""Count-only deletion run sensitivity under fixed edit totals on a minimum-cost path."""
from argparse import ArgumentParser
from array import array
import json
from pathlib import Path


def distances(ref, hyp, infix):
    n, m = len(ref), len(hyp)
    cost = [array("I", [0] * (m + 1) if infix else range(m+1))]
    for i, a in enumerate(ref, 1):
        above = cost[-1]
        row = array("I", [i])
        for j, b in enumerate(hyp, 1):
            row.append(min(above[j-1] + (a != b), above[j] + 1, row[-1] + 1))
        cost.append(row)
    optimum = min(cost[n]) if infix else cost[n][m]
    ends = [j for j, c in enumerate(cost[n]) if c == optimum] if infix else [m]
    return cost, optimum, ends


def live_edges(ref, hyp, cost, ends):
    """Traverse only tight edges leading to an optimal endpoint."""
    pending = [(len(ref), j) for j in ends]
    incoming = {}
    while pending:
        i, j = pending.pop()
        if (i, j) in incoming:
            continue
        edges = incoming[i, j] = []
        c = cost[i][j]
        if i and cost[i-1][j] + 1 == c:
            edges.append(((i-1, j), "d"))
        if j and cost[i][j-1] + 1 == c:
            edges.append(((i, j-1), "x"))
        if i and j and cost[i-1][j-1] + (ref[i-1] != hyp[j-1]) == c:
            edges.append(((i-1, j-1), "pair"))
        pending.extend(k for k, _ in edges if k not in incoming)
    return incoming


def attainable(ref, hyp, missing, extra, substituted, infix=True):
    """Set of (runs, missing tokens in runs) for exact counts. A run has length >= 2."""
    if type(infix) is not bool or any(type(v) is not int or v < 0 for v in (missing, extra, substituted)):
        raise ValueError("invalid mode or edit totals")
    cost, optimum, ends = distances(ref, hyp, infix)
    if missing + extra + substituted != optimum:
        return set()
    edges = live_edges(ref, hyp, cost, ends)
    states = {}
    for key in sorted(edges):
        i, j = key
        dest = states[key] = set()
        if not edges[key]:
            if i or (j and not infix):
                raise ValueError("unexpected start")
            dest.add((0, 0, 0, 0, 0))
        for prev, op in edges[key]:
            for d, x, runs, words, tail in states[prev]:
                nd = d + (op == "d")
                nx = x + (op == "x")
                if nd > missing or nx > extra or cost[i][j] - nd - nx > substituted:
                    continue
                if op == "d":
                    # The second deletion starts a run and accounts for both words.
                    dest.add((nd, nx, runs + (tail == 1), words + (0, 2, 1)[tail], min(tail+1, 2)))
                else:
                    dest.add((nd, nx, runs, words, 0))
    return {(r, w) for j in ends for d, x, r, w, _ in states[len(ref), j]
            if (d, x) == (missing, extra)}


def pool(blocks):
    """Block boundaries break runs. Never add marginal minima for different coordinates."""
    if not blocks:
        raise ValueError("empty input")
    combined = {(0, 0)}
    sizes = []
    for k, block in enumerate(blocks, 1):
        options = attainable(**block)
        if not options:
            raise ValueError(f"block {k} has no optimal path with the supplied totals")
        sizes.append(len(options))
        combined = {(r + a, w + b) for r, w in combined for a, b in options}
    missing = sum(b["missing"] for b in blocks)
    return dict(blocks=len(blocks), ambiguous=sum(n > 1 for n in sizes), missing=missing,
                possibilities=[dict(runs=r, run_words=w, singletons=missing-w)
                               for r, w in sorted(combined)])


def example():
    # A unique anchor follows each group, so no deletions join across those boundaries.
    ref, hyp = ["a", "b", "a", "c"], ["a"]
    for i, n in enumerate([0] + [3]*10 + [7] + [1]*17):
        anchor = f"keep{i}"
        ref.extend(["omitted"]*n + [anchor])
        hyp.append(anchor)
    return [dict(ref=ref, hyp=hyp, missing=57, extra=0, substituted=0, infix=False)]


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--blocks", type=Path, help="frozen private JSON array, default is synthetic")
    a = parser.parse_args()
    print(json.dumps(pool(json.loads(a.blocks.read_bytes()) if a.blocks else example()), indent=2))
