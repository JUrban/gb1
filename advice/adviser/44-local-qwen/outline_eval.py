"""Reconcile local outline conditions. Load the key only after a complete, verified replay."""
from argparse import ArgumentParser
from collections import Counter
from contextlib import redirect_stdout
import io
import json
from pathlib import Path

from h19_decisions import ARMS, ORDERS, group
from h19_packet import digest, order, require
from h19_read import run, decode
from h19_score import truth, KINDS


def index(rows, count, arms=ARMS):
    require(tuple(arms) in (ARMS, ("target",)), "Unexpected arms")
    items = {f"{i:03d}": {arm: {} for arm in arms} for i in range(1, count+1)}
    for row in rows:
        arm, side, i = row["address"].split("/")
        require(i in items and arm in arms and side in ORDERS and side not in items[i][arm],
                "Unknown or duplicate assignment")
        items[i][arm][side] = row["pick"]
    require(len(rows) == count*len(ORDERS)*len(arms), "Missing decisions")
    return items


def quality(items, labels, ordered, kinds):
    require(set(ordered) == set(labels) and len(ordered) == len(labels) == len(items) and
            Counter(k for k, _ in labels.values()) == kinds, "Unpaired items")
    by_address = {k: items[f"{n:03}"] for n, k in enumerate(ordered, 1)}
    results = {}
    for kind in kinds:
        selected = {k: v for k, (t, v) in labels.items() if t == kind}
        results[kind] = group(selected, {k: by_address[k] for k in selected}, controls=kind == "control")
    return results


def costs(rows, out):
    counts = {arm: Counter() for arm in ARMS}
    bodies = {arm: set() for arm in ARMS}
    for r in rows:
        arm = r["address"].split("/")[0]
        record = decode((out/r["file"]).read_bytes())
        require(record["sha256"] == r["request"], "Inconsistent response hash")
        usage = record["usage"]
        for field in ("prompt_tokens", "completion_tokens"):
            require(type(usage[field]) is int and usage[field] >= 0, "Invalid cost")
        counts[arm].update(requests=1, prompt=usage["prompt_tokens"], generated=usage["completion_tokens"])
        bodies[arm].add(r["request"])
    return {arm: dict(v, unique=len(bodies[arm])) for arm, v in counts.items()}


def sealed(packet, out, replay, count, expected_unique, arms=ARMS):
    h = (out/"answers.sha256").read_text().split()[0]
    require(digest((out/"frozen.json").read_bytes()) == h, "Seal missing or changed")
    with redirect_stdout(io.StringIO()):
        rows = replay(packet, out, "replay")
    require(digest((out/"frozen.json").read_bytes()) == h, "Changed during replay")
    require(len({r["request"] for r in rows}) == expected_unique, "Unexpected request count")
    items = index(rows, count, arms)
    return items, costs(rows, out)


def evaluate(packet, out):
    items, usage = sealed(packet, out, run, 132, 482)
    labels = truth()
    return dict(usage=usage, scores=quality(items, labels, order(labels), KINDS))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--packet", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    print(json.dumps(evaluate(**vars(p.parse_args())), indent=2, sort_keys=True))
