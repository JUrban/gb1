"""Study 109. Verify sealed replies offline before joining to the development labels."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from itertools import combinations
import io
import json
from pathlib import Path
import sys

from read109 import FIELDS, HERE, OPTIONS, SCALES, check, decode, digest, run

sys.path[:0] = [str(HERE.parent / name) for name in ("107-same", "108-strokes")]
import audit107 as prior  # noqa: E402
import regions108  # noqa: E402
from prepare109 import controls, coordinates, pool  # noqa: E402

PINS = {
    "packet.json": "9bc2a125724f3543b37a9e91a37dc140956024d4fcac86482193592396df16ea",
    "plan.json": "29faa0d3f24205fbe2cedd3246b5fff25afa9909ee85961fd107c016ab518d7c",
    "sizes.json": "838c56560babdb04456f0951fac579dcd4acf3df77c6dcd744991f1a11a405a4",
}
SIDES = ("left", "right")
PASS = (None, None)


def parse(reply):
    if reply.get("finish") != "stop":
        return "invalid", PASS
    try:
        v = decode(reply.get("content"))
    except (TypeError, ValueError):
        return "invalid", PASS
    if (type(v) is not dict or set(v) != set(FIELDS)
            or not all(type(x) is str for x in v.values())
            or v["image"] not in FIELDS["image"]["enum"]
            or not all(v[k] in OPTIONS for k in SIDES)):
        return "invalid", PASS
    if v["image"] != "seen":
        return "unavailable", PASS
    return "seen", tuple({"present": True, "absent": False, "unclear": None}[v[k]] for k in SIDES)


def key():
    raw = (pool.HERE / "centres.txt").read_bytes()
    records = prior.old.c.read()
    check(coordinates(raw.decode()) == [(r.page, r.row, r.letter, r.point) for r in records])
    check(len(records) == 85)
    manuscript = [(r.mark.left, r.mark.right) for r in records]
    check(Counter(manuscript) == {(True, True): 39, (False, True): 29, (True, False): 17})
    y = {i for i, (name, _) in regions108.load().items() if name.endswith("y")}
    check(len(y) == 6 and all(not manuscript[i][1] for i in y))
    return records, manuscript + [(l, r) for _, l, r in controls()], y


def consensus(a, b):
    return tuple(x if x == y else None for x, y in zip(a, b, strict=True))


def count(items):
    result = Counter(correct=0, wrong=0, unanswered=0)
    for expected, reply in items:
        result["unanswered" if reply is None else "correct" if reply == expected else "wrong"] += 1
    return dict(result, n=sum(result.values()))


def site_counts(truth, pred):
    check(len(truth) == len(pred))
    out = dict(n=len(truth), exact=sum(a == b for a, b in zip(truth, pred)))
    out["total"] = count((a[j], b[j]) for a, b in zip(truth, pred) for j in range(2))
    for j, side in enumerate(SIDES):
        items = [(a[j], b[j]) for a, b in zip(truth, pred)]
        out[side] = dict(all=count(items), positive=count(x for x in items if x[0]),
                         negative=count(x for x in items if not x[0]))
    return out


def vote(a, b):
    return 0 if a is None or b is None else int(a) - int(b)


def comparisons(records, pred):
    groups = defaultdict(list)
    for i, r in enumerate(records):
        groups[r.page, r.row, r.letter].append(i)
    trials = []
    for (page, row, _), ids in groups.items():
        for i, j in combinations(ids, 2):
            a, b = records[i].mark, records[j].mark
            counts = tuple(int(getattr(a, s)) + int(getattr(b, s)) for s in SIDES)
            truth = tuple(vote(getattr(a, s), getattr(b, s)) for s in SIDES)
            calls = tuple(vote(pred[i][k], pred[j][k]) for k in range(2))
            trials.append(prior.Trial(pool.photo(page), (page, row), i, j, counts, truth, calls))
    changing = [t for t in trials if t.matched]
    equal = [t for t in trials if t.truth == (0, 0)]
    check((len(trials), len(changing), len(equal)) == (83, 55, 17))
    summary = prior.matched(changing)
    x = summary["exclusive"]
    x["wrong"] = x["n"] - x["wins"]
    return dict(single_change=summary, equal=dict(n=len(equal),
                false_difference=sum(t.calls != (0, 0) for t in equal)),
                two_changes_excluded=len(trials) - len(changing) - len(equal))


def gains(truth, small, big):
    changed = Counter(gained=0, lost=0, both_correct=0, neither_correct=0)
    for expected, a, b in zip(truth, small, big, strict=True):
        changed[{(True, True): "both_correct", (True, False): "lost",
                 (False, True): "gained", (False, False): "neither_correct"}[
                     a == expected, b == expected]] += 1
    return changed


def meets_bar(enlarged):
    x = enlarged["pairs"]["single_change"]["exclusive"]
    return (enlarged["manuscript"]["exact"] > 39 and x["wins"] >= 14 and x["wrong"] <= 1
            and enlarged["pairs"]["equal"]["false_difference"] <= 1)


def evaluate(plan, replies):
    records, truth, y = key()
    values = {}
    status = {scale: Counter() for scale in SCALES}
    for job, reply in zip(plan, replies, strict=True):
        i, scale = job["case"], job["scale"]
        check((i, scale) not in values and 0 <= i < len(truth) and scale in status)
        state, values[i, scale] = parse(reply)
        status[scale][state] += 1
    check(len(values) == 202)
    small, big = [[values[i, s] for i in range(len(truth))] for s in SCALES]
    joint = [consensus(a, b) for a, b in zip(small, big)]
    out = {}
    for name, pred in (("native", small), ("enlarged", big), ("agree", joint)):
        diagnostic = {label: count((False, pred[i][1]) for i in range(85)
                                    if not truth[i][1] and (i in y) == flag)
                      for label, flag in (("y", True), ("other", False))}
        out[name] = dict(manuscript=site_counts(truth[:85], pred[:85]),
                         printed=site_counts(truth[85:], pred[85:]),
                         pairs=comparisons(records, pred[:85]), closing_negatives=diagnostic)
    out["scale_change"] = dict(manuscript=gains(truth[:85], small[:85], big[:85]),
                               printed=gains(truth[85:], small[85:], big[85:]))
    out["status"] = status
    out["printed_check"] = out["enlarged"]["printed"]["exact"] >= 14
    out["manuscript_bar"] = meets_bar(out["enlarged"])
    return out


def audit(dest):
    for name, pin in PINS.items():
        check(digest((dest / name).read_bytes()) == pin)
    with redirect_stdout(io.StringIO()):
        plan, replies, seal = run(dest, "replay")
    check(decode((dest / "packet.json").read_bytes())["centres"]
          == digest((pool.HERE / "centres.txt").read_bytes()))
    return dict(pins=PINS, replay=seal, results=evaluate(plan, replies))


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("dest", type=Path)
    opt = cli.parse_args()
    print(json.dumps(audit(opt.dest.resolve()), indent=2, sort_keys=True))
