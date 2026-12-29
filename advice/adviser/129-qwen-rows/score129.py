"""Verify the sealed image requests before reading the two typing passes. Emit sums only."""
from argparse import ArgumentParser
from collections import Counter
import contextlib
import io
import json
from pathlib import Path
import re

import read129 as r
from read129 import check
from scipy.optimize import linear_sum_assignment

PLAN = "64b9b9b3cd489207ccbc55e55d56e1b766ba9af1fcb785416c86efe979cc9c31"
SIZES = "731d77ac231676c28820681f86cda84a9876efa8e2c5ba43dfb49fc3ff4fdc10"


def parse(reply):
    from formulas import fnorm
    invalid = ("invalid", ())
    try:
        v = r.engine.decode(reply["content"]) if reply.get("finish") == "stop" else None
    except (ValueError, KeyError, TypeError):
        return invalid
    if (type(v) is not dict or set(v) != set(r.FIELDS)
            or not all(type(x) is str for x in v.values())
            or v["image"] not in ("seen", "unavailable")):
        return invalid
    raw = v["answer"].strip()
    if raw == "not determined":
        return v["image"] + "_pass", ()
    if (v["image"] != "seen" or not v["ink"].strip()
            or not re.fullmatch(r"\$[^$]+\$", raw)):
        return invalid
    signs = tuple(fnorm(raw) or ())
    return ("formula", signs) if signs else invalid


def swap(lengths, photos):
    # Both axes use the original sorted inventory. A forbidden edge costs
    # more than any feasible assignment. Check feasibility again afterwards.
    n = len(photos)
    check(n == len(lengths) and n > 1)
    cost = n * max(lengths) + 1
    matrix = [[cost if photos[i] == photos[j] else abs(x - y)
               for j, y in enumerate(lengths)] for i, x in enumerate(lengths)]
    a, b = linear_sum_assignment(matrix)
    check(list(a) == list(range(n)) and sorted(b) == list(range(n)))
    check(all(photos[i] != photos[j] for i, j in zip(a, b)))
    return list(map(int, b))


def compare(ids, truth, predictions, photos, other, plain):
    from formulas import dist, plain_letters
    def norm(a):
        return plain_letters(a) if plain else a
    def loss(i, j):
        return dist(norm(truth[i]), norm(predictions[j]))
    good = [loss(i, i) for i in ids]
    bad = [loss(i, other[i]) for i in ids]
    changes = [y - x for x, y in zip(good, bad)]
    return dict(correct_photo=dict(exact=good.count(0), edits=sum(good)),
                wrong_photo=dict(exact=bad.count(0), edits=sum(bad)),
                saved=sum(changes), wins=sum(d > 0 for d in changes),
                ties=changes.count(0), losses=sum(d < 0 for d in changes),
                win_photos=len({photos[i] for i, d in zip(ids, changes) if d > 0}))


def report(items, plan, replies):
    import inventory129 as inv
    photos = [inv.pool.photo(name) for (name, _), _ in items]
    truth = [g for _, g in items]
    sizes = list(map(len, truth))
    check(len(items) == 75 and min(sizes) >= 4)
    other = swap(sizes, photos)
    check(r.digest(bytes(other)) == "b16ae0b7c142b36c6c6bd992013eb8e61434553430e97ae91862867e55d3acf0")
    offers = {}
    for job, answer in zip(plan, replies, strict=True):
        k = job["case"], job["scale"]
        check(k not in offers)
        offers[k] = parse(answer)
    missing = offers.pop((0, 0))
    check(set(offers) == {(i, 1) for i in range(len(items))})
    readings = [offers[i, 1][1] for i in range(len(items))]
    def subset(ids):
        return dict(n=len(ids), signs=sum(sizes[i] for i in ids),
                    photos=len({photos[i] for i in ids}),
                    outcomes=Counter(offers[i, 1][0] for i in ids),
                    same_truth=sum(truth[i] == truth[other[i]] for i in ids),
                    length_gap=sum(abs(sizes[i] - sizes[other[i]]) for i in ids),
                    strict=compare(ids, truth, readings, photos, other, False),
                    plain=compare(ids, truth, readings, photos, other, True))
    return dict(no_image=missing[0], all=subset(range(len(items))),
                four_to_six=subset([i for i, n in enumerate(sizes) if n <= 6]),
                seven_plus=subset([i for i, n in enumerate(sizes) if n >= 7]))


def audit(dest):
    for name, pin in (("plan.json", PLAN), ("sizes.json", SIZES)):
        check(r.digest((dest / name).read_bytes()) == pin)
    with contextlib.redirect_stdout(io.StringIO()):
        plan, replies, seal = r.run(dest, "replay")
    import prepare129 as prep
    from qwen_local import encoded
    check(r.digest(encoded(prep.packet()) + b"\n") == r.PACKET)
    result = report(list(prep.inv.cases()), plan, replies)
    return dict(plan=PLAN, replay=seal, results=result)


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("dest", type=Path)
    opt = cli.parse_args()
    print(json.dumps(audit(opt.dest.resolve()), indent=2, sort_keys=True))
