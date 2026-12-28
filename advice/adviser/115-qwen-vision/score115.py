"""Replay both experiments. Compare new answers to native diagnostic only after verification."""
from argparse import ArgumentParser
from collections import Counter
import contextlib
import io
import json
from pathlib import Path

from read115 import PACKET, run
import score109 as s
import side109 as old

PLAN = "c955256fa0022de2d723023bef4fd7ee2c289ba2af6c9451aac58360a556ccc2"
SIZES = "ae394225ee04d5f0267a347745dee1fe74091dc0a7b74ecf96c85bc0eb470b69"


def evaluate(plan, replies, baseline):
    s.check(len(baseline) == 101)
    records, truth, _ = s.key()
    groups = {name: Counter(seen=0, unavailable=0, invalid=0, unavailable_with_vote=0)
              for name in ("manuscript", "printed", "missing")}
    predictions = {}
    controls = set()
    for item, reply in zip(plan, replies, strict=True):
        i, image = item["case"], item["scale"]
        s.check(0 <= i < len(truth) and image in (0, 1))
        state, answers = s.parse(reply)
        name = "missing" if not image else "manuscript" if i < 85 else "printed"
        groups[name][state] += 1
        if state == "unavailable" and old.raw(reply) != s.PASS:
            groups[name]["unavailable_with_vote"] += 1
        if image:
            s.check(i not in predictions)
            predictions[i] = answers
        else:
            s.check(i not in controls)
            controls.add(i)
    s.check(len(controls) == 10 and len(predictions) == 101)
    current = [predictions[i] for i in range(len(truth))]
    exact = s.site_counts(truth[85:], current[85:])
    return dict(status=groups, printed=exact,
                manuscript=s.site_counts(truth[:85], current[:85]),
                change_from_native_diagnostic=s.gains(truth[:85], baseline[:85], current[:85]),
                pairs=s.comparisons(records, current[:85]),
                checks=dict(at_least_90_seen=groups["manuscript"]["seen"] + groups["printed"]["seen"] >= 90,
                            at_most_one_false_seen=groups["missing"]["seen"] <= 1,
                            at_least_14_printed=exact["exact"] >= 14))


def audit(dest, earlier):
    for name, pin in (("plan.json", PLAN), ("sizes.json", SIZES), ("packet.json", PACKET)):
        s.check(s.digest((dest / name).read_bytes()) == pin)
    with contextlib.redirect_stdout(io.StringIO()):
        plan, replies, seal = run(dest, "replay")
    baseline, _ = old.recover(earlier)
    return dict(plan=PLAN, replay=seal, prior=old.SEAL,
                results=evaluate(plan, replies, baseline))


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("dest", type=Path)
    cli.add_argument("earlier", type=Path)
    opt = cli.parse_args()
    print(json.dumps(audit(opt.dest.resolve(), opt.earlier.resolve()), indent=2, sort_keys=True))
