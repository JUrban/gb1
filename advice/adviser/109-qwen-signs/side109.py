"""Exploratory read of side fields. The registered results retain the image veto."""
from argparse import ArgumentParser
from collections import Counter
import contextlib
import io
from itertools import permutations
import json
from pathlib import Path

import score109 as s

SEAL = "305c56f1602d340019ac4e2eefce6ddae837a80f2d74b1c56c3d25cb190a82bb"


def printed_assignments(answers):
    """Shuffle the four labels within each central letter, independently."""
    groups = {}
    controls = list(s.controls())
    s.check(len(answers) == len(controls) == 16)
    exact = 0
    for (ch, left, right), pred in zip(controls, answers, strict=True):
        groups.setdefault(ch, []).append(((left, right), pred))
        exact += pred == (left, right)
    dist = Counter({0: 1})
    for group in groups.values():
        labels, preds = zip(*group)
        s.check(len(set(labels)) == len(labels) == 4)
        scores = [sum(a == b for a, b in zip(order, preds)) for order in permutations(labels)]
        new = Counter()
        for value, n in dist.items():
            for score in scores:
                new[value + score] += n
        dist = new
    return dict(observed=exact, assignments=sum(dist.values()),
                at_least=sum(n for hits, n in dist.items() if hits >= exact))


def raw(reply):
    state, _ = s.parse(reply)
    s.check(state == "unavailable")
    fields = s.decode(reply["content"])
    return tuple({"absent": False, "present": True, "unclear": None}[fields[k]] for k in s.SIDES)


def recover(dest):
    for name, pin in s.PINS.items():
        s.check(s.digest((dest / name).read_bytes()) == pin)
    with contextlib.redirect_stdout(io.StringIO()):
        plan, replies, seal = s.run(dest, "replay")
    s.check(seal == SEAL)
    fields = {(job["case"], job["scale"]): raw(reply)
              for job, reply in zip(plan, replies, strict=True)}
    s.check(len(fields) == 202)
    return [[fields[i, scale] for i in range(101)] for scale in s.SCALES]


def summarize(records, truth, y, pred):
    return dict(
        manuscript=s.site_counts(truth[:85], pred[:85]),
        printed=s.site_counts(truth[85:], pred[85:]),
        printed_shuffle=printed_assignments(pred[85:]),
        pairs=s.comparisons(records, pred[:85]),
        followed_by_y=s.count((False, pred[i][1]) for i in y),
        other_negative=s.count((False, pred[i][1]) for i in range(85)
                               if i not in y and not truth[i][1]),
    )


def audit(dest):
    low, high = recover(dest)
    records, truth, y = s.key()
    return dict(replay=SEAL, definite_fields=Counter(
                    sum(x is not None for x in p) for p in low + high),
                native=summarize(records, truth, y, low),
                enlarged=summarize(records, truth, y, high),
                change=s.gains(truth[:85], low[:85], high[:85]))


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("dest", type=Path)
    opt = cli.parse_args()
    print(json.dumps(audit(opt.dest.resolve()), indent=2, sort_keys=True))
