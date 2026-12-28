"""After scoring, count rejected formula-shaped strings without promoting them to votes."""
from argparse import ArgumentParser
from collections import Counter
import contextlib
import io
import json
from pathlib import Path

import score110 as s

SEALED = "7afc92134f59a67575602cfe723e8db9ff44fe95b6af2688b0d30d21084c47a6"


def report(dest):
    s.check(s.digest((dest / "plan.json").read_bytes()) == s.PLAN)
    s.check(s.digest((dest / "sizes.json").read_bytes()) == s.SIZES)
    with contextlib.redirect_stdout(io.StringIO()):
        jobs, replies, seal = s.run(dest, "replay")
    s.check(seal == SEALED)
    _, mapping, _ = s.study.packet.packet()
    gold, roles = s.study.keys(), s.study.m.kinds()
    out = {name: Counter() for name in s.PAGES}
    exact = {name: set() for name in s.PAGES}
    for job, reply in zip(jobs, replies, strict=True):
        arm, i = job["arm"], job["number"]
        n = i if arm == "original" else mapping[i]
        counts = out[arm]
        counts["requests"] += 1
        s.check(reply["finish"] == "stop")
        if not s.parse(reply)[-1]:
            continue
        counts["invalid"] += 1
        fields = s.decode(reply["content"])
        expr = fields["expression"].strip()
        if not s.study.m.v.MATH.fullmatch(expr):
            counts["other_rejection"] += 1
            continue
        s.check(fields["choice"] == "not determined")
        counts["formula_alongside_abstention"] += 1
        kind = roles[n] if n else "empty"
        reading = s.study.a.ma.kind_of(expr)
        s.check(reading[0] == "formula")
        if kind == "formula":
            grade = s.study.grade(reading, gold[n])
            counts["hidden_" + grade] += 1
            if grade == "correct":
                exact[arm].add(n)
        else:
            counts[kind + "_with_expression"] += 1
    return dict(replay=seal, rejected=out,
                exact_shared=len(exact["original"] & exact["revised"]))


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("dest", type=Path)
    opt = cli.parse_args()
    print(json.dumps(report(opt.dest.resolve()), indent=2, sort_keys=True))
