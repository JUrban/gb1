"""Verify the frozen hand-ins, align rival orders, then apply the 122 archive metric."""
from argparse import ArgumentParser
from collections import Counter
import contextlib
import io
import json
from pathlib import Path

import read124 as reader
import prepare124 as prep
from read110 import check, digest, decode
import score122 as base

PLAN = "e517a94537a8cf17054399a6b3249e5e638eaeeef7590ec4c7ec9f674cc5ae1e"
SIZES = "2b7f6ac24d15f958a04604b71cbd2629ade04bac7fcfb1302c8ae75b9cb2919a"


def parse(reply, direction):
    try:
        v = decode(reply.get("content")) if reply.get("finish") == "stop" else None
    except (ValueError, TypeError):
        return "invalid"
    if (type(v) is not dict or set(v) != set(reader.FIELDS)
            or not all(type(x) is str and x.strip() for x in v.values())
            or v["choice"] not in reader.FIELDS["choice"]["enum"]):
        return "invalid"
    choice = v["choice"]
    if choice in ("A", "B") and direction == "reverse":
        return {"A": "B", "B": "A"}[choice]
    return choice


def decision(a, b):
    if "invalid" in (a, b):
        return "invalid"
    return a if a == b else "order_differs"


def inputs():
    packet, cards, stats = prep.build()
    rows, keys = base.c.a.load()
    refs = {(p, r): v for (_, p, r), v in keys.items()}
    check(base.c.machines() == {(r.page, r.line): (r.first, r.final) for r in rows})
    check(len(refs) == len(rows) == 540)
    return packet, cards, stats, refs


def evaluate(cards, refs, plan, replies):
    check(len(cards) == 16)
    votes = {}
    for job, result in zip(plan, replies, strict=True):
        arm, i = job["arm"], job["number"]
        _, direction = arm.split("_")
        check((arm, i) not in votes)
        votes[arm, i] = parse(result, direction)
    check(set(votes) == set(reader.jobs()))
    output = {}
    decisions = {}
    for view in reader.VIEWS:
        selected, counts = [], Counter()
        for i, (q, pair, _) in enumerate(cards, 1):
            a, b = [votes[view + "_" + direction, i] for direction in reader.ORDERS]
            choice = decision(a, b)
            counts[choice] += 1
            word = {"A": pair[0], "B": pair[1]}.get(choice)
            selected.append((q, word))
        decisions[view] = [w for _, w in selected]
        output[view] = dict(choices=counts, all=base.assess(selected, refs),
                            without_09_15=base.assess(
                                [x for i, x in enumerate(selected, 1) if i not in (9, 15)], refs))
    controls = base.assess([(q, q.site.pair[0]) for q, _, _ in cards], refs)
    check((controls["fix"], controls["harm"], controls["net"]) == (4, 12, -8))
    return dict(views=output, always_switch=controls,
                invalid_replies=sum(v == "invalid" for v in votes.values()),
                net_contrast_minus_unrelated={
                    key: output["contrast"][key]["net"] - output["unrelated"][key]["net"]
                    for key in ("all", "without_09_15")},
                changed_from_alone=sum(x != y for x, y in zip(
                    decisions["alone"], decisions["contrast"], strict=True)))


def audit(dest):
    check(digest((dest / "plan.json").read_bytes()) == PLAN)
    check(digest((dest / "sizes.json").read_bytes()) == SIZES)
    with contextlib.redirect_stdout(io.StringIO()):
        plan, replies, seal = reader.run(dest, "replay")
    packet, cards, stats, refs = inputs()
    check(decode((dest / "packet.json").read_bytes()) == packet)
    return dict(plan=PLAN, replay=seal, panel=stats,
                results=evaluate(cards, refs, plan, replies))


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("dest", type=Path)
    opt = cli.parse_args()
    print(json.dumps(audit(opt.dest.resolve()), indent=2, sort_keys=True))
