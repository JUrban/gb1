"""Reproduce the two serial passes before consulting the two original sets of picks."""
from argparse import ArgumentParser
from collections import Counter
from contextlib import redirect_stdout
from hashlib import sha256
import json
from pathlib import Path
import sys

from control_recount import sealed
from control_stability import index
from serial_read import study

PLAN = "6192363ec9b99affd65c618ac5a648be1e693515b3c01ecfb550d6915dbfe310"


def qualifies(parallel, serial):
    return parallel >= 8 and serial <= 4 and 2*serial <= parallel


def run(rows):
    calls = [r["call"] for r in rows.values()]
    tally = Counter(c["timings"]["cache_n"] for c in calls)
    return dict(picks=dict(Counter(r["answer"] for r in rows.values())),
                cache_tokens={str(k):tally[k] for k in sorted(tally)},
                prompt=sum(c["usage"]["prompt_tokens"] for c in calls),
                generated=sum(c["usage"]["completion_tokens"] for c in calls),
                sum_request_seconds=round(sum(c["seconds"] for c in calls), 3))


def paired(x, y):
    if x.keys() != y.keys() or not x or any((p,i,not r) not in x for p,i,r in x):
        raise ValueError("Both orders required for both passes")
    def edits(data):
        return {(p,i) for p,i,r in data if not r and
                data[p,i,False]["answer"] == data[p,i,True]["answer"] == "rival"}
    a, b = edits(x), edits(y)
    switches = [k for k in x if x[k]["answer"] != y[k]["answer"]]
    uncertain = sum("unsure" in (x[k]["answer"], y[k]["answer"]) for k in switches)
    shared = {k for k in x if x[k]["call"]["timings"]["cache_n"] == y[k]["call"]["timings"]["cache_n"]}
    return dict(presentations=len(x), different=len(switches), unsure=uncertain,
                direct=len(switches)-uncertain, equal_cache_lengths=len(shared),
                different_at_equal_length=len(shared.intersection(switches)),
                locations=len(x)//2, replacements=[len(a),len(b)], different_edits=len(a^b),
                calls=[run(x),run(y)])


def compare(frozen, old, again):
    first, second = frozen["answers"]
    sets = (old, again, first, second)
    failures = [sum(r["call"] is None for r in rows) for rows in sets]
    retries = [sum(r.get("ceiling") == 256 for r in rows) + n
               for rows,n in zip(sets, failures, strict=True)]
    info = dict(failures=failures, retries=retries, serial_wall_seconds=frozen["elapsed"])
    if any(retries):
        return dict(info, withheld="Failed or retried requests", qualified=False)
    x,y,a,b = [index(rows,"image") for rows in sets]
    if (len(x) != 340 or x.keys() != y.keys() or len(a) != 48 or a.keys() != b.keys()
            or not a.keys() <= x.keys() or len({k[0] for k in a}) != 16):
        raise ValueError("Unmatched serial and concurrent panels")
    for k in a:
        if len({(t[k]["call"]["sha256"],t[k]["digest"],t[k]["index"]) for t in (x,y,a,b)}) != 1:
            return dict(info, withheld="Different request, image or address", qualified=False)
    parallel = paired({k:x[k] for k in a}, {k:y[k] for k in a})
    serial = paired(a,b)
    return dict(info, parallel=parallel, serial=serial,
                qualified=qualifies(parallel["different"],serial["different"]))


def evaluate(packet, out, prior, control):
    with redirect_stdout(sys.stderr):
        result = study(packet, out, "replay")
    if result != sealed(out) or sha256((out/"plan.json").read_bytes().rstrip()).hexdigest() != PLAN:
        raise ValueError("Changed serial plan or seal")
    return compare(result, sealed(prior), sealed(control))


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    for key in ("packet", "out", "prior", "control"):
        cli.add_argument("--"+key, type=Path, required=True)
    print(json.dumps(evaluate(**vars(cli.parse_args())), indent=2))
